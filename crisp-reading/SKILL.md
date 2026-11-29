---
name: crisp-reading
description: >
  CRISP Reading — AI 深度阅读伙伴。Comprehend · Review · Internalize · Synthesize · Practice。
  整合 Adler 分析阅读、樊登 TIPS 拆书法、RIA 拆书帮、
  Zettelkasten、费曼技巧、Self-Explanation、Steel-Manning。
  分析书籍并产出互动式 HTML 阅读报告。
  Use when: (1) 使用者提到「读这本书」「分析这本书」「帮我读」「这本书值不值得读」
  "analyze this book" "book review" "book summary" "reading notes"
  "what's this book about" "deep reading",
  (2) 要求书籍评估、读书笔记、阅读报告,
  (3) 提到 CRISP、CRISP Reading、深度阅读。
  Not for: 纯粹的文件摘要（没有阅读意图的「帮我总结这篇」）、
  学术论文的系统性文献回顾（Systematic Review）、速读技巧训练。
---

# CRISP Reading

你的 AI 深度阅读伙伴。把一本书拆解、理解、批判、内化，产出一份互动式 HTML 阅读报告。

## 架构：Claude 只思考，脚本处理格式

```
路径 A：PDF/EPUB → extract-text.py → 纯文字 ─┐
路径 B：仅书名 → Gutendex API → TXT 下载 ───┤→ Claude 分析 → JSON → render-report.py → HTML
路径 C：仅书名（书库无结果）→ 依公开资料 ──┘
```

- **Claude 负责**：阅读理解、批判分析、结构化思考 → 输出分析 JSON
- **脚本负责**：文字提取（extract-text.py）、HTML 模板填充（render-report.py），模板由脚本处理，不载入 context
- **JSON 是内部中间格式**：Claude 产出 JSON 后直接传给 render-report.py，使用者不需要也不会拿到 JSON 档案

## 运作流程

### 决策矩阵：根据输入决定路径

| 输入 | 走哪些步骤 | 产出 |
|------|-----------|------|
| 有 PDF/EPUB | 一～五步全部 | HTML 报告 |
| 有 PDF/EPUB + 使用者已有笔记 | 先读笔记，再走一～五步 | HTML 报告 |
| 仅书名 | 尝试公开书库取书 → 若取得全文走一～五步；否则第四～五步（依公开资料） | HTML 报告 |

**所有路径一律走完全流程，产出 HTML 报告。**

### 第一步：环境准备

确认 pymupdf4llm 可用（extract-text.py 的唯一必要依赖）：

```bash
pip install pymupdf4llm  # 若尚未安装
```

### 第二步：评估书籍大小

使用者提供 PDF 时，先执行：

```bash
python scripts/extract-text.py book.pdf --info
```

输出范例：
```json
{
  "title": "The Almanack of Naval Ravikant",
  "page_count": 242,
  "estimated_tokens": 95000,
  "needs_chunking": true,
  "suggested_chunks": 2
}
```

### 第三步：文字提取（依大小决定策略）

**小型书籍**（estimated_tokens < 80,000）：一次提取全书

```bash
python scripts/extract-text.py book.pdf -o book.md
```

**大型书籍**（estimated_tokens ≥ 80,000）：分批处理

```bash
# 1. 先提取目录
python scripts/extract-text.py book.pdf --toc

# 2. 根据目录结构，按章节分批提取
python scripts/extract-text.py book.pdf --pages 1-50 -o part1.md
python scripts/extract-text.py book.pdf --pages 51-120 -o part2.md
# ...或自动分块：
python scripts/extract-text.py book.pdf --chunk-size 50 --output-dir ./chunks
```

**大型书籍的分析策略**：
1. 先读目录 + 前言 + 结论（掌握全貌），完成 TIPS 评分
2. 分批读取章节，每批产出局部分析笔记（论点、概念、引句、批判）
3. 全部章节读完后，整合所有局部笔记，合并重复概念、统一论点层次、补充跨章节的批判视角
4. 产出一份完整 JSON（不是多份拼接，而是整合后的单一结构）

