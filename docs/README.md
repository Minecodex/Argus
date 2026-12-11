# Argus 设计文档

Argus 是一个面向 AIOps 场景的多租户 SaaS 控制平面。产品以 Chatbox 作为主要入口，以管理后台作为确定性配置入口，以自有 Tool Gateway 和客户 Remote MCP 作为工具接入边界，并通过 Connector/Agent 连接主机、Kubernetes 集群及其他受管环境。

当前企业门户正式支持和验收范围为桌面 Web 端；移动端不属于本版本产品承诺或 E2E 门禁。

当前公开发行说明：[v0.0.2-beta](./releases/v0.0.2-beta.md)，包含发行组成、平台范围与验证边界。

本文档集记录当前产品讨论形成的基线设计。它不是最终接口定义；涉及协议字段的示例用于表达约束和职责，实施时应再固化为版本化 JSON Schema、OpenAPI 或 protobuf。

## 阅读顺序

1. [已决策事项与系统不变量](./00-decisions-and-invariants.md)
2. [产品定位与总体架构](./01-product-and-architecture.md)
3. [多租户、RBAC 与数据权限](./02-identity-authorization-and-data-permission.md)
4. [Connector、堡垒机、主机与 Kubernetes 资源管理](./03-connectors-and-resources.md)
5. [Agent、MCP 与两阶段操作](./04-agent-mcp-and-action-workflow.md)
6. [Tool 模板与宿主交互](./05-tool-templates-and-host-ui.md)
7. [安全基线与 MVP 路线](./06-security-and-mvp-roadmap.md)
8. [系统初始化与双层管理门户](./07-bootstrap-and-administration.md)
9. [模型与 OpenSandbox 管理](./08-model-and-sandbox-management.md)
10. [OpenTelemetry 接入与监控数据链路](./09-opentelemetry-observability.md)
11. [服务组件与 Kubernetes 一键部署](./10-service-components-and-kubernetes-deployment.md)
12. [运行时状态、Redis 与横向扩展](./11-runtime-state-and-horizontal-scaling.md)
13. [第一版技术栈与代码结构](./12-technology-stack-and-code-structure.md)
14. [当前实现盘点与 Kubernetes 落地路线](./13-current-implementation-and-kubernetes-rollout.md)
15. [PostgreSQL 部署决策](./14-postgresql-deployment-decision.md)
16. [端到端实现计划](./15-end-to-end-implementation-plan.md)
17. [Agent Harness 与上下文管理](./16-agent-harness-and-context-management.md)
18. [输入校验与安全错误契约](./17-validation-and-error-contract.md)
19. [全链路 PKI、TLS 与 Trust Bundle](./18-pki-and-tls.md)
20. [分阶段任务文件](./plans/README.md)
21. [M9 查询语言 ADR](./adr/telemetry-query-ir.md)
22. [显式资源数据授权 ADR](./adr/explicit-resource-data-authorization.md)
23. [M9 ClickHouse 语义子集 ADR](./adr/clickhouse-semantic-subset.md)
24. [M10 单进程 Telemetry Query Engine ADR](./adr/telemetry-query-engine.md)
25. [PlanV2 遥测仪表盘与 AI 分析](./planv2/README.md)
26. [PlanV3 企业级远程访问治理](./planv3/README.md)
27. [PlanV4 主机网络接入模式扩展](./planv4/README.md)
28. [PlanV5 小内核 Agent、自有 Tool Gateway、客户 MCP 与持久 Workspace](./planv5/README.md)
29. [跨平台主机接入、堡垒机中继与快速安装](./19-cross-platform-host-onboarding.md)
30. [Windows Server 主机接入实机验收](./20-windows-host-e2e.md)
31. [主机与堡垒机幂等卸载](./21-host-and-bastion-removal.md)
32. [Connector 跨集群接管](./22-cross-cluster-connector-takeover.md)
33. [全门户重设计与仪表盘编辑器重构](./plans/frontend-redesign/README.md)（[Kubernetes 资源工作台重构实现计划](./plans/frontend-redesign/kubernetes-resource-workbench-refactor-plan-20261112.md)）
    - [会话输入区菜单密度修复](./plans/frontend-redesign/chat-composer-menu-density-20261117.md)
    - [会话工具活动分组与统一展示](./plans/frontend-redesign/chat-tool-activity-groups-20261117.md)
    - [工具宽视图、摘要资源表格与输入区模型入口](./plans/frontend-redesign/chat-layout-polish-20261117.md)
