# 非接口例子：材料、处理、成果

使用者想了解“成果用了哪些材料，材料如何被处理”，并确认采用三列、自左向右阅读。模型的 kind 为 material、operation、artifact，未引入接口、数据库或参数。

选择月度说明时查看多个实际输入；选择单条输入关系时不吸入另一处理步骤的无关旁支；分组只保留指定关系。独立备忘没有关联，依然可以选择并说明。

此例采用与接口例相协调的浅灰蓝/白/蓝绿视觉体系，重点成果使用浅金底，当前选择用加粗蓝框。要换成时间线或深色风格，先讨论阅读目的与偏好，再更换布局或主题，而非硬套本例。

在 Skill 目录运行：

```bash
python scripts/render_html.py examples/document-lineage/model.json examples/document-lineage/view.json --output examples/document-lineage/example.html
```

检查方向、证据、分组交集、孤立节点和实际浏览器可读性；不要将结构检查称为视觉验收。
