# HTML 报告产出指引

> 互动式单页阅读报告，含深色模式与 Copy as Markdown。填充模板时，严格遵循以下规范。

---

## 设计哲学：静谧书房

像翻开一本精装书的内页。安静、克制、让内容自己说话。

**三个原则：**
1. **内容优先** — 排版服务于阅读，不服务于装饰
2. **克制** — 只用一个 accent 色，只用必要的视觉元素
3. **呼吸** — 慷慨的留白，让每个段落都有空间

## 模板位置与使用流程

模板：`assets/reading-report-template.html`（由 render-report.py 自动读取并填充，Claude 不需要载入模板档案）

1. Claude 产出分析 JSON（依 json-schema.md）
2. 执行 `python scripts/render-report.py analysis.json -o report.html`
3. 脚本自动读取模板、填充、输出 HTML

> **注意**：仅在需要理解或修改 HTML 结构时才读取模板档案。正常分析流程不需要载入。

## 模板区块与内容对应

| Placeholder | 说明 |
|-------------|------|
| `{{BOOK_TITLE}}` | 书名 |
| `{{BOOK_AUTHOR}}` | 作者（若有中文译名则显示为「中文译名（原文）」） |
| `{{ONE_LINE_REVIEW}}` | 一句话评价（15-25 字） |
| `{{BOOK_TYPE_TAG}}` | 书的类型标签 |
| `{{BOOK_INTRODUCTION}}` | 书籍简介（3-5 句），位于 header 下方 |
| `{{TIPS_SCORES_HTML}}` | TIPS 四维度评分区块（含圆点指示器与等级表） |
| `{{CORE_ARGUMENTS_HTML}}` | 用 `details.argument` 可展开结构（见模板范例） |
| `{{KEY_CONCEPTS_HTML}}` | 用 `div.concept` 垂直列表（见模板范例） |
| `{{QUOTES_HTML}}` | 用 `blockquote.quote` 结构（见模板范例） |
| `{{ACTION_CARDS_HTML}}` | 用 `div.action-item` 结构，CSS 自动编号（见模板范例） |
| `{{CONCEPT_RELATIONS_SVG}}` | 内嵌 SVG（使用固定色板，见下方） |
| `{{CRITICAL_PERSPECTIVES_HTML}}` | 纯散文 h3 分段 |
| `{{META_KNOWLEDGE_HTML}}` | 思维模型区块，用 `div.meta-item` |
| `{{ZETTELKASTEN_HTML}}` | 用 `li` 列表 |
| `{{FURTHER_READING_HTML}}` | 用 `div.further-item` |
| `{{GENERATION_DATE}}` | YYYY-MM-DD 格式 |

## 书籍简介区块

- 位于 header 之后、TIPS 评分之前
- 安静的段落式呈现，与「静谧书房」风格一致
- 使用 serif 字体，色彩采用 `--color-body`

## TIPS 评分区块

- 位于书籍简介之后、toolbar 之前
- 每个维度显示：维度中文名 + 圆点指示器（● 实心 = 已得分，○ 空心 = 未得分，共 3 颗）
- 圆点用 accent 色（`--color-accent`），空心用 muted 色（`--color-muted`）
- 总分以「N / 12」格式显示，附简评文字
- 底部附评分等级参考表：`4-5 一般 | 6-8 好书 | 9-12 非常值得深读`
- 视觉风格：克制，不用彩色条/图表

## 工具列按钮

- 所有按钮统一为 **icon + 文字** 格式，使用 `.toolbar-btn` 类别
- 复制为 Markdown：剪贴簿 SVG icon + 「复制为 Markdown」文字
- 深色/浅色模式切换：月亮/太阳 icon + 「深色模式」/「浅色模式」文字
- JS 逻辑：Copy 按钮复制后显示「已复制」回馈（2 秒后恢复）

## 色彩与主题

所有 design token 定义在模板的 `:root` CSS 变数中，**以模板为 source of truth**。填充模板时不修改 CSS 变数。

- 预设跟随系统偏好（`prefers-color-scheme`）
- 使用者可透过工具列按钮手动切换
- 深色模式不是把浅色反转——而是模拟夜晚书房的暖色调光
- accent 色只用于：引句左边线、section label、行动编号、tab 底线、TIPS 分数圆点

### 概念关系图 SVG 固定色板

SVG 内不支援 CSS 变数，使用以下**固定色板**（深色节点 + 浅色文字风格）。Claude 产出 SVG 时**必须从此色板中选色**：

**节点色板（背景 / 文字 / 边框）：**

| 用途 | 背景 | 文字 | 边框 |
|------|------|------|------|
| 主要/核心概念 | `#1e293b` | `#f8fafc` | `#334155` |
| 红色系 | `#7f1d1d` | `#fecaca` | `#991b1b` |
| 绿色系 | `#14532d` | `#bbf7d0` | `#166534` |
| 蓝色系 | `#1e3a5f` | `#bfdbfe` | `#1e40af` |
| 紫色系 | `#4a1d6e` | `#e9d5ff` | `#6b21a8` |
| 棕色系 | `#713f12` | `#fde68a` | `#92400e` |
| 灰色系 | `#374151` | `#e5e7eb` | `#4b5563` |

**连接线与标注：**
- 箭头/连接线：`#64748b`，宽度 `1.5px`
- 标注文字：`#94a3b8`，字号 `10px`
- 箭头用 `marker-end`，fill 同线色

**共同规则：**
- 节点圆角 `rx="8"`
- 节点字号 `13-14px`，sans-serif
- SVG 外层已有 `.relations` 背景色（`--color-accent-light`），不需要在 SVG 内加背景
- 同一张图中，每个节点选用不同色系以增加辨识度
- SVG 不需要支援深色模式（被 `.relations` 背景包裹，视觉上已统一）

## 填充规则

- 所有内容用自然语言，不含方法论术语
- 引述翻译：英文原文 + 中文翻译并列，都放在 `quote__text` 内
- HTML 安全：所有使用者内容需转义特殊字元
- 保持模板的内嵌 CSS 和 JS 不变，只替换内容区块
- **严格遵守禁止清单**（见下方）

## 禁止清单

| 禁止项目 | 原因 |
|---------|------|
| Emoji 作为图示 | 破坏排版的安静感 |
| 卡片阴影（box-shadow） | 增加视觉噪音 |
| 悬停浮起效果（translateY） | 不必要的花俏 |
| 渐层背景 | 分散注意力 |
| 彩色标签/徽章 | 色彩应该极度克制 |
| 圆角卡片 grid 排列 | 像仪表板，不像书 |
| 粗体边框或装饰线 | 保持安静 |
| 超过一个 accent 色 | 克制是核心 |

## 响应式与列印

- 640px 以下：字级降 1px、页面 padding 收缩、tab 间距缩小、toolbar 自动换行
- 列印时：隐藏 toolbar 和 tab 导航，展开所有收合区块，强制浅色模式

## 产出条件

所有模式均产出 HTML 报告（见 SKILL.md 决策矩阵）。