34. [Plan6 告警中心](./plan6/README.md)
35. [资源列表与主机资产概览](./plans/frontend-redesign/resource-lists-and-host-inventory.md)
36. [自动仪表盘分析与查询参数展示](./planv2/automatic-analysis-20261013.md)
37. [主机与列表操作菜单验收](./plans/frontend-redesign/row-actions-20261013.md)
38. [全部工具模板 v2 实施与 Chatbox 验收](./planv5/template-v2-implementation.md)
39. [模型工具目录收敛与草稿替代能力](./planv5/tool-catalog-pruning-20261014.md)
40. [按分类完整列出工具与模型导航](./planv5/category-only-discovery-20261014.md)
41. [Plan7 Workspace 分析、ReAct 实施与持久化交互](./plan7/README.md)
42. [会话工具结果按需展开与业务视图方案](./plans/frontend-redesign/chat-tool-result-views-20261015.md)
43. [会话业务视图与管理门户统一](./plans/frontend-redesign/chat-business-views-20261015.md)
44. [会话置顶摘要与统一滚动](./plans/frontend-redesign/chat-summary-scroll-20261016.md)
45. [工具卡片视图、返回内容与查询参数切换](./plans/frontend-redesign/chat-result-tabs-20261016.md)
46. [会话文件目录树](./plans/frontend-redesign/chat-workspace-file-tree-20261018.md)
47. [Workspace 业务结果目录与元数据](./plan7/19-workspace-results-and-metadata.md)
48. [应用、监控与 Kubernetes 工作台交互提案（含 demo 与 Grafana 参考表）](./plans/monitoring-workspace/README.md)
49. [Plan8 应用、监控采集与 Kubernetes 工作台完整实施计划](./plan8/README.md)
50. [本机正式版与测试环境清理（2026-10-26）](./local-formal-deployment-20261026.md)
51. [Plan9 分批真实场景、监控与人工验收](./plan9/README.md)
    - [B12 通用上下文正式接入、真实压缩续读与保留限制](./plan9/32-b12-generic-context-runtime-20261116.md)
    - [B12 重新执行的工具成功率、Token计量与未通过项](./plan9/33-b12-session-rerun-metrics-20261116.md)
    - [B12 压缩恢复与整轮请求预算修复验证](./plan9/34-b12-compaction-recovery-fix-20261116.md)
