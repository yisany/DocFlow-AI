# Feature 001：Naive UI 接入与设计系统基础

## 1. 文档信息

- 版本：v0.3.1
- Feature 编号：001
- 状态：ready
- 关联 baseline：docs/baseline/v0_3_1_baseline.md
- 关联 mapping：docs/mapping/v0_3_1_mapping.md
- 推荐分支：feature/v0.3.1_naive_ui_design_system

## 2. 功能目标

引入 Naive UI，并建立 v0.3.1 前端样式优化的基础设计系统，包括全局主题、布局基础、状态展示、空态、反馈组件和通用样式约定。

该 feature 完成后，后续页面可以基于统一的 UI 组件和样式规范继续改造，避免每个页面各自维护不同风格的按钮、卡片、标签、弹窗和提示。

## 3. 背景与问题

当前前端页面已具备完整业务功能，但视觉和交互主要依赖自定义 CSS。随着文档解析、RAGFlow 入库、问答引用等功能增多，继续完全手写 UI 组件会带来以下问题：

- 卡片、按钮、标签、进度条、弹窗、空态等样式难以保持一致；
- 错误反馈、确认弹窗、通知提示容易重复实现；
- 后续页面扩展时，布局和交互规范容易分散；
- 页面看起来更像工程调试页，而不是正式工作台。

因此，本 feature 先解决 UI 基座问题，为其他 feature 提供统一基础。

## 4. 功能范围

- 安装并接入 Naive UI；
- 配置 `n-config-provider`、中文语言包、主题配置；
- 配置全局 message、dialog、notification provider；
- 建立基础设计变量或主题 tokens；
- 提供通用状态标签组件；
- 提供通用空态组件；
- 提供通用错误提示组件；
- 规范按钮、卡片、表单、标签、进度展示的使用方式；
- 确保原有页面在引入 Naive UI 后仍可运行。

## 5. 非目标范围

- 不在本 feature 内完成所有页面重构；
- 不新增业务接口；
- 不重构文档解析、入库和问答业务逻辑；
- 不引入额外大型 UI 框架；
- 不引入复杂状态管理库；
- 不处理移动端专项适配。

## 6. 设计方案

### 6.1 全局 Provider

在应用入口或顶层组件中包裹 Naive UI Provider：

- `NConfigProvider`：主题、locale、dateLocale；
- `NMessageProvider`：操作成功、失败、提示；
- `NDialogProvider`：删除、重试、覆盖等确认动作；
- `NNotificationProvider`：异步任务完成或失败提示。

### 6.2 主题策略

建议先采用轻量主题定制：

- 主色：用于主按钮、导航激活态、关键流程强调；
- 成功色：解析完成、入库完成；
- 警告色：等待、部分完成、需同步；
- 错误色：解析失败、入库失败、问答失败；
- 背景色：页面背景、卡片背景、右侧面板背景；
- 圆角与阴影：统一卡片和弹窗视觉。

### 6.3 通用组件

建议新增以下基础组件：

- `AppProvider.vue`：统一封装 Naive UI Provider；
- `StatusBadge.vue`：统一处理文档、解析、入库、消息状态；
- `EmptyState.vue`：统一空列表、无文档、无会话、无引用状态；
- `ErrorNotice.vue`：统一错误展示和重试入口；
- `LoadingBlock.vue`：统一加载和骨架屏；
- `ConfirmAction.vue`：统一危险或重复操作确认。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| package.json | 修改 | 新增 Naive UI 依赖 |
| src/main.ts | 修改 | 接入全局 provider 或挂载根组件 |
| src/App.vue | 修改 | 接入 AppProvider 或初步替换基础 UI |
| src/components/common/StatusBadge.vue | 新增 | 统一状态标签 |
| src/components/common/EmptyState.vue | 新增 | 统一空态展示 |
| src/components/common/ErrorNotice.vue | 新增 | 统一错误提示 |
| src/components/common/LoadingBlock.vue | 新增 | 统一加载展示 |
| src/styles.css 或 src/styles/tokens.css | 修改 / 新增 | 保留必要全局样式与设计变量 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 001 | docs/task/v0_3_1/task_v0_3_1_001_install_naive_ui_provider.md | 安装 Naive UI 并接入全局 Provider | ready |
| Task 002 | docs/task/v0_3_1/task_v0_3_1_002_add_common_ui_components.md | 新增 StatusBadge、EmptyState、ErrorNotice、LoadingBlock 等通用组件 | ready |
| Task 003 | docs/task/v0_3_1/task_v0_3_1_003_define_theme_tokens.md | 定义主题变量和基础视觉规范 | ready |

## 9. 验收标准

- 项目依赖安装成功；
- 开发环境可以正常启动；
- 生产构建可以通过；
- Naive UI Provider 正常生效；
- 页面可以正常显示 Naive UI 组件；
- 通用状态、空态、错误和加载组件可被其他页面复用；
- 原有核心功能不因 UI 组件库接入而中断。

## 10. 风险与限制

- Naive UI 依赖可能影响构建体积；
- 主题覆盖过深会增加维护成本，第一阶段应保持轻量定制；
- 若一次性替换全部页面，容易导致回归，建议先完成基础接入再逐页改造。

## 11. 后续建议

完成本 feature 后，优先进入 AppShell 和工作台总览页改造，确保页面整体框架先稳定下来。
