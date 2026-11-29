# 读书 Skill → HTML 呈现：无需关系建模

`notes.md` 模拟一个读书 Skill 已交付的笔记。`body.html` 按已确认的阅读目标组织为问题、概念对照、应用和回忆练习。没有调用关系分析，也没有 nodes/relations、model.json 或 view.json。

本例的结构是一次具体选择，不是所有读书页面的模板。新任务应先理解阅读目的，询问尚未确定的结构；不为了复用本例强制把一本书分成四部分。

视觉沿用浅灰蓝背景、白色内容区、深蓝灰正文、蓝色导航、绿色解释提示和金色重点。长正文保持阅读行宽；概念对照在宽屏为两栏，窄屏自然合为单列。交互使用导航与原生折叠提示，不强加关系筛选或连线。

在本 Skill 目录生成：

```bash
python scripts/render_page.py examples/reading-notes/body.html --title "从看过到能用：一次阅读自检" --intro "把已有笔记组织成可阅读、可回忆、可实践的一页。" --output examples/reading-notes/example.html
```

仅在确认更新已有示例时加 `--force`。脚本只组装页面，不代替读书理解、布局协商或浏览器视觉验收。