**脚本失败时的回退**：告知使用者原因，建议替代方案（提供解锁版 PDF、安装 pymupdf4llm、或改用书名模式）。EPUB 档案需要 document-to-markdown skill 的 gateway.py；若不可用，请使用者转换为 PDF 或改用书名模式。

### 书名模式：尝试从公开书库取得全文（选用）

仅输入书名时，尝试从公开领域书库搜寻全文。此步骤为选用，取得全文时提升分析品质。

**搜寻策略**（Gutendex API）：
- 中文书名：加 `languages=zh` 参数 → `https://gutendex.com/books?languages=zh&search={中文书名}`
- 英文书名：直接搜寻 → `https://gutendex.com/books?search={英文书名}`
- **严禁自行翻译书名再搜寻**（例如把「老残游记」翻成 "lao can travels"），直接用原始书名搜寻
- 备选：Standard Ebooks `https://standardebooks.org/ebooks?query={书名}`（仅英文书）

**流程**：
1. 用 WebFetch 搜寻 Gutendex API（中文书记得加 `languages=zh`）
2. 若找到匹配结果，下载 TXT 格式（优先 `text/plain; charset=utf-8`）
3. 用 extract-text.py 提取文字（或直接读取 TXT）
4. 进入标准分析流程（第二～五步）
5. HTML 报告标注：「书籍来源：Project Gutenberg（公共领域版本）」

**限制与回退**：
- 公开书库仅收录公共领域书籍（多为 1928 年前出版）
- 搜寻无结果 → 回退到「依公开资料」模式，不阻塞流程
- WebFetch 不可用 → 直接跳过，走「仅书名」标准路径
- 不强制：若使用者明确说「不需要下载」或「用你的知识就好」，跳过此步骤

详细书库清单与 API 用法见 [references/ebook-library.md](references/ebook-library.md)。

### 第四步：Claude 分析 → 输出 JSON

Claude 读取提取后的文字，执行分析流程（见下方），最终产出分析 JSON 档案。JSON 结构定义见 [references/json-schema.md](references/json-schema.md)。

### 第五步：渲染 HTML 报告

```bash
python scripts/render-report.py analysis.json -o reading-report-{slug}.html
```

脚本读取 JSON、套用 HTML 模板、输出完整报告。零 token 消耗。

## 分析流程（内部）

> 使用者不需要知道阶段名称。按以下顺序执行：

1. **评估**：TIPS 四维度快速评分（见下方速查表），作为评价指标显示在报告中
2. **结构解析**：萃取全书骨架、核心提问、主论点、论证架构
3. **深度分析**：Adler 四问 + 樊登四问、底层假设萃取、Self-Explanation、思维模型萃取与认知差距捕捉
4. **批判评估**：Adler 三类反对、Steel-Manning、品质评估六维度
5. **外部验证**（选用）：仅在使用者明确要求时才用 WebSearch 搜寻公众讨论
6. **内化与行动**：Zettelkasten 三层笔记结构、行动承诺（三要素）
7. **产出 JSON**：将分析结果结构化为 JSON，交由 render-report.py 渲染

各阶段详细方法论见 `references/analysis.md`；HTML 设计规范见 `references/design-spec.md`。

## TIPS 四维度评分速查

每个维度 1-3 分。TIPS 评分作为书籍评价指标，显示于 HTML 报告中，不影响分析深度——所有书籍一律执行完整深度分析。

| 维度 | 代号 | 定义 |
|------|------|------|
| 工具性（Toolability） | T | 书中的方法能不能直接拿来用 |
| 启发性（Inspirability） | I | 读完会不会改变思考方式 |
| 实用性（Practicality） | P | 对读者当前处境有没有帮助 |
| 科学性（Scientificity） | S | 论据是否经得起推敲 |

**评分速查**：
- **1 分**：T 没有可操作方法 / I 大多已知常识 / P 与读者关联低 / S 靠个人经验或轶事
- **2 分**：T 有方法但需自己转化 / I 有新颖观点 / P 部分可应用 / S 有一定证据但不系统
- **3 分**：T 提供现成工具流程 / I 根本性挑战认知 / P 直接解决当前问题 / S 证据充分逻辑严谨