52. [Plan10 观测查询统一临时工作台（实现、原型与验收）](./plan10/README.md)
53. [模型治理内置仪表盘（实现、隔离与真实验收）](./plans/frontend-redesign/model-governance-dashboard-20261028.md)
54. [模型治理本地构建与部署（2026-10-28）](./model-governance-local-deployment-20261028.md)
55. [Plan11 面向业务的工具发现与 Chatbox 完整闭环（设计与实施计划）](./plan11/README.md)
56. [Kubernetes 资源工作台布局与入口调整](./plans/frontend-redesign/kubernetes-resource-workspace-20261109.md)
57. [Kubernetes 采集配置简化与仪表盘恢复](./plans/frontend-redesign/kubernetes-collection-controls-20261109.md)
58. [Kubernetes 组件指标与直方图查询](./plan9/11-b09b-component-metrics.md)
59. [Kubernetes 一小时仪表盘预算与延迟口径修正](./plan9/12-kubernetes-hour-window-query-20261110.md)
60. [图表悬浮提示边界与序列名称](./plans/frontend-redesign/chart-tooltip-bounds-20261110.md)
61. [Kubernetes Collector 统一续期与长连接重建](./plan9/13-collector-identity-renewal-20261110.md)
62. [B10a 工作台与采集生命周期修复（2026-11-11）](./plan9/15-b10a-workbench-lifecycle-20261111.md)
63. [B10a Pod 日志自动输出与终端反馈（2026-11-11）](./plan9/16-b10a-pod-logs-and-terminal-20261111.md)
64. [B10a 安静容器日志与操作栏复查（2026-11-11）](./plan9/17-b10a-quiet-pod-logs-and-actions-20261111.md)
65. [B10a 终端可用名单与日志选项对齐（2026-11-11）](./plan9/18-b10a-terminal-matrix-and-log-options-20261111.md)
66. [B11b 终端录像播放器布局与主题修复（2026-11-14）](./plan9/26-terminal-recording-player-layout-20261114.md)
67. [仅保留账号的重部署与磁盘回收（2026-11-15）](./local-account-only-redeployment-20261115.md)
68. [B11c 隧道重连、凭据轮换与历史缺口（2026-11-15）](./plan9/27-b11c-tunnel-reconnect-20261115.md)
69. [B11c 正常卸载依赖投影修正（2026-11-16）](./plan9/28-b11c-retirement-dependencies-20261116.md)
70. [B12 真实模型、Workspace 与操作闭环查看路线](./plan9/batches/B12-review.md)
71. [B12 会话文件统一预览修正](./plan9/29-b12-file-previews-20261116.md)
72. [B12 会话工具失败根因核对](./plan9/30-b12-tool-failure-analysis-20261116.md)
73. [B12 压缩后继续执行的受控对照](./plan9/31-b12-compaction-controlled-comparison-20261116.md)

2026-10-18 [Markdown 计划、命令授权与普通会话执行](./plan7/18-markdown-plan-command-consent.md)完成并发布到本地 revision 40：计划文档一次批准，命令按普通会话工具执行；两种权限模式的修复和停止场景通过，最终 38 次模型调用用量完整。Go 2263、前端 1326、交互 E2E 12、真实历史页面 12 通过，健康 20/20。此前 [revision 36/37 交互与布局记录](./plan7/16-interaction-closure.md)和更早的固定计划矩阵保留各自适用范围。

PlanV5 已于 2026-09-13 同步 [已确认决策与待决问题](./planv5/02-confirmed-decisions-and-open-questions.md) Q1～Q16：自有 Registry 经三个元工具使用并保留 Preview/Commit 与模板，宿主统一确认；客户 MCP 首期仅 Remote Streamable HTTP，由企业管理员配置/授权、用户按会话选择；工具超容量运行前明确提示；离线镜像预装依赖，每会话持久目录支持业务文件上传和产物下载。首期产品边界已收敛，代码和设计正在按新基线切换；验收状态与未通过门禁统一记录在 [实施状态](./planv5/implementation-status.md)，未通过的任务不视为完成。

远程终端正式采用与页面内容切分视口的 Terminal Dock（非遮罩，类似浏览器 DevTools）：连接生命周期由 `TerminalSessionProvider` 与 Gateway 共同管理，支持底部/左侧/右侧三向停靠切换与 20%～80% 拖拽，位置与尺寸持久化在 `argus.terminalDock`；`server_ready` 语义与远端 shell 启动进度对齐（Connector 路径等待 `state: active`）。

## 关键术语

2026-10-27 [企业审计与操作进度收敛](./plans/frontend-redesign/audit-operation-consolidation-20261027.md)：取消独立任务记录入口，审计关联操作与实际执行结果，会话和资源详情承接进度与一次性命令领取。

