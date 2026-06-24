# v0.3.1 Baseline：前端页面样式与体验优化（Naive UI）

## 1. 文档信息

- 版本：v0.3.1
- 状态：ready
- 创建时间：2026-06-24
- 最后更新：2026-06-24
- 关联 mapping：docs/mapping/v0_3_1_mapping.md
- 上一版本：baseline_v0.3
- 版本类型：小版本体验优化
- 技术方向：Vue 3 + Vite + TypeScript + Naive UI

## 2. 版本目标

本版本在 baseline_v0.3 已完成核心业务闭环的基础上，增加一个 v0.3.1 小版本，用于集中优化前端页面样式、交互体验和组件结构。

完成后系统应从“功能可用的工程页面”提升为“面向用户的文档知识库工作台”，让用户可以清晰完成以下流程：

- 上传 DOCX 文档；
- 查看文档解析状态；
- 预览 Markdown 解析产物；
- 提交 RAGFlow 知识库入库；
- 查看入库进度和异常；
- 进入知识库问答；
- 查看回答引用来源和证据片段。

本版本选用 Naive UI 作为前端 UI 组件库，目标是统一页面视觉、降低自维护样式成本，并为后续工作台、问答引用面板、批量任务、知识库管理等能力预留扩展空间。

## 3. 背景与问题

当前 v0.3 前端已经具备完整功能闭环，但页面整体仍偏简陋，主要问题包括：

1. 页面缺少统一 AppShell，导航、内容区、操作区之间的层级关系不够清晰；
2. 页面状态展示偏工程化，用户不容易理解“下一步该做什么”；
3. 解析、入库、问答等流程虽然可用，但缺少统一的卡片、步骤条、状态标签、空态和异常提示；
4. 引用来源展示不够突出，知识库问答的“可追溯性”没有被充分表达；
5. 现有页面和样式耦合度较高，后续继续叠加功能会增加维护成本；
6. 自定义 CSS 已能支撑基础页面，但长期维护设计变量、弹窗、消息、表格、上传、抽屉、骨架屏等通用交互成本较高。

因此，v0.3.1 需要在不破坏既有功能的前提下，引入 Naive UI，并围绕现有核心流程进行页面产品化改造。

## 4. 版本范围

本版本包含以下能力：

- 引入 Naive UI，并完成全局主题、中文语言包、消息反馈和基础样式配置；
- 建立 AppShell，包括左侧导航、顶部栏、主内容区、页面标题和全局状态提示；
- 新增或优化工作台总览页，用于展示文档、解析、入库、异常任务和快捷操作；
- 优化文档解析工作台，包括上传区、文档列表、解析状态、Markdown 预览和产物操作；
- 优化知识库发布中心，包括待入库文档、RAGFlow 入库状态、重试、同步和结果反馈；
- 优化知识库问答工作台，包括会话列表、消息流、输入区、流式回答状态和右侧引用证据面板；
- 拆分前端基础组件，降低 App.vue 复杂度；
- 保持现有接口调用、任务轮询、SSE 问答和引用数据结构的兼容性；
- 补充必要的前端构建、类型检查、lint 或既有 workflow 校验。

## 5. 非目标范围

本版本明确不处理以下内容：

- 不重写后端 API；
- 不调整 RAGFlow 入库协议和后端入库流程；
- 不修改 DOCX 解析算法和 Markdown 生成逻辑；
- 不新增权限、登录、租户、角色等系统能力；
- 不新增复杂状态管理框架，除非现有代码已经存在并需要少量适配；
- 不引入微前端、SSR、低代码页面搭建等大范围架构能力；
- 不改变现有业务数据结构和接口返回格式；
- 不在本版本做移动端专项适配，只保证桌面端和常见宽屏使用体验；
- 不做大规模后端联调改造，除非前端样式优化必须处理已有接口异常展示。

## 6. 设计原则

- 最小业务影响：优先重构页面展示层，避免改动后端接口和核心业务逻辑；
- 组件化优先：将布局、状态、空态、列表、预览、引用等可复用区域拆成组件；
- 状态可理解：将 parse job、indexing record、chat message 等技术状态转译为用户可理解的状态标签和下一步动作；
- 流程可引导：围绕“上传 → 解析 → 预览 → 入库 → 问答 → 引用追溯”组织页面；
- 引用可追溯：问答页面必须突出 citations，让用户能判断回答依据来自哪里；
- 样式可维护：颜色、圆角、间距、阴影、字号等通过主题或设计变量集中维护；
- 渐进迁移：允许保留部分原有 CSS，但新增页面和组件优先使用 Naive UI；
- 可测试可回退：每个 feature 独立验收，出现问题时可定位到单个页面或组件范围。

## 7. Feature 拆分

| Feature | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Feature 001 | docs/feature/v0_3_1/feature_v0_3_1_001_naive_ui_design_system.md | 引入 Naive UI，建立主题、基础布局和通用组件规范 | ready |
| Feature 002 | docs/feature/v0_3_1/feature_v0_3_1_002_app_shell_overview_dashboard.md | 建立 AppShell 与工作台总览页 | ready |
| Feature 003 | docs/feature/v0_3_1/feature_v0_3_1_003_document_parsing_workbench.md | 优化文档上传、解析、预览和产物操作体验 | ready |
| Feature 004 | docs/feature/v0_3_1/feature_v0_3_1_004_knowledge_publishing_center.md | 优化 RAGFlow 入库发布中心和任务状态展示 | ready |
| Feature 005 | docs/feature/v0_3_1/feature_v0_3_1_005_chat_citation_workspace.md | 优化知识库问答页面与引用证据面板 | ready |

