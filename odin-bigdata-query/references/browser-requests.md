# Odin 页面请求链路

此处用于识别网页请求及排查，无需为正常查询手工重放这些请求。用当前页面请求核对版本和入参。

| 页面动作 | HTTP 请求 | 关联字段 |
| --- | --- | --- |
| SQL 参数检查 | `POST /api/param/checkAndReplaceParam` | `sql` |
| 提交 SQL | `POST /api/query/v2/linePermit` | `sql`、`engine`、`queueType`、`projectId`、`dataStoreName`、`clusterId`，响应返回 `data.queryId` |
| 等待执行 | `POST /api/query/progress/v2` | 请求体 `queryid`，页面在进度到 100 后继续 |
| 读取预览 | `POST /api/history/get-query-data` | 请求体 `queryid` |
| 检查下载审批 | `GET /api/download/bpm/check/v2` | 查询参数 `queryId`，响应含 `data.needSendBPM` |
| 导出 | `GET /api/download` | 查询参数 `fileType`、`queryid`、`ts`（毫秒时间戳）。CSV 为 1，制表符文本为 2，Excel 为 4 |

普通下载在确认导出格式之后用隐藏 iframe 发起。Chrome Network 选 All，再筛 `/api/download`。2026-11-30 已在登录的 Chrome 中用常量查询验证过执行、结果显示及 CSV 读取。页面当前是否可用以本次操作为准。

[查询页面代码](https://s1.ljcdn.com/newAdhoc-static/p__partOne__selfQuery__index.2142758f.async.js) · [请求封装](https://s1.ljcdn.com/newAdhoc-static/487.5e0e6836.async.js)