| 术语                         | 含义                                                                                                                       |
| ---------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| Model Agent                  | 理解意图、规划任务并调用工具的 AI Agent                                                                                    |
| Agent Harness                | 运行 Provider-neutral Agent Loop、组装模型上下文、调度 Tool 并把事件持久化到 Run 的小型编排内核                            |
| Conversation Event           | 不可变、只追加的会话、模型、Tool 和执行事件；上下文压缩不得删除或覆盖                                                      |
| Run Checkpoint               | 从 Run/Step/Tool/Execution 事实生成的结构化当前状态，不依赖自然语言摘要维持                                                |
| Context Snapshot             | 对一段历史生成的派生压缩记录，包含来源范围、Typed Checkpoint、Narrative Summary 和 Token 统计                              |
| Tool Result Projection       | 从完整 Tool Result 生成的模型安全投影，保留摘要、资源引用和 `result_ref`，不复制完整大结果                                 |
| Connector                    | 安装在主机上的接入代理，主动连接 Argus；在堡垒机主机上承担内网资源代理、命令执行、Artifact Tunnel 和远程会话隧道           |
| Bastion Scope                | 由一个已注册 Connector 的堡垒机主机创建的稳定管辖范围，包含堡垒机、其 Connector 和经该堡垒机接入的内网主机                 |
| Direct Executor              | Argus 服务端中受控的 SSH 安装与固定隧道执行角色，连接其部署网络可达且经过校验的目标，不承载安装后的人工会话                 |
| Remote Access Session        | 用户经授权、可选 MFA/审批后创建的人工 SSH 等远程会话；具有短期票据、录像、审计和生命周期状态                               |
| Kubernetes Node Host Binding | Kubernetes Node 与 Argus Host 的可信物理身份绑定，用于识别同一机器上的多个 Collector                                       |
| Collection Claim             | 某个 Collector 对特定物理资源、信号和采集范围的责任声明；用于阻止 Host Collector 与 DaemonSet 长期重复采集                 |
| MCP Tool                     | 暴露业务查询或操作能力的工具，不负责决定界面表现                                                                           |
| Tool Result                  | 某一次 MCP Tool 调用的结构化结果，必须具有可追踪的调用标识                                                                 |
| Tool Presentation | 自有 Tool 的不可变模板和业务详情，按会话、ToolCall、内容 Hash 与当前授权读取 |
| Workspace | 每会话持久工作目录，独立硬额度 PVC；计算回收不删除文件 |
| AIModel                      | 企业内一步测试创建的 OpenAI Compatible 模型配置，也是调用、计价、额度和治理的唯一模型对象                                  |
| Department                   | 企业内成员的唯一组织归属；每个企业用户固定属于一个部门                                                                     |
| Pending Action               | 已预览、等待用户确认、可确认/取消/过期的一次服务端操作                                                                     |
| `argus__token`               | Preview Tool 返回给 Argus 服务端的私有一次性提交能力；模型、用户、浏览器和卡片均不可见                                     |
| Action Executor              | `argus-server` 内负责校验宿主确认、消费私有 Token 并直接调用 Commit Tool 的确定性模块                                  |
| Host Bridge                  | 沙箱模板与 Argus 宿主之间唯一的受控通信通道                                                                                |
| Platform Super Admin         | 首次初始化创建的平台超级管理员；M2 管理企业、企业管理员和平台审计，OpenSandbox 治理在 M4 接入                              |
| Enterprise Admin             | 企业管理员，管理本企业用户、模型、Agent、资源、权限和业务设置                                                              |
| Resource Label               | Host 和 KubernetesCluster 的用户自定义 `labels`，仅用于展示、搜索、普通筛选和保存视图；`argus.io/*` 为系统保留命名空间       |
| Data Authorization Grant     | 将 user、department、role 或 ServiceAccount 与明确 Host/KubernetesCluster ID 绑定的数据授权关系                          |
| Role Binding                 | 将企业用户、部门或 ServiceAccount 与角色绑定的功能权限关系，不携带显式资源授权                                              |
| Managed Account              | Host 上可由 Credential Broker 代用的目标账号；账号使用、Secret 查看和账号管理是不同权限                                    |
| Remote Access Grant          | 用户或部门对显式 Host、Managed Account、协议、动作和有效期的人工远程访问授权                                              |
| Authorization Version        | 用户、角色或授权变化时递增的版本，用于使票据、Pending Action、查询和缓存及时失效                                           |
| Sandbox Profile              | 超级管理员批准的语言、镜像、资源、网络和生命周期策略集合                                                                   |
| Leaf Collector               | 部署在受管机器上，采集本机数据并向 Direct/Edge Gateway 推送的轻量 Collector                                                |
| Edge Gateway Collector       | 部署在客户网络出口节点，接收内网 OTLP 并统一向 Argus 推送的 Collector                                                      |
| Argus Telemetry Ingest       | `argus-telemetry --mode=ingest` 运行角色，接收、认证、限流并将 OTLP 数据写入 Kafka                                         |
| Telemetry Group              | 描述不依赖 Bastion Scope 的独立 Collector Gateway 组网；堡垒机范围内的成员路由由 Bastion Scope 和 Telemetry Route 共同约束 |
| argus-server                 | Argus 控制面 API，承载身份、权限、资源、Tool、模板、Pending Action 和监控控制能力                                          |
| argus-worker                 | Argus 异步执行面，承载 Agent Harness、模型调用、Tool Run、安装任务和 OpenSandbox 调用                                      |
| argus-connector-gateway      | 承载 Connector 长连接、命令流、Artifact Tunnel 和经短期票据授权的人工远程会话流，不接收 OTLP 遥测                          |
| argus-telemetry              | 遥测服务程序，以 `ingest`、`writer` 或 `query` 模式分别承担摄入入口、可靠写入和查询入口                                    |

