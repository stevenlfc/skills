# 按需使用辅助工具

三个脚本仅使用 Python 标准库，路径相对于本 Skill。输入为 UTF-8 JSON。输出已存在时拒绝覆盖；确认要替换后才使用 `--force`。不会联网、执行 SQL 或写飞书。

## Canvas

```shell
python scripts/render_canvas.py diagram.json lifecycle.canvas
python scripts/render_canvas.py diagram.json lifecycle.excalidraw --format excalidraw --style sketch
```

```json
{
  "nodes": [
    {"id": "raw", "text": "原始接入\n输出：原始事件", "kind": "data"},
    {"id": "clean", "text": "清洗核定\n输出：已核定明细", "kind": "process"},
    {"id": "deliver", "text": "业务交付", "kind": "output"},
    {"id": "retry", "text": "失败处理", "kind": "exception", "x": 400, "y": 240}
  ],
  "edges": [
    {"from": "raw", "to": "clean", "label": "原始事件"},
    {"from": "clean", "to": "deliver", "label": "核定通过"},
    {"from": "clean", "to": "retry", "label": "核定失败", "fromSide": "bottom", "toSide": "top"}
  ]
}
```

通过 `--style clean|sketch|dark` 选择三种风格，预览见 [样式选择](diagram-styles.md)，默认 clean。支持顶层 `palette` 覆盖，节点可单独设置 `color`、`x`、`y`、`width`、`height`。优先遵循用户示例，同类节点同色，异常不能只靠颜色表达。不要未经请求为了配色专门浏览网站；用户要求寻找参考时再检索。

脚本支持 JSON Canvas 和 Excalidraw 基本文件；需在原生工具里打开并检查拥挤、截字和连线。节点较多时手调坐标，不能把格式生成成功称作视觉验收。Excalidraw 生成的箭头尚未绑定节点，移动节点后需重生成或手调；复杂布线可用原生编辑器完善。飞书嵌图和 PNG 渲染不由此脚本完成。

## DDL

```shell
python scripts/generate_ddl.py table.json table.sql
```

```json
{
  "dialect": "spark-iceberg",
  "table": "iceberg.example.cleaned_event",
  "comment": "示例清洗明细，不是业务必填模型",
  "columns": [
    {"name": "event_id", "type": "STRING", "comment": "事件标识"},
    {"name": "pt", "type": "STRING", "comment": "业务分区"}
  ],
  "partition_by": ["pt"]
}
```

这是 Spark Iceberg 普通列/标识分区建表辅助器，支持显式 `nullable: false`，只检查重复字段和分区引用。类型由作者提供；不自动推导业务键，不将 Iceberg 当作强制唯一的在线数据库。复杂分区转换、属性和其他方言直接人工写 DDL，遵守项目约束，不硬套脚本。

生成后核对目标运行版本、类型、注释、存储粒度、分区与真实查询条件；语法是否可执行仍需目标引擎验证。

## 本地交付检查

```shell
python scripts/check_delivery.py plan.md
```

检查常见 Markdown 本地链接/图片是否存在、围栏代码块是否闭合；发现问题仅报告，退出码仍为 0。它不检查远端链接有效性、飞书渲染、图文业务一致性或完整 Markdown 语法。采用其他文档格式时直接使用对应工具核验，不先转换成 Markdown 只为跑检查。
