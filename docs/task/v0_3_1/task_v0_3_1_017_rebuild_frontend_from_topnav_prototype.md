# Task 017：基于顶部导航原型重建前端视觉层

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：017
- 状态：ready
- 关联 baseline：docs/baseline/v0_3_1_baseline.md
- 关联 feature：docs/feature/v0_3_1/feature_v0_3_1_001_naive_ui_design_system.md
- 关联 mapping：docs/mapping/v0_3_1_mapping.md
- 预期 status：docs/status/v0_3_1/status_task_v0_3_1_017_rebuild_frontend_from_topnav_prototype.md

## 2. 分支要求

- 执行分支：feature/v0.3.1_ui_prototype_topnav
- 不自动合并回 dev。
- 不删除任何分支。
- 当前工作区已有未提交前端改动，执行时应基于现状继续，不回退无关改动。

## 3. 任务目标

以 `docs/prototypes/docflow-ai-prototype-topnav-compactqa-naive.html` 为结构和视觉基准，使用 Vue 3、Vite、Naive UI 重建前端视觉层。保留 Vue Router、API client、上传、轮询、SSE、引用选择等业务逻辑。

## 4. 修改范围

允许修改：

- apps/web/src/components/layout/
- apps/web/src/components/providers/AppProvider.vue
- apps/web/src/components/common/
- apps/web/src/components/dashboard/
- apps/web/src/components/document/
- apps/web/src/components/publishing/
- apps/web/src/components/chat/
- apps/web/src/pages/
- apps/web/src/styles.css
- docs/mapping/v0_3_1_mapping.md
- docs/status/v0_3_1/

## 5. 不允许修改范围

- 不修改后端 API。
- 不修改 `apps/web/src/api/client.ts` 的公共函数签名。
- 不修改 `apps/web/src/api/types.ts` 的数据结构。
- 不改变四个路由路径和名称：`/`、`/documents`、`/publishing`、`/chat`。
- 不新增状态管理库。
- 不新增外部网络调用。
- 不在前端保存 RAGFlow、LLM、数据库或其他外部服务凭据。

## 6. 实施步骤

1. 更新 AppShell、TopBar、PageHeader 和全局 token，使顶部导航、页面宽度、背景、圆角、阴影与原型保持一致。
2. 同步 Naive UI theme overrides，使按钮、卡片、标签等组件贴合原型风格。
3. 重建工作台总览页的指标卡、流程卡、最近文档和待办引导布局。
4. 重建文档解析页为左侧文档列表、右侧文档详情与解析进度、Markdown 预览和状态说明布局。
5. 重建知识库发布页的指标区、可发布文档区、任务详情区和入库记录列表。
6. 重建知识库问答页为紧凑会话列表、消息流、输入区和引用证据布局。
7. 运行前端校验并生成 status 文档。

## 7. 验收标准

- 前端使用 Vue 3 + Vite + Naive UI 实现，不直接引入原型 HTML 的 CDN 或脚本。
- 顶部导航、四个页面的主体结构、CSS token、卡片、表格/列表和聊天区域与原型结构高保真。
- 上传、解析、发布、重试、同步、创建会话、发送问题、引用选择仍连接现有业务逻辑。
- 窄屏下导航和主内容能正常换行或降为单列，文本不溢出按钮和卡片。
- 文档驱动链路新增 Task 017 mapping 和 status。

## 8. 测试要求

必须运行：

- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

如果命令失败或无法执行，必须在 status 文档中记录真实原因。
