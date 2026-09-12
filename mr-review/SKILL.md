---
name: mr-review
description: Review a merge request / pull request / branch diff in a Java codebase for real defects — bugs that produce wrong data, silent failures, or production incidents. Use when asked to 分析/review 一个 MR、PR、merge、分支改动, or when given an MR number, branch name, or commit range to audit. Read-only — produces a ranked findings report, never edits code.
---

# Java MR / PR 代码分析

从一个 diff 里找出**真缺陷**，产出分级报告。

核心信念：**只读 diff 找不到真 bug。** 严重缺陷几乎总在 diff 之外 —— 在被调用但没改的方法里、在字段的定义里、在底层组件的实现里。阶段 2 是这个 skill 的重心。

## 硬约束：只读

不用 Edit / Write 改仓库代码，不 commit，不 push，不切分支。临时文件只落 `/tmp/`。

报告结尾问一句"要我改吗"，等用户明确要求再另起一轮动手。用户说"分析"就只分析。

## 阶段 0 — 拿到 diff

优先用平台 CLI：

```bash
gh pr diff <n>                    # GitHub
glab mr diff <n>                  # GitLab
```

CLI 不可用（内网、无凭据、只给了分支名）就从本地 ref 重建。先确认基线分支叫什么（`master` / `main` / `develop`）：

```bash
git remote show origin | grep 'HEAD branch'
```

然后：

```bash
git log --all --oneline --grep="<issue号/关键词>" | head -20   # 只知道 MR 号或标题时
git branch -a --sort=-committerdate | head -30

BASE=origin/master; BR=origin/<branch>
git log --oneline $BASE..$BR                                  # 分支独有 commit
git merge-base $BASE $BR | xargs git log --oneline -1          # 基线落点
git merge-base --is-ancestor $BR $BASE && echo 已合入 || echo 未合入
git diff --stat $BASE...$BR                                    # 三点
```

**三点 `...` 不是可选的。** 两点会把基线上的其他改动也算进来，diff stat 可能从 5 个文件膨胀到 300 个，直接把分析带偏。

三个高频坑：

- **同一需求常有多轮 MR。** merge-base 可能落在"前一轮已合入"之后 —— 这时你看的只是 review 修复，不是完整功能。先看 merge-base 判断在看第几轮。
- **本地 remote-tracking ref 可能过期**，也可能在两次分析之间被别人更新。每次重新分析都重查 ref 现在指向哪，别复用上次结论。用本地快照时在报告里说明。
- diff 里有 merge commit 时，`git show --cc <merge>` 看有无冲突解决。输出为空 = 无冲突，那这个 merge 本身没有可审内容，要审的是被并入的 commit。

## 阶段 1 — 先看形状，再看内容

`--stat` 定范围，然后按模块分批读，别一次拉全量：

```bash
git diff $BASE...$BR -- <模块路径>
```

输出过大会被落盘并给你路径 —— Read 那个文件，别重跑命令。

同时判断改动性质，它决定后面查什么：新增功能 / 重构 / 修 bug / 性能优化 / 依赖升级 / 配置变更。

## 阶段 2 — 读 diff 之外的代码（核心）

diff 只告诉你"改了什么"，不告诉你"这么改会不会成立"。成立性藏在四个地方，逐个查：

### 2.1 被调用但没被修改的方法 —— 读它的守卫条件和返回语义

**模式：改了"读"的条件，没改"写"的守卫。**

典型形态：查询条件从 `status = A` 放宽成 `status IN (A, B)`，但下游把行推进到下一状态的那个条件 UPDATE 仍然只认 `status = A`。结果 B 状态的行被反复捞出、反复推不动，永久占住 `ORDER BY ... LIMIT n` 的队头，把正常任务饿死。

```java
// diff 里改了这个
.in(Entity::getStatus, Arrays.asList(A, B))
// 但这个没改，也没人去读 —— 它决定了上面的改动是否有意义
.eq(Entity::getStatus, A).set(Entity::getStatus, PROCESSING).update();
```

**规则：diff 里每个被调用但没改的方法，至少读一遍它的 `where` 条件、`filter` 谓词、和 null / 空集返回语义。**

### 2.2 复用的方法 —— 读它的参数语义契约

**模式：方法名和参数的真实含义相反。**

典型形态：一个叫 `getWaitRemoveList(keepList)` 的方法，内部是 `filter(x -> !keepList.contains(x))` —— 参数是**保留名单**，不是移除名单。新代码往里塞了"要移除的那个人"，于是把该留的踢了、该踢的留了。

判断依据永远在**没改的循环体/谓词**里，不在方法名里。

**并且**：复制粘贴出来的两个分支只差一个取值（`getOldId()` vs `getNewId()`、`ASC` vs `DESC`、`add` vs `remove`），是"其中一个方向写反"的最高发地。两段逐字相同的代码只差一处 → 重点核对。

### 2.3 传给底层组件的参数 —— 读组件实现

**模式：参数语义和组件的实际行为不匹配。**

典型形态：给一个滑动窗口限流器传了"到今天结束的剩余毫秒"当窗口长度，本意是零点重置。但实现是 `ZREMRANGEBYSCORE key 0 (now - window)` —— **物理删除**窗口外记录。窗口长度随时间递减 = 今天早先的请求被逐步遗忘，23:00 时窗口只剩 1 小时，"日限额"退化成"最近 1 小时限额"。

同类：给缓存传 TTL 但组件是 refresh-after-write、给线程池传 queue 但拒绝策略是 DiscardPolicy、给重试器传次数但它含首次调用。

**规则：新传的参数值如果是"算出来的"而不是常量，去读一遍消费方怎么用它。**