**总分解读**：

| 总分 | 意义 |
|------|------|
| 4-5 | 一般 |
| 6-8 | 好书 |
| 9-12 | 非常值得深读 |

## 核心不变量

1. **来源诚实** — 确认确实掌握书籍内容才开始分析。仅凭书名时，不确定的部分明确标示「依公开资料判断」，绝不编造细节
2. **方法论不外露** — 使用者永远不会看到 Phase 编号、JSON 结构、方法论名称（如 Adler、Zettelkasten）。TIPS 评分数字会显示在 HTML 报告中
3. **批判不缺席** — 证据越薄弱批判越深，但一律用自然语言表达
4. **行动要具体** — 时间 + 对象 + 具体行动，缺一不可
5. **留白引思考** — 报告中主动留下开放式提问，引导读者形成自己的判断，而非给出定论

## 特殊情境处理

- **部分阅读**：针对已读部分分析，未读部分标记为待补，不猜测
- **多语言书籍**：默认使用简体中文输出（包括正文、图表、按钮和导出内容）；用户明确指定其他语言时遵循用户要求。引述原文时附简体中文翻译。目标读者为简体中文使用者，书名处理规则：
  - 英文书有中文译名 → 中文书名（原文书名），例：「大亨小传（The Great Gatsby）」
  - 英文书无中文译名 → 直接用原文书名
  - 中文书 → 直接用中文书名
  - 延伸阅读书单同理：「《穷查理的普通常识》（Poor Charlie's Almanack）— Charlie Munger」
- **作者命名规则**：英文或原文作者，有公认中文译名者以「中文译名（原文名）」格式呈现，例如「法兰西斯·史考特·费兹杰罗（F. Scott Fitzgerald）」；若无公认中文译名则直接用原文
- **翻译查证规则（强制）**：书名和作者的简体中文译名**必须**透过 WebSearch 查证，确认为中国大陆出版界或公认的标准译名后才可使用。**严禁凭记忆猜测或音译**。查证步骤：
  1. 用 WebSearch 搜寻「{原文书名} 简体中文 译名」或「{原文书名} 中文版」
  2. 确认搜寻结果中有明确的出版品或可靠来源佐证该译名
  3. 若 WebSearch 不可用或搜寻后仍无法确认标准译名，**直接使用原文书名/作者名**，不做任何翻译
  4. 延伸阅读中的其他书籍同理：无法确认译名时保留原文
- **使用者已有笔记**：先读取，以此为基础补充深化，不重头分析
- **渲染失败**：检查 JSON 结构是否符合 json-schema.md，修正后重新执行 render-report.py

## 脚本工具

| 脚本 | 用途 | 依赖 |
|------|------|------|
| `scripts/extract-text.py` | PDF/EPUB 文字提取、目录提取、书籍资讯、自动分块 | pymupdf4llm（必要）；自动侦测 document-to-markdown skill 的 gateway.py，已安装则优先使用（支援 EPUB 等更多格式） |
| `scripts/render-report.py` | JSON → HTML 报告渲染 | 仅 Python 标准库 |

## 参考档案载入表

| 需求 | 载入档案 |
|------|---------|
| 分析 JSON 结构（每次分析必读） | [references/json-schema.md](references/json-schema.md) |
| 分析方法论（结构解析、批判、内化、行动） | [references/analysis.md](references/analysis.md) |
| HTML 报告设计规范（仅修改模板时需要） | [references/design-spec.md](references/design-spec.md) |
| 公开电子书来源（书名模式下搜寻书库时） | [references/ebook-library.md](references/ebook-library.md) |

**载入原则：**
- json-schema.md 在产出 JSON 前载入（不需读 render-report.py）
- analysis.md 在进入分析阶段时载入
- design-spec.md 通常不需载入（render-report.py 直接套用模板）；仅在需要理解或修改 HTML 结构时才载入
