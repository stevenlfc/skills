---
name: mr-review
description: Review a merge request / pull request / branch diff in a Java codebase for real defects. Resolve GitLab MR links to the source branch and compare against remote master by default using pinned revisions without switching the user's current branch. Use for MR/PR links, numbers, branches, or commit ranges. Read-only review; never edits target code.
---

# Java MR / PR 代码分析

从一个 diff 里找出**真缺陷**，产出便于人阅读、能直接决定下一步的分级报告。分析可以深入，交付先用业务语言说清“什么情况下出什么问题、该改哪里”，不要把调查过程全部倾倒给读者。

核心方法：**不能只读 diff。** 缺陷可能来自被调用但没改的方法、字段契约和底层组件。调查范围可以超出 diff，但归因必须回到本次改动，不能把历史问题算成本次新增。

## 硬约束：只读

不用 Edit / Write 改被审仓库代码，不 commit，不 push，不切分支，不 stash，不覆盖工作区或暂存区。当前可以停在任意需求分支，不能要求用户先切到 master。

允许为审查 fetch 对象并写入独立的 `refs/review/` 引用；这不改变当前分支、工作区或暂存区。临时文件放系统临时目录（Windows 用 `$env:TEMP`，Unix 用 `/tmp`），不能混进被审仓库。

用户说“分析”就只给分析和修复建议，等用户明确要求后再动手。不必在每份报告结尾重复询问是否修改。

## 阶段 0 — 拿到 diff

### 用户给了 MR / PR 链接

先读取 [MR 链接与版本定位](references/mr-link-resolution.md)。从链接识别平台、项目和 MR 编号，读取元数据确认 source branch / source project / target branch，再匹配本地仓库；不能仅用当前目录的 `origin` 和一个 MR 编号推断项目。

**默认始终与目标项目的远端 `master` 比较**，不使用当前分支、远端默认分支或 MR target 自动替代；只有用户明确指定其他基线时才覆盖。MR target 只作为元数据记录，与审查基线不同时在报告中注明，网页 diff 可能因此不同。远端没有 master 或无法取得时，说明原因并请用户确认可用基线，不静默回退到 main/develop/MR target。获取远端版本后固定 `BASE_SHA`、`SOURCE_SHA` 和 `MERGE_BASE_SHA`，后续 diff、搜索、源码读取都使用这些提交。

**拉不到时请用户提供分支名。** MR 元数据和 head ref 均无法可靠取得时，不持续盲目重试、不猜源分支，直接询问“这个 MR 的提交分支名是什么？我可以直接用它和 master 比较，不用切换你当前分支。”默认基线仍为远端 master，不必因 MR target 未知另问目标分支；fork 来源不明时一并要源仓库地址。用明确分支 fetch 并固定 SHA 后继续，注明 MR 关联来自用户提供、未由平台核实；仍无权限或网络不通时，分支名不能替代代码，需已知本地提交或用户提供的 diff/源码。

平台 CLI 可用来读取元数据或核对平台 diff；必须显式指定 MR URL 或项目，不能调用依赖当前分支推断 MR 的裸命令：

```bash
gh pr diff <PR_URL>               # GitHub
glab mr view <MR_URL> --output json
glab mr diff <MR_URL>             # GitLab，辅助核对
```

### 用户只给分支或提交范围

确认当前仓库与用户目标一致，基线仍默认远端 master，再明确提交分支。不要把当前 `HEAD` 或工作区当作提交分支，也不查询远端默认分支来替代 master。以下 origin 必须是已核实的项目 remote；不同则替换，用户明确指定其他基线时相应替换 master：

```bash
git branch -a --sort=-committerdate | head -30

git fetch --no-tags --no-write-fetch-head origin +refs/heads/master:refs/review/branch/base
git fetch --no-tags --no-write-fetch-head origin +refs/heads/<source-branch>:refs/review/branch/head
git rev-parse --verify "refs/review/branch/base^{commit}"
git rev-parse --verify "refs/review/branch/head^{commit}"
# 将结果固定为 BASE_SHA 和 SOURCE_SHA；下面占位符替换为实际 SHA
git log --oneline <BASE_SHA>..<SOURCE_SHA>
git merge-base <BASE_SHA> <SOURCE_SHA>
git merge-base --is-ancestor <SOURCE_SHA> <BASE_SHA>
git diff --stat <BASE_SHA>...<SOURCE_SHA>
```

**三点 `...` 不是可选的。** 两点会把基线上的其他改动也算进来，diff stat 可能从 5 个文件膨胀到 300 个，直接把分析带偏。

常见高频坑：

- **同一需求常有多轮 MR。** merge-base 可能落在"前一轮已合入"之后 —— 这时你看的只是 review 修复，不是完整功能。先看 merge-base 判断在看第几轮。
- **本地 remote-tracking ref 可能过期**，也可能在两次分析之间被别人更新。每次重新分析都重查 ref 现在指向哪，别复用上次结论。用本地快照时在报告里说明。
- **已合入不等于 MR 没有改动。** 如果 source 已是基线祖先，三点 diff 可能为空；需要审查原 MR 时按链接参考文档恢复对应 diff 版本，不把空 diff 报成“无问题”。
- diff 里有 merge commit 时，`git show --cc <merge>` 只能辅助查看合并结果；空输出不能证明没有冲突解决或行为变化，必要时分别对父提交比较。最终仍审固定版本的净差异。

## 阶段 1 — 先看形状，再看内容

`--stat` 定范围，然后按模块分批读，别一次拉全量：

```bash
git diff <BASE_SHA>...<SOURCE_SHA> -- <模块路径>
```

输出过大会被落盘并给你路径 —— Read 那个文件，别重跑命令。