## 8. 关键设计

### 8.1 页面信息架构

v0.3.1 建议形成以下页面结构：

1. 工作台总览
   - 系统状态概览；
   - 最近文档；
   - 待处理任务；
   - 异常任务；
   - 快捷入口。

2. 文档解析工作台
   - 上传入口；
   - 文档列表；
   - 解析任务状态；
   - Markdown 预览；
   - 下载和重新解析操作。

3. 知识库发布中心
   - 已解析可入库文档；
   - 入库配置摘要；
   - RAGFlow 入库进度；
   - 同步、重试、查看结果。

4. 知识库问答工作台
   - 会话列表；
   - 消息流；
   - 输入框；
   - 流式回答状态；
   - 右侧引用证据面板。

### 8.2 前端组件边界

建议按以下层次拆分组件：

- layout：AppShell、SideNav、TopBar、PageHeader；
- common：StatusBadge、EmptyState、LoadingBlock、ErrorNotice、ConfirmAction；
- document：UploadPanel、DocumentList、DocumentDetail、ParseJobTimeline、MarkdownPreview；
- publishing：PublishQueue、IndexingStatusCard、RagflowSyncPanel；
- chat：ConversationList、ChatThread、ChatMessageItem、ChatComposer、CitationPanel。

### 8.3 Naive UI 使用原则

- `n-config-provider`：统一主题、locale 和 date locale；
- `n-message-provider` / `n-dialog-provider` / `n-notification-provider`：统一反馈；
- `n-layout` / `n-layout-sider` / `n-layout-header`：构建 AppShell；
- `n-card` / `n-grid` / `n-space`：统一页面布局；
- `n-tag` / `n-progress` / `n-steps`：表达任务状态和流程；
- `n-upload`：承载 DOCX 上传体验；
- `n-data-table` 或轻量列表：承载文档与入库任务列表；
- `n-drawer` / `n-scrollbar`：承载引用证据面板和长内容区域；
- `n-empty` / `n-skeleton` / `n-alert`：完善空态、加载态和错误态。

### 8.4 状态展示设计

建议将后端状态统一映射为前端展示状态：

| 业务状态 | 典型来源 | 推荐展示 |
| --- | --- | --- |
| 待解析 | 文档已上传但未开始解析 | 灰色标签 + 主按钮“开始解析” |
| 解析中 | parse job running | 进度条 / 步骤条 + 禁用重复提交 |
| 解析完成 | artifact ready | 成功标签 + “预览 Markdown / 提交入库” |
| 解析失败 | parse job failed | 错误提示 + “重试解析” |
| 待入库 | Markdown 已生成但未发布 | 蓝色标签 + “提交入库” |
| 入库中 | indexing running | 进度条 + 轮询状态 |
| 入库完成 | external status done | 成功标签 + “进入问答” |
| 入库失败 | indexing failed | 错误卡片 + “重试入库 / 同步状态” |
| 回答中 | SSE streaming | 输入区 loading + 消息流占位 |
| 已回答 | message done | 显示回答 + 引用面板 |

## 9. 验收标准

### 9.1 功能验收

- 原有 DOCX 上传、解析、Markdown 预览、下载、RAGFlow 入库、入库轮询、会话创建、SSE 问答、引用展示流程均保持可用；
- 引入 Naive UI 后项目可以正常安装依赖、启动开发环境、构建生产包；
- 关键操作具备成功、失败、加载、空态反馈；
- 问答页面能够展示引用证据面板，且不丢失原有 citations 信息；
- 用户可以从工作台总览进入文档解析、发布中心和问答工作台。

### 9.2 视觉验收

- 页面整体风格统一，不再像临时调试页面；
- 左侧导航、顶部标题、内容卡片、状态标签、按钮、表单控件风格一致；
- 文档处理流程的当前状态和下一步动作清晰可见；
- 长文本、Markdown、引用片段具备合适的阅读宽度和滚动区域；
- 常见空态和错误态有明确提示文案。

### 9.3 结构验收

- `src/App.vue` 不再承载全部页面结构；
- 至少拆分出 AppShell、StatusBadge、EmptyState、DocumentList、MarkdownPreview、PublishingStatus、ChatThread、CitationPanel 等组件；
- API client、类型定义与 UI 组件保持分离；
- 样式变量或主题配置集中维护；
- 不出现与本版本无关的大范围后端变更。

### 9.4 测试验收

- 运行项目已有前端 workflow 校验；
- 运行 TypeScript 类型检查；
- 运行前端构建命令；
- 如项目已有 lint 或单元测试，应同步运行；
- 如果某项测试无法运行，必须在对应 status 文档中说明原因。

## 10. 风险与限制

- 引入 Naive UI 会增加前端依赖，可能影响构建体积；
- 如果一次性替换全部 UI，容易引入回归问题，建议按 feature 渐进迁移；
- App.vue 拆分过程中可能误改业务状态流转，需要通过现有 workflow 和手工流程验证兜底；
- Markdown 预览仍需避免不安全的 `v-html` 直接渲染策略；
- SSE 流式问答区域需要避免组件重渲染导致流式体验中断；
- 引用面板需要兼容 citations 为空、字段缺失、文档已删除等边界情况。

## 11. 后续建议

v0.3.1 完成后，可在后续版本继续考虑：

- 文档批量上传与批量入库；
- 多知识库、多数据集切换；
- 解析产物版本对比；
- Chunk 召回测试与引用命中评估；
- 用户反馈与回答质量标注；
- 问答历史导出；
- 管理后台权限与审计日志；
- 更完整的 E2E 测试和视觉回归测试。
