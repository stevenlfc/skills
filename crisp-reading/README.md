<div align="center">

<img src="assets/cover.png" alt="CRISP Reading — 你的 AI 阅读伙伴" width="100%"/>

# CRISP Reading — 你的 AI 阅读伙伴

[![授权: MIT](https://img.shields.io/badge/授权-MIT-yellow.svg?style=flat-square)](LICENSE)
[![Agent Skill](https://img.shields.io/badge/Agent_Skill-通用相容-blueviolet?style=flat-square)](#-相容的-ai-agent)
[![Python](https://img.shields.io/badge/Python-3.9+-3776ab?style=flat-square&logo=python&logoColor=white)](#-前置条件)
[![方法论](https://img.shields.io/badge/阅读方法论-6_种融合-e8a87c?style=flat-square)](#-设计理念)

**把任何一本书，变成真正的理解。**

[快速安装](#-快速安装) · [运作原理](#️-运作原理) · [设计理念](#-设计理念) · [功能特色](#-功能特色-1)

</div>

---

> **CRISP** = **C**omprehend · **R**eview · **I**nternalize · **S**ynthesize · **P**ractice
>
> 深度阅读五阶段：理解结构、批判审视、内化连结、整合全貌、付诸行动。

大部分 AI「读书摘要」给你一份条列清单就结束了。你觉得好像读了什么，但什么都没留下。

**CRISP Reading** 不一样。它不只是摘要——它像一位认真的读者那样*阅读*：质疑作者的预设立场、压力测试论证逻辑、把新想法跟你已知的知识连结起来，最后把洞察转化成具体可执行的行动。

产出不是一堵文字墙。而是一份互动式 HTML 阅读报告——可展开的论点、精选引句、批判专区、个人行动计划——设计得像翻开一本精装书，而不是滑过一个仪表板。

## ⚡ 快速安装

```bash
npx skills add kcchien/crisp-reading
```

就这样。当你请 AI 助手读书或分析书籍时，它会自动启用这个技能。

> **使用 Claude.ai 桌面版？** 下载 [crisp-reading.skill](https://books.kcchien.com/crisp-reading.skill)，到 [claude.ai/customize/skills](https://claude.ai/customize/skills) 上传即可。详见 [图文安装说明](https://github.com/kcchien/skills/blob/main/docs/install-crisp-reading.md)。

## ✨ 你可以怎么用？

用自然语言跟你的 AI 助手对话即可：

| 你说 | 发生什么事 |
|------|-----------|
| *「帮我读这本书」* + PDF | 提取全文 → 深度分析 → 互动式 HTML 报告 |
| *「分析《老残游记》」*（仅书名） | 自动从 70,000+ 册公共领域书库下载全文 → 同样的深度分析 |
| *「分析《原子习惯》」*（书库无收录） | 依 Claude 知识分析，报告中明确标示 |
| *「这本书值不值得读？」* | 快速 TIPS 四维度评估，不啰嗦 |
| *「我有读书笔记了，帮我深化」* | 以你的笔记为基础延伸，不从头开始 |
| *「先读前五章」* | 支援大型书籍分批处理，最后合并为一份报告 |

### 公共领域书库

没有 PDF？没问题。技能会自动搜寻 [Project Gutenberg](https://www.gutenberg.org)（透过 Gutendex API）并下载全文进行分析——完全不需手动操作。

- **70,000+** 册公共领域书籍可用
- **444+ 册中文古典文学** — 红楼梦、西游记、三国演义、老残游记、儒林外史、孽海花等
- **中日韩书名搜寻** — 直接输入中文书名即可
- **数万册英文作品**（1928 年前）— Shakespeare, Austen, Dickens, Fitzgerald 等经典
- 书库没收录？回退到 Claude 知识分析，报告中清楚标示

## ⚙️ 运作原理

**三条路径，同样的深度分析：**

<img src="assets/flow.png" alt="CRISP Reading 运作流程" width="100%"/>

| 输入 | 发生什么事 |
|------|-----------|
| PDF / EPUB 档案 | 提取全文 → 深度分析 → HTML 报告 |
| 仅输入书名 | 自动搜寻 70,000+ 册公共领域书籍（[Gutendex API](https://gutendex.com)）→ 下载全文 → 同样的深度分析 |
| 仅书名（书库无收录） | 依 Claude 知识分析，报告中明确标示 |

公共领域书库收录 **444+ 册中文古典文学**（红楼梦、西游记、三国演义、老残游记等）及数万册 1928 年前的英文作品。完整支援中日韩书名搜寻——直接输入中文书名即可。

**职责分离：**

| 工作 | 由谁做 | Token 消耗 |
|------|--------|-----------|
| 文字提取、分块、书籍资讯 | `extract-text.py` | 零 |
| 公共领域书库搜寻与下载 | Gutendex API | 零 |
| 阅读理解、批判、整合 | Claude | 依书籍大小 |
| HTML 模板渲染 | `render-report.py` | 零 |

大型书籍（>80K tokens）会自动分块、逐批分析、最后合并为一份连贯的报告——不是碎片拼接。

## 🧠 设计理念

CRISP Reading 融合六种经过验证的阅读方法论，形成一套完整的阅读实践。单一方法无法涵盖所有面向；组合起来才是完整的阅读。

### 六大方法论

| 方法 | 它贡献什么 | 在 CRISP 中的角色 |
|------|-----------|-----------------|
| **Adler 分析阅读** | 系统化理解——每位读者都该问的四个问题 | 结构分析：这本书在谈什么、论点是什么、有道理吗、跟我有什么关系 |
| **TIPS 评分法**（樊登） | 四维度评分——工具性、启发性、实用性、科学性 | 快速分流：决定分析深度（4-5 略读、6-8 标准、9-12 完整深读） |
| **Zettelkasten**（Luhmann） | 三层笔记结构——闪念、文献、永久 | 知识整合：把书中概念连结到你既有的知识网路 |
| **费曼技巧** | 「如果你没办法简单地解释它，代表你还不够懂」 | 产出检验：报告中每个概念都必须用白话解释 |
| **自我解释法** | 暂停，用自己的话重述——What / Why / Connection | 理解确认：标记那些理解不够深的段落 |
| **钢铁人论证** | 批判前先强化作者的论点到最强版本 | 智识诚实：批判最强版本的论点，而不是稻草人 |

### 设计原则

1. **诚实优先** — 仅凭书名（没有 PDF）时，明确标示。绝不编造细节或虚构引句。
2. **批判与证据等比** — 科学性越弱，批判越深。有扎实研究的书批判占 15-20%；靠轶事的自我成长书占 30-40%。
3. **方法论不外露** — 报告中永远不出现「Adler」、「Zettelkasten」、「钢铁人论证」。读者看到的是自然的文字。
4. **行动必须具体** — 每个行动承诺三要素缺一不可：*何时*（时间）、*何处*（场景）、*做什么*（具体行为）。
5. **留白引思考** — 报告刻意留下开放式提问，引导读者形成自己的判断，而非给出定论。

## 📊 报告范例

<!-- TODO: 加入报告截图 -->
<!-- <img src="assets/sample-report.png" alt="CRISP Reading 报告范例" width="100%"/> -->

> *截图即将加入——对任何书执行此技能即可产出你自己的报告。*

每份报告包含：

| 区块 | 深度 | 你会看到什么 |
|------|------|------------|
| 一句话评价 | 精华版 | 一句话捕捉这本书的核心价值 |
| TIPS 评分 | 精华版 | 四维度评分，告诉你这本书*为什么*值得读（或不值得） |
| 核心论点 | 精华版 | 3-7 个关键论点，可展开查看论证细节 |
| 关键概念 | 精华版 | 书中的核心词汇，用白话解释 |
| 精选引句 | 精华版 | 3-5 则最佳段落，非中文书附翻译 |
| 行动计划 | 精华版 | 3-5 个具体承诺，含时间、场景、行为 |
| 概念关系图 | 完整版 | SVG 图表呈现概念间的关联 |
| 批判视角 | 完整版 | 逻辑跳跃、证据不足、隐含假设 |
| 知识连结 | 完整版 | Zettelkasten 风格的跨书连结 |
| 延伸阅读 | 完整版 | 下一步该读什么，以及为什么 |

报告是一个**完全独立的 HTML 档案**——不需要伺服器、不需要框架、不需要网路。用任何浏览器打开即可。特色：

- **精华版 / 完整版切换** — 先看重点，想深入再展开
- **深色模式** — 跟随系统偏好，或手动切换
- **列印友善** — 自动展开所有区块、强制浅色模式
- **响应式** — 手机、平板、桌面都好读

## ✨ 更多特色

- **智慧分块** — 大型书籍自动切割、分批分析、智慧合并
- **PDF + EPUB** — PDF 用内建 pymupdf4llm；EPUB 可选用 [document-to-markdown](https://github.com/kcchien/skills) 技能
- **多语言输入** — 读任何语言的书，默认以简体中文输出（用户明确指定其他语言时遵循用户要求），原文引句保留
- **零 Token 渲染** — HTML 生成完全由脚本处理；Claude 的算力全花在思考上

## 🤝 相容的 AI Agent

| Agent | 安装方式 |
|-------|---------|
| [Claude Code](https://docs.anthropic.com/en/docs/claude-code) | `npx skills add kcchien/crisp-reading` |
| 其他相容 Agent | 任何能读取 `SKILL.md` 作为指令的 AI Agent |

> CRISP Reading 遵循开放的 `SKILL.md` 惯例。任何能发现并载入 `SKILL.md` 的 AI Agent 都能使用。

## 📋 前置条件

- 支援 Agent Skills 的 AI 编码助手（例如 [Claude Code](https://docs.anthropic.com/en/docs/claude-code)）
- Python 3.9+
- `pymupdf4llm`（`pip install pymupdf4llm`）— PDF 文字提取
- *（选用）* [document-to-markdown](https://github.com/kcchien/skills) 技能 — EPUB 支援

## 📄 授权

[MIT](LICENSE)

---

<div align="center">

<img src="assets/cover.png" alt="CRISP Reading — Your AI Reading Companion" width="100%"/>

# CRISP Reading

**Turn any book into understanding.**

<br/>

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)
[![Agent Skill](https://img.shields.io/badge/Agent_Skill-Compatible-blueviolet?style=flat-square)](#-compatible-agents)
[![Python](https://img.shields.io/badge/Python-3.9+-3776ab?style=flat-square&logo=python&logoColor=white)](#-requirements)
[![Methods](https://img.shields.io/badge/Reading_Methods-6_Integrated-e8a87c?style=flat-square)](#-philosophy)
[![Output](https://img.shields.io/badge/Output-Interactive_HTML-2d6a4f?style=flat-square)](#-sample-report)

An AI reading companion that deconstructs, critiques, and internalizes books — <br/>
then produces a beautiful, interactive HTML reading report.

[Quick Install](#-quick-install) · [What Can You Do](#-what-can-you-do-with-it) · [How It Works](#-how-it-works) · [Philosophy](#-philosophy)

</div>

---

> **CRISP** = **C**omprehend · **R**eview · **I**nternalize · **S**ynthesize · **P**ractice
>
> Five stages of deep reading: understand the structure, critically review the arguments, internalize through your own knowledge, synthesize into a coherent picture, and commit to practice.

Most AI "book summaries" give you a bullet list and call it a day. You walk away feeling like you read something, but nothing sticks.

**CRISP Reading** is different. It doesn't just summarize — it *reads* the book the way a thoughtful reader would: questioning the author's assumptions, stress-testing the arguments, connecting ideas to what you already know, and turning insights into concrete actions.

The output isn't a wall of text. It's an interactive HTML report — with collapsible arguments, curated quotes, critique sections, and a personal action plan — designed to feel like opening a beautifully typeset book, not scrolling through a dashboard.

## ⚡ Quick Install

```bash
npx skills add kcchien/crisp-reading
```

That's it. Your AI agent will automatically activate when you ask it to read or analyze a book.

> **Using Claude.ai desktop?** Download [crisp-reading.skill](https://books.kcchien.com/crisp-reading.skill), then upload at [claude.ai/customize/skills](https://claude.ai/customize/skills). See [step-by-step guide](https://github.com/kcchien/skills/blob/main/docs/install-crisp-reading.md).

## ✨ What Can You Do With It?

Just talk to your AI assistant naturally:

| You say | What happens |
|---------|-------------|
| *"Help me read this book"* + PDF | Extracts full text → deep analysis → interactive HTML report |
| *"Analyze 老残游记"* (title only) | Auto-downloads from 70,000+ public domain books → same deep analysis |
| *"Analyze Atomic Habits"* (not in library) | Analyzes from Claude's knowledge, clearly labeled |
| *"Is this book worth reading?"* | Quick TIPS 4-dimension evaluation, no fluff |
| *"I have reading notes — help me go deeper"* | Builds on your existing work, not starting over |
| *"Read chapters 1-5 first"* | Handles large books in chunks, merges into one report |

### Public Domain Book Library

No PDF? No problem. The skill automatically searches [Project Gutenberg](https://www.gutenberg.org) (via Gutendex API) and downloads the full text for analysis — zero manual effort.

- **70,000+** public domain books available
- **444+ Chinese classics** — 红楼梦, 西游记, 三国演义, 老残游记, 儒林外史, 孽海花, and more
- **CJK search** — type book titles in Chinese, Japanese, or Korean directly
- **Tens of thousands of English works** pre-1928 — Shakespeare, Austen, Dickens, Fitzgerald, and beyond
- Book not in the library? Falls back to Claude's knowledge, clearly marked in the report

## ⚙️ How It Works

**Three paths to the same deep analysis:**

<img src="assets/flow.png" alt="CRISP Reading — How It Works" width="100%"/>

| Input | What happens |
|-------|-------------|
| PDF / EPUB file | Extract full text → deep analysis → HTML report |
| Book title only | Auto-search 70,000+ public domain books via [Gutendex API](https://gutendex.com) → download full text → same deep analysis |
| Book title (not in library) | Analyze based on Claude's knowledge, clearly labeled as such |

The public domain library includes **444+ Chinese classics** (红楼梦, 西游记, 三国演义, 老残游记, etc.) and tens of thousands of English works pre-1928. CJK title search is fully supported — just type the book name in Chinese, Japanese, or Korean.

**Clear separation of concerns:**

| Responsibility | Who | Token Cost |
|----------------|-----|-----------|
| Text extraction, chunking, book info | `extract-text.py` | Zero |
| Public domain book search & download | Gutendex API | Zero |
| Reading comprehension, critique, synthesis | Claude | Context-dependent |
| HTML template rendering | `render-report.py` | Zero |

For large books (>80K tokens), the skill automatically splits the text into chunks, analyzes each batch, then merges all partial notes into one cohesive report — not a patchwork of fragments.

## 🧠 Philosophy

CRISP Reading fuses six proven reading methodologies into a single, coherent workflow. No single method covers everything; together they form a complete reading practice.

### The Six Methods

| Method | What It Contributes | Role in CRISP |
|--------|-------------------|---------------|
| **Adler's Analytical Reading** | Systematic comprehension — the four questions every reader should ask | Structural analysis: what is the book about, what are the arguments, is it true, what of it? |
| **TIPS Evaluation** (Fan Deng) | Four-dimensional book scoring — Toolability, Inspirability, Practicality, Scientificity | Quick triage: determines how deep the analysis should go (4-5 = skim, 6-8 = standard, 9-12 = full depth) |
| **Zettelkasten** (Luhmann) | Three-layer note structure — fleeting, literature, permanent | Knowledge integration: connects book ideas to your existing knowledge graph |
| **Feynman Technique** | "If you can't explain it simply, you don't understand it" | Output test: every concept in the report must be explainable in plain language |
| **Self-Explanation** | Pause and re-state in your own words — What / Why / Connection | Comprehension check: flags passages where understanding is shallow |
| **Steel-Manning** | Strengthen the author's argument before critiquing it | Intellectual honesty: critique the best version of the argument, not a strawman |

### Design Principles

1. **Honesty over completeness** — If the skill only has a book title (no PDF), it says so. It never fabricates details or invents quotes.
2. **Critique scales with evidence** — The weaker the scientific backing, the deeper the critique. A well-researched book gets 15-20% critical content; a self-help book built on anecdotes gets 30-40%.
3. **Methods stay invisible** — The report never mentions "Adler", "Zettelkasten", or "Steel-Manning". Readers see natural prose, not methodology labels.
4. **Actions must be specific** — Every action item has three parts: *when* (time), *where* (context), and *what* (concrete behavior). "Read more" is not an action; "Tomorrow morning, spend 15 minutes journaling about Chapter 3's framework" is.
5. **Leave room for thinking** — The report deliberately poses open questions rather than giving definitive verdicts. The goal is to spark the reader's own judgment.

## 📊 Sample Report

<!-- TODO: Add screenshot of a generated report -->
<!-- <img src="assets/sample-report.png" alt="Sample CRISP Reading Report" width="100%"/> -->

> *Screenshot coming soon — run the skill on any book to generate your own.*

Each report includes:

| Section | Depth | What You Get |
|---------|-------|-------------|
| One-line verdict | Essential | A single sentence that captures the book's core value |
| TIPS score | Essential | Four-dimensional rating that tells you *why* the book matters (or doesn't) |
| Core arguments | Essential | 3-7 key arguments, each expandable with supporting detail |
| Key concepts | Essential | The book's vocabulary, explained in plain language |
| Curated quotes | Essential | 3-5 best passages with translation (for non-Chinese books) |
| Action plan | Essential | 3-5 concrete commitments with time, context, and specific behavior |
| Concept map | Deep | SVG diagram showing how the book's ideas relate to each other |
| Critical perspectives | Deep | Where the author's logic breaks, evidence is thin, or assumptions are hidden |
| Knowledge links | Deep | Zettelkasten-style connections to other books and ideas |
| Further reading | Deep | What to read next, and why |

The report ships as a **self-contained HTML file** — no dependencies, no server, no JavaScript frameworks. Open it in any browser. It features:

- **Essential / Deep toggle** — Start with the highlights, expand when you want more
- **Dark mode** — Follows your system preference, or toggle manually
- **Print-friendly** — Expands all sections and forces light mode for clean printing
- **Responsive** — Reads well on phones, tablets, and desktops

## ✨ More Features

- **Smart chunking** — Automatically splits large books, analyzes in batches, merges intelligently
- **PDF + EPUB** — PDF via built-in pymupdf4llm; EPUB via optional [document-to-markdown](https://github.com/kcchien/skills) skill
- **Multilingual input** — Reads books in any language, always outputs in Simplified Chinese with original quotes preserved
- **Zero-token rendering** — HTML generation is fully scripted; Claude's context is spent on thinking, not formatting

## 🤝 Compatible Agents

| Agent | Install Method |
|-------|---------------|
| [Claude Code](https://docs.anthropic.com/en/docs/claude-code) | `npx skills add kcchien/crisp-reading` |
| Other compatible agents | Any agent that reads `SKILL.md` as instructions |

> CRISP Reading follows the open `SKILL.md` convention. Any AI agent that can discover and load `SKILL.md` files will work.

## 📁 What's Inside

```
crisp-reading/
├── SKILL.md                              # Agent instructions (entry point)
├── scripts/
│   ├── extract-text.py                   # PDF/EPUB → plain text
│   └── render-report.py                  # Analysis JSON → HTML report
├── references/
│   ├── json-schema.md                    # Output JSON structure spec
│   ├── analysis.md                       # Reading methodology details
│   ├── design-spec.md                    # HTML report design guidelines
│   └── ebook-library.md                  # Public domain book sources & API guide
└── assets/
    └── reading-report-template.html      # HTML template (851 lines)
```

## 📋 Requirements

- An AI coding assistant that supports Agent Skills (e.g., [Claude Code](https://docs.anthropic.com/en/docs/claude-code))
- Python 3.9+
- `pymupdf4llm` (`pip install pymupdf4llm`) — for PDF text extraction
- *(Optional)* [document-to-markdown](https://github.com/kcchien/skills) skill — for EPUB support

## 📄 License

[MIT](LICENSE)
