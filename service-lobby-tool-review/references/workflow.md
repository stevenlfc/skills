# 读取、数据与比较约定

## 后台读取

默认测试入口 `http://test-service-lobby.ttb.test.ke.com/admin`；生产 `https://service-lobby.ke.com/admin`。当次用户明确的地址优先；不同环境ID独立。

| 方法/路径 | 作用 |
| --- | --- |
| `POST /admin/api/tools/query`，`{"page":1,"pageSize":100}` | 完整分页，核对total和ID唯一性。不要只取第一页或只查启用。 |
| `GET /admin/api/tools/{id}` | 当前definition、启停及运行版本。 |
| `GET /admin/api/mcp-configs` | 通过全部配置的toolIds反查所有MCP引用，按真实返回解析data包装。 |

常见详情字段：`definition.toolName/capabilityName/toolDescription/invocation`、记录顶层`enabled/runtimeRevision`。不输出 `invocation.headerConfig`、`authConfigRef`、请求映射固定headers、Token或Cookie；指纹需说明覆盖范围。

POST query仍是读取。本 Skill 不调用update/delete/enabled或MCP保存接口。用目标环境已授权凭据，不跨环境试Token或为盘点改权限。API与分类随上线改变，先回查；例如旧版RSP可能用配置文件圈选，新版可后台按ID绑定，旧错误只能作为历史。

## 源码证据

按方法及路径定位项目，记录入口、实际实现、DTO及影响拟名的事实：过滤还是透传、展示开关还是已填值、分页白名单、来源限制、草稿还是正式提交、日志/通知/外部写入。固定值来自网关映射、登录用户或配置时，不能全写成模型入参。

生产Schema缺约束、本地DTO多字段时分别说明；不据此断言生产实际返回。源码不等于部署制品，不用真实创建、取消、发消息来验证名字。没有实现时保持未拟名。

## 渲染数据约定

输入兼容既有稿件，必填根部`tools`列表，每项需`id/name`。其余按证据填入：

```json
{
  "title": "工具命名审阅稿",
  "environment": "production",
  "adminUrl": "https://example.invalid/admin",
  "time": "读取时间，带时区",
  "scopeNote": "所选范围、排除项及数量",
  "executionNote": "仅审阅；或具体已确认计划及执行状态",
  "globalNameCheck": {"status": "未查询或已实时核对", "checkedAt": "核对时间"},
  "tools": [{
    "id": 100,
    "name": "current_tool_identifier",
    "family": "对应项目",
    "capability": "当前名称",
    "enabled": false,
    "behavior": "接口动作及数据范围",
    "reason": "拟名依据或未改背景",
    "decision": "待审阅",
    "inputSummary": "关键业务参数及约束",
    "outputSummary": "实际返回内容",
    "invocation": {"httpMethod": "GET", "requestUrl": "https://example.invalid/query", "inputSchema": {}, "outputSchema": {}},
    "currentMcpRefs": [{"code": "domain/module", "name": "展示名称", "url": "https://example.invalid/mcp/domain/module"}],
    "proposed": "proposed_identifier",
    "proposedTitle": "拟改中文名称",
    "notes": ["版本或授权边界"],
    "evidence": [{"file": "源码绝对路径", "line": 1, "class": "Controller", "method": "query", "source": "方法正文", "calls": [], "dtos": []}]
  }]
}
```

`behavior`缺省显示reason；输入摘要缺省用Schema字段名；输出摘要缺省用源码返回类型或提示查看Schema；引用缺省可用currentMcps/mcps编码列表。不用这些显示缺省值替代接口研究。同一工具多个引用保持一个工具行。

全局重名状态由调用者实时核对后提供。渲染器只识别当前输入中的重复拟名，不凭此证明线上无冲突。无需加入发布参数或凭据。

## 两环境比较

1. 真正的拟改标识/中文名差异放前面；差异为0也明确写0。
2. 分开统计有拟名且一致、仅单边有拟名、两边均无拟名。
3. 单边审阅条目核查另一环境全量工具是否已采用语义标识，不能直接称缺少能力。
4. 状态、引用、Schema/映射各自计数，可同时命中多种标签；拟名一致筛选必须包含同时有配置差异的那些条目。

排除类别、删除工具、解除暂缓、纳入计划后重新计算集合，不能只改摘要数字。比较稿需标注快照及集合，不能把配置差异混成名字差异。
