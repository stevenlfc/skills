# 可移植关系模型

适用于没有既定格式、需要交给展示工具的场景。用户已有模型时优先适配，不要求为了统一格式丢失信息。所有集合中的 ID 是稳定标识，不取决于排列顺序或视觉坐标。

## 顶层

- `schema_version`: 当前配套工具使用 `1`。
- `title`: 人能够理解的主题。
- `scope`: 可选文本，声明目标、版本、边界与缺失材料。
- `nodes`: 对象。
- `relations`: 关系；同一对对象可以有多种关系。
- `evidence`: 可选的证据目录。
- `groups`: 可选分组，可以重叠。

## 对象

`id`、`kind`、`label` 必填；`kind` 由领域决定，例如 task、person、document、operation、store，不是固定技术枚举。

可选：`description`、`properties`（属性字典）、`markers`（如 important）、`evidenceIds`。同一实体的不同角色节点可在 `properties.entityId` 中保留共同身份，并在说明中表达角色差异。

## 关系

`id`、`from`、`to`、`kind`、`label` 必填。`from` 和 `to` 引用对象 ID；`kind` 表示语义，不表示颜色。

- `direction`: `directed`（默认）或 `undirected`。无向关系不宣称上下游。
- `status`: `verified`、`inferred`、`unresolved`、`illustrative`。未写时为 `unresolved`。
- `condition`: 可选，成立条件。
- `properties`: 可选，例如字段映射、转换、版本、发生时间或路径，不限定业务属性。
- `evidenceIds`: 证据 ID 列表。`verified` 至少一项，但有引用不代表已证明。

多个字段可以作为关系属性；当使用者希望单独选择、筛选或呈现字段映射时，也可以把映射抽象为中间对象。不要为每次赋值都制造节点。

## 证据

`id`、`source` 必填。`source` 可以是文件、网址、用户提供的材料标识；不包含凭据。

可选：`locator`（原始行号、页码、事件 ID 等）、`revision`、`note`。引用要支持实际主张，不能用目录存在或启动文件证明远端实现。来源是否当前有效由分析者核对。

## 分组

`id`、`label`、`nodeIds` 必填；可选 `relationIds`。

- `nodeIds` 是该组中有意义的对象集合，不限于入口，也不强制互斥。
- 有 `relationIds` 时只包含这些关系，并要求两端都在该组对象中。
- 未指定时，配套展示器使用两端都在组内的关系。可能出现无关连接的重叠分组应显式列出 `relationIds`。
- 如何分组属于任务语义；展示器不能用任意递归深度代替经过确认的范围。

交接时检查原始事实、概览与必要明细仍可对应。模型允许领域属性，但不写入 CSS 类名、坐标、列数或视觉颜色。
