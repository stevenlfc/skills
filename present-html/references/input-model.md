# 关系图分支的输入模型

本约定仅服务关系图查看器。读书笔记、文章、计划等普通内容不需要该格式，也无需先建立关系模型。

使用者已有格式时优先适配；没有既定格式时采用下面的可移植约定。与关系分析能力解耦，无需安装任何其他 Skill。

配套渲染器读取 schema_version=1 的 JSON：

- `title`，可选 `scope`。
- `nodes`: 每项 `id`, `kind`, `label`；可选 `description`, `properties`（字典）, `markers`（字符串列表）, `evidenceIds`。
- `relations`: 每项 `id`, `from`, `to`, `kind`, `label`；可选 `direction`（directed / undirected，默认 directed）, `status`（verified / inferred / unresolved / illustrative，默认 unresolved）, `condition`, `properties`, `evidenceIds`。
- `evidence`: 可选；每项 `id`, `source`，以及可选 `locator`, `revision`, `note`。
- `groups`: 可选；每项 `id`, `label`, `nodeIds`；可选 `relationIds` 限定该组实际关系。

对象与关系 kind 是开放的领域角色，不是技术枚举。属性的值可以是标量、数组或对象。状态与方向来自数据，渲染器不把“有箭头”当成因果证明。已证实关系应有能够支持它的证据。

支持同一实体在不同阅读角色中各有一个角色节点，但应保留共同 entityId 或说明。分组不必互斥。显式 relationIds 可避免重叠分组中两端都在场却不属于本组的关系被意外纳入。

这只是配套工具能直接读取的形状；领域字段不必硬塞进接口或参数名。将其他格式转换时保留原始语义、条件、证据和必要路径。
