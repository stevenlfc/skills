# 小额赔付需求示例

本例来自“租客小额赔付增加赔付性质和金额明细”的多轮讨论，用于展示如何把用户判断融入 Stage0–5。它是方法示例，不替代当前代码和 PRD 的重新核验。

## Stage0：项目地图

| 项目 | 职责 | 类型 | 本需求处理方式 |
|---|---|---|---|
| `private-domain-lease`（业务称 `huiju-private-domain-lease`） | 租客后端服务 | Java 后端 | 已确认检查接口、司南 DTO、落库和测试 |
| `customer-service-workbench` | 租客前端服务 | React 前端 | 检查租客工作台表单和接口调用 |
| `home-lease-m-puzu` | 省心租普租业主侧边栏 | Vue + Node 前端项目 | 检查业主侧入口是否复用该接口 |
| `rent-mobile-v2` | 租赁 H5 | H5 + Node | 检查 H5 入口和接口代理 |
| `rent-cloud-housekeeper` | 云管家线索、房源前端 | React + Node 前端项目 | 检查云管家入口和接口代理 |

五个项目都进入需求排查范围；只有定位到页面或调用证据后，才把对应前端标记为确定改动项目。

## Stage1：分阶段数据流

阶段一：前端采集

```mermaid
flowchart LR
    A["小额赔付表单"] --> B["多选赔付性质"]
    B --> C["payNature: List<String>\n选择 1、4"]
    A --> D["按性质录入金额"]
    D --> E["前端拼接 costDetail\n问题根治型：30元,无责和解型：50元"]
    A --> F["计算 compensateCost"]
```

阶段二：后端入口与分支

```mermaid
flowchart LR
    A["POST /secure/trusteeship/ticket/sinan/create"] --> B["SecureSiNanTicketController#create"]
    B --> C["SiNanTicketService#create"]
    C --> D{"compensateReq 是否为空"}
    D -->|是| E["普通司南工单\n沿用现有流程"]
    D -->|否| F["createCompensateTicket"]
```

阶段三：校验和司南参数组装

```mermaid
flowchart LR
    A["SinanCompensateCreateReq"] --> B["校验 payNature 列表非空"]
    B --> C["逐项校验 1/2/3/4"]
    A --> D["校验 costDetail"]
    C --> E["SinanCompensateTicketCreateSourceReq.payNature"]
    D --> F["SinanCompensateTicketCreateSourceReq.costDetail"]
    E --> G["直接透传给司南"]
    F --> G
```

阶段四：创建与本地落库

```mermaid
flowchart LR
    A["司南 createCustomerWithCompensate"] --> B["返回 ticketId / compensateId"]
    B --> C["保存物理表 lease_ticket_sinan_compensate_relation"]
    C --> D["cost_detail = 前端传入 costDetail"]
```

阶段五：异步状态

```mermaid
flowchart LR
    A["司南赔付状态变化"] --> B["Kafka"]
    B --> C["赔付消费与状态更新"]
    C --> D["沿用现有回调和触达流程"]
```

## 已确认字段口径

| 字段 | 最终口径 | 后端动作 | 去向 |
|---|---|---|---|
| `payNature` | `List<String>`，可多选；值为 `1/2/3/4` | 列表非空、逐项校验、直接透传 | 司南同名列表字段 |
| `costDetail` | 前端传入拼接字符串 | 后端不拼接；校验、透传并落库 | 司南 + `lease_ticket_sinan_compensate_relation.cost_detail` |
| `compensateCost` | 前端传入赔付总金额 | 沿用现有金额校验 | 司南和现有金额字段 |

赔付性质：`1-问题根治型`、`2-房屋/服务瑕疵补偿型`、`3-财损/人身赔偿型`、`4-无责和解型`。

## 确认改动与人工事项

| 改动点 | 项目/位置 | 具体动作 | 人工事项 |
|---|---|---|---|
| 接口入参与校验 | `private-domain-lease` / `SinanCompensateCreateReq` | `payNature` 改为 `List<String>`；校验列表及枚举；接收 `costDetail` | 调用方同步数组格式 |
| 司南请求 | `SinanCompensateTicketCreateSourceReq`、`SiNanTicketService` | 司南 DTO 使用 `List<String>` 并直接映射 | 与司南契约联调 |
| 本地金额明细 | 关系实体与 `createCompensateTicket` | 保存 `costDetail` 到 `cost_detail` | DBA 执行 DDL |
| 前端表单 | 在四个前端项目中定位实际入口 | 多选、拼接 `costDetail`、提交 `payNature` 数组 | 产品/前端确认实际页面归属 |
| 接口文档 | 落兵台项目 `17869` 接口 `1848029` | 把 `payNature` schema 更新为数组 | 外部文档修改需用户授权 |
| 数据同步 | ODS/数据平台 | 评估同步 `cost_detail` | 数据侧确认字段和上线时间 |

数据库 SQL 必须原样进入技术方案：

```sql
ALTER TABLE lease_ticket_sinan_compensate_relation
    ADD COLUMN `cost_detail` VARCHAR(512) NOT NULL DEFAULT '' COMMENT '金额明细' AFTER `compensate_cost`;
```

## Stage2：判断分类示例

| 用户判断 | 分类 | 回填位置 |
|---|---|---|
| `payNature` 从逗号字符串改为 `List<String>` | 具体改动点 + 具体动作 | 字段口径、前后端契约、校验、司南 DTO、测试 |
| `costDetail` 由前端拼好，后端不用拼接 | 流程过程判断 + 具体动作 | 前端阶段、后端校验/透传、落库 |
| 物理表新增 `cost_detail` | 具体改动点 | 数据库方案、实体、保存逻辑、人工 DDL |
| 异步回调沿用 | 流程过程判断 | 沿用流程，不列为代码改动 |

仍需讨论的问题只能保留真正未确认项，例如实际前端页面归属、旧调用方兼容策略、详情是否需要回显、ODS 是否同步。

## Stage3–4：执行和检查示例

- 为每个确定改动的项目各开一个实现子 agent；同一项目不拆成多个 agent。
- 新开独立检查 agent，从前端 JSON 数组一直检查到司南参数 Map，确认序列化后仍为数组。
- 检查 `costDetail` 从前端到司南和关系表的两条去向。
- 后端至少执行目标单测和多模块 Maven 编译；前端至少执行类型检查或测试构建。
- 确认 SQL、代码、技术方案和接口文档中的类型一致。

## Stage5：本例的需求变更

旧口径：`payNature` 为逗号分隔字符串，如 `"1,4"`。

新口径：`payNature` 为 `List<String>`，JSON 示例为 `["1","4"]`，从接口入参到司南入参全链路保持列表。

影响位置：前端请求体、后端请求 DTO、校验逻辑、司南 DTO、序列化结果、单元测试、技术方案和落兵台接口 schema。`cost_detail` SQL 不受此变更影响。
