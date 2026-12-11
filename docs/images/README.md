# README 界面截图

2026-12-11 更新，随 `v0.0.2-beta` 发布。截图来自仓库当前 React 桌面门户，界面源码基线为 `97890119dac5dc2afd80dc257b2c73a4627856dc`；本次版本未修改界面组件。Enterprise、Platform 与 Template Runtime 均在本地启动；业务门户显式使用 `VITE_API_MODE=mock`。

截图使用内置演示账号与模拟数据，展示实际页面组件，不作为真实模型响应、遥测查询正确性或集群部署验收的证据。主机列表仅在截图用的本地 mock 数据库中移除了待接入堡垒机样例，使已接入主机与趋势处于首屏；其余场景沿用内置种子和正常页面操作。本机已停止的 Kubernetes 工作负载及其数据未作调整。

统一使用 Chromium、1600 × 1000 桌面视口、1 倍像素密度、`zh-CN`、浅色主题及 `Asia/Shanghai` 时区；等待页面、字体和异步查询完成后截取。

| 文件 | 场景与来源 |
| --- | --- |
| [智能对话.png](智能对话.png) | Enterprise `/?c=conv-2`，内置“分析支付服务 P99 抖动”会话、工具活动与输入区模型入口 |
| [企业界面.png](企业界面.png) | Enterprise `/hosts`，堡垒机分组、主机状态、采集状态和迷你趋势图 |
| [Kubernetes工作台.png](Kubernetes工作台.png) | Enterprise `/kubernetes/k8s-prod-east?tab=resources`，资源分类、命名空间与状态筛选、操作入口 |
| [观测查询.png](观测查询.png) | Enterprise `/observe`，选择一个演示资源与 `system_cpu_utilization` 指标后执行 mock 查询 |
| [超级管理员界面.png](超级管理员界面.png) | Platform `/`，企业与 Sandbox 概览、月度用量及平台审计 |

本轮截图脚本和浏览器检查记录保存在忽略目录 `artifacts/readme-refresh-20261211/`。更新截图时，应重新运行当前门户，保持演示数据来源明确，检查加载状态、图表渲染和页面溢出，再同步本表、图片与根 README 的描述。