## 已确定的设计原则

- Chatbox 是交互和编排层，不承载新增主机、查询 Pod 等原生业务逻辑。
- 管理后台、Chatbox、OpenAPI 和后台执行任务复用同一套领域服务、权限检查和审计链路。
- 自有 Tool 产出业务数据，并由同包 Presentation Builder 绑定固定模板；外接 MCP 结果只作为文字或结构化数据。
- 业务详情保留 `tool_call_id`、结果引用及内容 Hash，模板源码和私有提交数据不进入模型。
- 用户通过宿主 PendingAction 确认一次，Action Executor 确定性提交；后续只读验证和总结可以使用模型。
- 自有变更 Tool 必须成对提供 `.preview` 和 `.commit`；Preview 的 `_meta.argus__token` 仅由服务端消费，Commit 不接受可变业务参数。
- 自有模板随代码发布，首期不提供企业模板编辑器、Slot Binding 或模板市场。
- 所有特权操作都必须经过服务端授权、Action Binding 和审计；静态代码扫描不是唯一安全边界。
- 涉及生产变更的能力必须以服务端状态机、幂等和短期一次性授权为基础，不能依赖一次模型上下文维持状态。
- 第一版 Agent Harness 使用单 Agent 小内核；完整 ConversationEvent 永久保留，模型上下文由 Typed Run Checkpoint、ContextSnapshot 和最近完整 Turn 组成。
- 大 Tool Result 先经过确定性安全投影；Compaction 按 Token 预算触发且不能拆开 ToolCall/ToolResult 或执行事件组，Provider 原生压缩不成为事实来源。
- 平台超级管理员与企业管理员使用不同管理域；超级管理员默认无权进入企业会话、模型凭证和受管资源。
- 平台身份与企业身份互斥；一个企业用户只能属于一个企业，第一版不提供多企业 Membership 或企业切换。
- `enterprise_id` 是第一版唯一租户和安全隔离边界；第一版不实现 Project。Host/Kubernetes 标签只用于归类和筛选，Bastion Scope 与 Telemetry Group 只描述网络或遥测拓扑。
- 企业管理员负责本企业 IAM，但管理权限不自动等于生产 Shell、目标账号、Secret 原值或 AI 生产执行权限。
- AI 只能选择超级管理员批准的 Sandbox Profile，不能自行指定任意镜像或扩大资源、网络权限。
- OpenTelemetry Collector 本身承担采集与 OTLP 推送；Argus 不额外开发一个重复的遥测 Pusher 进程。
- Connector 可以使所在主机成为堡垒机并承载远程访问隧道，但人工远程会话票据不得提供给 AI、Tool 模板 或 Sandbox。
- 人工远程访问必须同时授权目标 Host、Managed Account、协议、动作和有效期；文件传输、剪贴板、会话分享和端口转发不能由“允许连接”隐式获得。
- 所有受管 Host 统一提供命令行入口；人工会话与 Collector 安装/配置后台任务可以共享底层连接适配器，但使用独立票据、状态机、队列和审计。
- Linux/Windows 主机可以由受控 Direct Executor 通过 OpenSSH 安装；安装后命令和会话统一通过主机本机 Connector 的主动连接工作。
- 堡垒机主机可以同时安装 Edge Gateway Collector；遥测仍由 Collector 的 OTLP Pipeline 转发，不能复用 Connector 控制或远程会话通道。
- 互通网络中的 Collector 可以组成 Leaf → Edge Gateway 拓扑，仅 Edge Gateway 需要访问 Argus。
- Host Collector 与 Kubernetes DaemonSet Collector 可以共存，但同一物理资源上的同一 Collection Claim 默认只能有一个活动采集所有者。
- 第一版只维护 `argus-server`、`argus-worker`、`argus-connector-gateway` 和 `argus-telemetry` 四个自研服务端程序，内部领域模块不拆成微服务。
- PostgreSQL 保存唯一业务状态；Redis 只承担短期锁、租约、限流、Session Registry 加速和状态通知，清空 Redis 不得造成业务状态丢失。
- 服务端工作负载均按无本地唯一状态设计并支持横向扩展；普通 Worker 与 Direct Executor 使用同一程序、不同 Deployment/队列/网络策略，Migration、Bootstrap 和协调任务使用 Lease 保证单一所有者。
- 控制链路、遥测推送链路和遥测查询链路使用不同服务、端口、凭证与扩缩容策略。
- Kubernetes 一键部署必须包含 OpenSandbox、Kafka、ClickHouse 等依赖；ClickHouse 统一由 Altinity ClickHouse Operator 管理。
- 第一版所有中间件随 Argus 安装到同一 Kubernetes 集群的隔离命名空间中；外部托管中间件接入延后。
- 第一版主前端固定为 React + TypeScript + Vite，Tool 模板保持框架无关的 HTML/CSS/JavaScript 沙箱运行时。
- 第一版后端固定使用 Go；外部 API 使用 REST/OpenAPI，内部服务与 Connector 使用 gRPC/protobuf。
- ClickHouse 在 M10 按 Enterprise UUID 创建 Metrics、Logs、Traces 租户物理表；表名由 `TenantTableRouter` 生成，企业内部仍通过 `ResourceId` 和 explicit resource authorization 裁剪。
- Telemetry Query 在 `EnterpriseId` 之外还必须执行授权 Resource ID、用户筛选条件、Signal、字段脱敏、时间范围和预算约束；标签筛选不能扩大授权范围；用户、AI 和模板 复用同一裁剪结果。


## 提交与自动检查

主分支保护、功能分支、PR 和必需检查见 [PR 与 CI 合并规则](ci.md)。

56. [B10b 存储、任务、节点证书和操作结算实测](./plan9/19-b10b-storage-jobs-and-node-ca-20261112.md)

2026-11-13：Kubernetes 工作台主干已发布，完整计划重新打开；五组剩余缺口见 [第二次完成度复核](./plans/frontend-redesign/kubernetes-workbench-completion-review-20261113.md)。上轮发布及验收证据保留。

2026-11-13：Kubernetes 工作台二次复核剩余项已关闭，最终实现、真实验证、发布及清理见 [剩余项验收](./plans/frontend-redesign/kubernetes-workbench-closure-20261113.md)。