同时判断改动性质，它决定后面查什么：新增功能 / 重构 / 修 bug / 性能优化 / 依赖升级 / 配置变更。

从完整文件列表建立覆盖记录：按模块记录“已检查 / 部分检查 / 未检查”、已追踪链路及缺口。被过滤、截断或因权限无法读取的内容也要入账，不能静默跳过。详见 [证据与复核协议](references/evidence-and-verification.md)。

## 阶段 2 — 读 diff 之外的代码（核心）

diff 只告诉你"改了什么"，不告诉你"这么改会不会成立"。成立性藏在四个地方，逐个查：

**先保证读的是提交分支的源码。** 默认用 `git show <SOURCE_SHA>:<path>` 和 `git grep -n -e '<symbol>' <SOURCE_SHA> -- <paths>` 查上下文；旧实现用 `MERGE_BASE_SHA`，基线当前行为用 `BASE_SHA`，报告中说明引用版本。不能把普通文件读取、`rg` 当前工作区或当前分支的 CodeGraph 结果直接当成 MR 的证据。CodeGraph 仅在索引确认对应 `SOURCE_SHA` 时用于该版本；否则只作导航线索，结论必须回到目标 SHA 的源码核验。需要文件系统工具时，在临时目录准备该 SHA 的独立快照，不改用户原目录。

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

既有惯例是理解语义的线索，不是正确性证明。对每个候选核对旧版本、上游守卫、下游过滤及本次新增的可达路径；只有证明本次引入或暴露错误，才作为本次缺陷。旧版本同样可触发的历史问题单列，不能混入本次新增数量。

按 [证据与复核协议](references/evidence-and-verification.md) 记录候选，分为 confirmed / needs_validation / rejected；缺少关键事实不能靠高置信措辞补齐。高影响候选（如越权、资金/数据损坏、大范围不可用）交给独立复核者尝试推翻；工具不可用时做第二遍反证检查，并明确标注“非独立复核”，不能假称已独立验证。

措辞分三档，不要混：

| 档位 | 措辞 | 前提 |
|---|---|---|
| 确定的 bug | 直接断言 + 场景推演 | 你能写出具体输入到错误输出的路径 |
| 需确认业务口径 | 写成问题 | 代码逻辑自洽，但是否符合需求你判断不了 |
| 风格 / 重复 / 命名 | 默认省略，用户要求时作为非阻塞建议 | 不影响正确性 |

不确定的写成问题，别当 bug 断言。把三档混在一起会让作者整体打折。

## 阶段 6 — 报告格式

按 [人读报告模板](references/report-format.md) 交付，默认简洁 Markdown，不自动生成 HTML 或另建报告文件：

1. **结论先行**：先给“建议暂缓合并 / 需确认后再判断 / 未发现阻塞问题”，说明确认的问题数和主要业务影响。这是审查建议，不是平台批准或合并动作。紧接一行 MR 链接、比较分支和改动目的，不先铺 Git 命令与 SHA。
2. **风险速览**：多问题时用表格列出编号、优先级、问题及后果、处理建议；同根因合并，已确认的问题不能因篇幅被省略。只有一个问题时直接展开，不重复一张表。
3. **问题说明**：每条按“触发场景 → 实际后果 → 代码证据 → 修复方向”组织。标题写业务后果，例如“重试可能重复扣款”，不要只写“幂等性问题”。默认每个字段 1～2 句，复杂推演放证据详情，不压缩掉必要条件。
4. **待确认与范围**：业务疑问不混成确定缺陷。最后交代未验证范围、是否运行测试，并记录 source project/branch、MR target、BASE_SHA / SOURCE_SHA / MERGE_BASE_SHA、原分支是否保持不变；历史 diff 或离线快照必须注明。修复复审用“已修复 / 未修复 / 引入新问题”表，省掉重复解释。

按严重度排序，不按文件顺序。**判“必须处理”的唯一标准：会不会导致线上故障、错误数据，或者静默产生错误结果而系统自认为成功。** 不把普通风格建议抬成阻塞风险。不输出空章节、泛泛表扬或冗长“改动清单”；无确认问题时说明“本次范围内未发现”，不能承诺代码没有缺陷。详细分析仍按阶段 2～5 完成，精简的是报告，不是审查。

## 增量复审模式

用户第二次让你看同一个 MR（"改了一些，再分析一下"）：

1. 从同一 MR 链接重新读取元数据并获取引用，固定新 SOURCE_SHA 与 BASE_SHA，不使用当前 HEAD；也重查基线是否前进了
2. `git diff <上次的 head> <现在的 head>` —— 先只看增量
3. 上次每条 finding 逐条给结论：**修了 / 没修 / 修的方式引入了新问题**
4. 重点查第三种。**上一版的 bug 常常在掩盖下一个 bug** —— 比如"无限重试"掩盖了"限流失败也被计入重试次数"，加上重试上限后，限流反而变成了任务杀手。
5. 复查：上轮提过没修的，是否因为别处改动变得更严重了

## 环境

- 平台 CLI 无凭据不代表 Git fetch 也不可用，两者分别判断。按链接参考文档尝试可验证的元数据来源与 MR head ref；均不可用时才用已知的本地快照，并说明限制。不能靠 MR 号、提交标题或当前分支猜提交分支。
- **zsh 会把 `"$var:path"` 里的 `:h` `:t` 当参数修饰符**，即使在双引号内。`git show "$REF:src/Foo.java"` 可能被吃掉字符导致 `ambiguous argument`。解法：用完整字面量，或 `git show <字面量> > /tmp/x` 再 Read
- `grep --include=*.java` 在 zsh 要引号：`--include="*.java"`
- macOS 无 `timeout` 命令
- 构建工具视项目而定（Maven / Gradle）；**只读模式下不要跑构建或测试**，除非用户要求
