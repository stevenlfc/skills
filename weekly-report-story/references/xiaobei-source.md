# 小贝历史周报数据源

## 本地材料

默认资料目录为 `%LOCALAPPDATA%\WeeklyReportWorkspace`，本机路径为 `C:\Users\User\AppData\Local\WeeklyReportWorkspace`。优先读取其中最新且经核对的周报数据。实际工作内容保存在资料目录，技能目录保存操作说明和采集脚本。

2026-11-30 已取得以下文件，后续使用时应检查是否存在更新。

- `xiaobei-2026-11-recent-four.json`，4 期结构化正文。
- `xiaobei-2026-11-recent-four.md`，对应的阅读版原文。

这批数据覆盖 2026-11-02 至 2026-11-29。JSON 为数组，每条含 `id`、`from`、`to`、`submittedAt`、`source`、`sections`、`cooperation`、`attachmentCount`。`sections` 是含 `title` 和 `text` 的数组。正文保留原始字段，阅读版适合直接引用。附件数量仅表示原汇报存在附件，使用附件内容前需读取实际文件。

## 已观察到的采集路径

电脑版企微内小贝页面的右上角 `…` 菜单有“在浏览器中打开”和“复制链接”。本机曾通过前者打开已登录的 Chrome 页面 `https://report.ke.com/`。后续使用时先确认当前页面和登录状态。

首页“我的汇报”对应 `https://report.ke.com/?tab=mine`。Network 面板已观察到以下只读接口。

| 用途 | 请求 |
| --- | --- |
| 本人汇报首批索引 | `GET https://report.ke.com/api/v2/report/list/my?pageSize=20` |
| 本人汇报后续索引 | `GET https://report.ke.com/api/v2/report/list/my?sinceId={上一批末条id}&page={同一id}&pageSize=20` |
| 单条正文 | `GET https://report.ke.com/api/v2/report/{idStr}` |

观察到列表以数组返回，`columns` 为 null。详情返回 `columns`，其中 `columnName`、`text` 为栏目名和正文。已提交小贝周报的样本字段为 `tempId=3`、`periodType=2`、`state=1`，采集时核对当前响应语义。`reportDateStart`、`reportDateEnd` 为毫秒时间戳，按 Asia/Shanghai 转换覆盖日期。详情需与本人列表中的编号、汇报人匹配。

## 刷新与完整性

复用已登录页面正常读取权限内的“我的汇报”。逐页遍历列表，过滤已提交周报，再逐条读取详情。重复游标、非 JSON 响应、登录失效、详情编号或汇报人不一致时停止该次采集并保留已验证的进度。去重并逐条核对正文取得情况，记录首末日期、索引数、成功详情数、缺失编号和终止条件。列表不足一页时再确认已遍历结束。

参考脚本位于 [../scripts/export-xiaobei.js](../scripts/export-xiaobei.js)，在已登录的小贝同源网页环境下运行会读取本人历史并下载 Markdown。脚本的解析、Markdown 输出和分页参数传递已用真实四期响应及模拟请求验证。全量在线执行仍待验证，Chrome 曾出现控制台粘贴保护。按照当前浏览器工具能力选择正常页面操作与网络记录，遇到需要用户完成的浏览器步骤时说明具体原因。可用 HAR 响应解析已实际加载的详情作为补充采集方式。

每次导出保留覆盖范围与完成状态。全量尚未成功时，基于已取得内容写作并注明范围。会话凭据由当前登录环境管理，技能文件保存接口契约即可。