### 2.4 被读写的字段 —— 读它的定义和注释

**模式：同一字段在不同场景有不同语义。**

典型形态：一个 `targetId` 字段的 javadoc 写着「A 类型 ID / B 类型 ID」（取决于另一个 type 字段），新代码只按 A 的理解把它直接透传给一个只接受 A 的下游接口 —— B 类型的数据就被当成 A 上报了。而且下游不会报错，只是存了一堆错的关联。

```java
/** 主体ID：私聊场景为用户 unionId，群聊场景为群 ID */   // ← 这行注释是关键，diff 里看不到
private String targetId;
```

同类：`code` 字段有时是业务编号有时是主键、金额单位是元还是分、时间字段是否含时区、状态码被两个子系统各自定义、`userId` 有时是内部 ID 有时是三方 openId。

**规则：diff 里每个被读写的实体字段，读一遍它的 javadoc 或建表注释。语义歧义的字段是重灾区。**

## 阶段 3 — 手工推演

三种推演，按改动性质选：

**状态机**（队列、工单、订单、审批类改动必做）
列出状态常量，逐条写出每个转移的守卫条件，然后检查：有没有进得去出不来的状态？终态真的终结吗？两条路径会不会对同一行做矛盾判定？重试路径回到哪个状态？

**数据流**（新链路、字段透传类改动必做）
挑一条具体数据，从入口（HTTP 请求 / MQ 消息 / 上传文件的一行）追到落库或外部调用，**每一步写出实际值**。写成"场景 → ① ② ③ ④ → 实际结果 vs 预期结果"。这是把"我觉得不对"变成"这里一定不对"的唯一办法。

**并发交错**（有定时任务 + 在线流程同时改同一批数据时必做）
写出两条时间线，找出交错点。经典：兜底任务把超时行回收成初始状态，而原执行线程随后用陈旧数据覆盖回去。

推演时特别检查一件事：**回查 / 对账逻辑是否和执行逻辑共用同一个错误前提。** 如果共用，错误会被确认成"成功" —— 不重试、不告警，只能等用户投诉。这类 bug 最贵。

## 阶段 4 — 走清单

读 `references/checklist.md`，按改动性质挑相关分组深挖，不要逐条空转。

## 阶段 5 — 排除误报

**报之前，grep 同类既有用法对照。**

反直觉的写法往往是仓库惯例，不是 bug。常见的三类误判：

- 某个注解 / 配置看着是 no-op，实际是在抵消一个全局设置
- 某个 `checkXxx() == true` 后却跳过，看着像判断反了，实际同文件既有用法就是这个语义
- 某个明显不该入列表的对象仍被加入，实际是靠一个 flag 字段在下游过滤

判定规则：**和仓库既有惯例一致的，就不是这个 MR 的问题。** 但要在报告里单列「核对过、不是问题的」写出来 —— 让作者知道你查过，也避免下一个人再提。

措辞分三档，不要混：

| 档位 | 措辞 | 前提 |
|---|---|---|
| 确定的 bug | 直接断言 + 场景推演 | 你能写出具体输入到错误输出的路径 |
| 需确认业务口径 | 写成问题 | 代码逻辑自洽，但是否符合需求你判断不了 |
| 风格 / 重复 / 命名 | 归到「零碎」 | 不影响正确性 |

不确定的写成问题，别当 bug 断言。把三档混在一起会让作者整体打折。

## 阶段 6 — 报告格式

```
## MR 定位
分支、独有 commit 数、diff stat、是否已合入、merge-base 落点、ref 快照说明

## 改动意图
两三句话，编号列出这次做了哪几件事

## 修对的               ← 增量复审时必须有；首轮也值得写
✅ 逐条说明为什么这么改是对的

## 必须处理             ← 会导致故障 / 错误数据 / 静默错误结果
每条：引用代码 → 后果 → 场景推演 → 修法

## 应该处理             ← 性能、可观测性、可维护性

## 零碎

## 核对过、不是问题的

## 建议
明确说卡哪几条、为什么卡。然后："要我改吗？X/Y 可以直接落，Z 需要你先确认口径。"
```

按严重度排序，不按文件顺序。**判"必须处理"的唯一标准：会不会导致线上故障、错误数据，或者静默产生错误结果而系统自认为成功。**

## 增量复审模式

用户第二次让你看同一个 MR（"改了一些，再分析一下"）：

1. 重查 ref 现在指向哪（大概率变了），也重查基线是否前进了
2. `git diff <上次的 head> <现在的 head>` —— 先只看增量
3. 上次每条 finding 逐条给结论：**修了 / 没修 / 修的方式引入了新问题**
4. 重点查第三种。**上一版的 bug 常常在掩盖下一个 bug** —— 比如"无限重试"掩盖了"限流失败也被计入重试次数"，加上重试上限后，限流反而变成了任务杀手。
5. 复查：上轮提过没修的，是否因为别处改动变得更严重了

## 环境

- 平台 CLI 无凭据时 `gh` / `glab` / `git fetch` 会直接失败，别浪费轮次重试，转本地 ref 重建
- **zsh 会把 `"$var:path"` 里的 `:h` `:t` 当参数修饰符**，即使在双引号内。`git show "$REF:src/Foo.java"` 可能被吃掉字符导致 `ambiguous argument`。解法：用完整字面量，或 `git show <字面量> > /tmp/x` 再 Read
- `grep --include=*.java` 在 zsh 要引号：`--include="*.java"`
- macOS 无 `timeout` 命令
- 构建工具视项目而定（Maven / Gradle）；**只读模式下不要跑构建或测试**，除非用户要求
