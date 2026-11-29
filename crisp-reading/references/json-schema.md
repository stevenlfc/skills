# 分析 JSON Schema

> Claude 分析完成后，依此结构产出 JSON，交由 render-report.py 渲染为 HTML。

```json
{
  "slug": "almanack-of-naval",           // 用于档名
  "book_title": "纳瓦尔宝典（The Almanack of Naval Ravikant）",
  "book_author": "Eric Jorgenson",
  "book_author_zh": "艾瑞克·乔根森",    // 作者中文译名（选填，有公认译名时填写）
  "book_type_tag": "自我成长",            // 书型标签（见 analysis.md 书型分类）
  "one_line_review": "一句话评价（15-25 字）",
  "book_introduction": "书籍简介（3-5 句），涵盖主题、作者背景、书的定位",

  "tips_scores": {
    "T": 2,
    "I": 3,
    "P": 2,
    "S": 1,
    "total": 8,
    "verdict": "好书"
  },

  "core_arguments": [
    {
      "title": "论点标题",
      "body": "论点说明文字，纯文字或含 inline HTML（如 <strong>、<em>）。render-report.py 会自动侦测 HTML 标签"
    }
  ],

  "key_concepts": [
    {
      "name": "概念名称",
      "definition": "白话解释",
      "boundary": "适用条件与失效边界（选填，仅在概念有明确边界时填写）"
    }
  ],

  "concept_relations_svg": "<svg>...</svg>",  // 概念关系图（可选，见 design-spec.md SVG 配色）

  "critical_perspectives": [
    {
      "title": "批判面向标题",
      "content": "批判内容（纯文字或 HTML）"
    }
  ],

  "quotes": [
    {
      "text": "引句内容（英文书附中文翻译）",
      "source": "来源（章节/页码）"
    }
  ],

  "actions": [
    {
      "title": "行动标题",
      "description": "行动说明",
      "when": "时间",
      "context": "场景",
      "action": "具体做法"
    }
  ],

  "zettelkasten": [
    {
      "type": "permanent",           // "fleeting" | "literature" | "permanent"
      "concept": "概念名称",
      "reason": "为什么连结",
      "links_to": "连结到哪本书或哪个知识体系（选填）"
    }
  ],

  "meta_knowledge": [
    {
      "lens": "思维模型名称",
      "description": "这个模型怎么用、能看到什么",
      "delta": "读完前后，你对这件事的理解有什么不同"
    }
  ],

  "further_reading": [
    {
      "title": "《穷查理的普通常识》（Poor Charlie's Almanack）— Charlie Munger",
      "reason": "为什么推荐"
    }
  ]
}
```

## 栏位说明

| 栏位 | 必填 | 说明 |
|------|------|------|
| slug | ✅ | 英文 kebab-case，用于输出档名 |
| book_title | ✅ | 书名。英文书有中文译名时用「中文书名（原文）」格式，如「纳瓦尔宝典（The Almanack of Naval Ravikant）」；无译名则用原文；中文书直接用中文书名 |
| book_author | ✅ | 作者原文名 |
| book_author_zh | 选填 | 作者中文译名。有公认中文译名时填写；render-report.py 会自动组合为「中文译名（原文名）」格式显示 |
| book_type_tag | ✅ | 书型标签（如「理论思想」「工具技术」） |
| one_line_review | ✅ | 一句话评价，15-25 字 |
| book_introduction | ✅ | 书籍简介（3-5 句），涵盖主题、作者背景、书的定位。显示在 HTML 报告 header 下方 |
| tips_scores | ✅ | TIPS 四维度评分（T/I/P/S 各 1-3 分）、total、verdict（总分解读） |
| core_arguments | ✅ | 全书 3-7 个核心论点 |
| key_concepts | ✅ | 关键概念列表 |
| concept_relations_svg | 选填 | 内嵌 SVG（见 design-spec.md 配色规范） |
| critical_perspectives | ✅ | 批判视角，可为阵列或纯字串 |
| quotes | ✅ | 精选引句（3-5 则） |
| actions | ✅ | 行动承诺（3-5 个），需含 when/context/action |
| zettelkasten | ✅ | 知识连结笔记 |
| zettelkasten[].links_to | 选填 | 跨书或跨领域的连结点（仅 permanent 类型建议填写） |
| meta_knowledge | ✅ | 可跨域迁移的思维模型，2-4 笔。每笔含 lens（模型名称）、description（怎么用）、delta（认知变化） |
| key_concepts[].boundary | 选填 | 概念的适用条件与失效边界（仅在概念有明确边界时填写） |
| further_reading | ✅ | 延伸阅读推荐。title 格式：「《中文书名》（原文）— 作者」，如「《穷查理的普通常识》（Poor Charlie's Almanack）— Charlie Munger」；无中文译名则用原文 |

「选填」栏位在资讯不足时可省略；render-report.py 会自动处理空值。
