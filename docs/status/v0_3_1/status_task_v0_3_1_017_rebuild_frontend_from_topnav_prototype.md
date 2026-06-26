# Status：Task 017 rebuild_frontend_from_topnav_prototype

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：017
- 状态：done
- 关联 baseline：docs/baseline/v0_3_1_baseline.md
- 关联 feature：docs/feature/v0_3_1/feature_v0_3_1_001_naive_ui_design_system.md
- 关联 task：docs/task/v0_3_1/task_v0_3_1_017_rebuild_frontend_from_topnav_prototype.md
- 执行分支：feature/v0.3.1_ui_prototype_topnav
- 生成时间：2026-06-25

## 2. 执行摘要

基于 `docs/prototypes/docflow-ai-prototype-topnav-compactqa-naive.html` 重建了前端视觉层。实现保留 Vue Router、API client、上传、解析轮询、发布轮询、SSE 问答和引用选择逻辑，主要调整 AppShell、全局 token、四个页面布局和展示组件样式。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | docs/task/v0_3_1/task_v0_3_1_017_rebuild_frontend_from_topnav_prototype.md | 新增 Task 017 文档 |
| 修改 | docs/mapping/v0_3_1_mapping.md | 增加 Task 017 映射并标记完成 |
| 修改 | apps/web/src/styles.css | 重建原型风格 token、卡片、表格、聊天、响应式布局基础样式 |
| 修改 | apps/web/src/components/layout/TopBar.vue | 改为原型 sticky 顶部导航、居中导航项和右侧知识库/上传操作 |
| 修改 | apps/web/src/components/providers/AppProvider.vue | 同步 Naive UI 主题覆盖到原型色系与圆角 |
| 修改 | apps/web/src/pages/OverviewDashboard.vue | 重建指标卡、深色流程卡、最近文档和待办区结构 |
| 修改 | apps/web/src/pages/DocumentWorkbench.vue | 重排为左侧上传/文档列表、右侧详情、下方产物预览 |
| 修改 | apps/web/src/pages/PublishingCenter.vue | 重排指标、可发布文档、任务详情、入库记录布局 |
| 修改 | apps/web/src/pages/ChatWorkspace.vue | 改为原型两列紧凑会话列表与问答区域布局 |
| 修改 | apps/web/src/components/dashboard、document、publishing、chat | 调整展示组件以匹配原型卡片、表格、状态标签和聊天密度 |
| 修改 | apps/web/src/pages/ChatWorkspace.vue、apps/web/src/components/chat/ConversationList.vue、apps/web/src/components/chat/ChatMessageItem.vue | 按原型进一步收敛问答页为两列布局，移除右侧独立引用面板，将 citations 改为消息内联证据卡 |
| 修改 | apps/web/src/pages/ChatWorkspace.vue、apps/web/src/components/chat/ConversationList.vue、apps/web/src/components/chat/ChatMessageItem.vue | 会话列表隐藏 `ragflow_dataset_id`；引用默认只显示标题，点击后通过 Naive UI 弹窗展示引用详情 |
| 修改 | apps/web/src/components/publishing/PublishableDocumentList.vue | 将“可发布文档”从纵向 action row 调整为原型表格结构：文档、解析产物、状态、操作 |
| 修改 | apps/web/src/styles.css | 将“可发布文档”表格关键样式提升到全局，避免 Vite dev server scoped style 缓存不一致导致运行页样式丢失 |
| 修改 | apps/web/src/pages/DocumentWorkbench.vue | 修复已解析/已入库文档仍可点击“开始解析”的状态判断 |
| 修改 | apps/web/scripts/verify-workspace.mjs | 将问答页校验从旧三栏 CitationPanel 更新为原型两列紧凑 QA 结构 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `npm --prefix apps/web test` | 通过 | `Verified 71 web workspace workflow checks.` |
| `npm --prefix apps/web run build` | 先失败后通过 | 沙箱内首次失败于 Vite/esbuild `spawn EPERM`；提升权限后 `vue-tsc -b && vite build` 成功，2884 modules transformed |
| 浏览器检查 `http://127.0.0.1:4173/` | 通过 | 桌面检查 `/`、`/documents`、`/publishing`、`/chat` 均有 4 个导航项、对应页面标题、无横向溢出 |
| 浏览器移动视口 390x844 | 通过 | 四个路由在移动视口均无横向溢出，scrollWidth 等于 clientWidth |
| 浏览器检查 `/chat` | 通过 | grid 为 `260px + 主问答区`，`.citation-panel` 不存在，`.conversation-list` 和 `.chat-panel` 存在，无横向溢出 |
| 浏览器检查 `/chat` 会话列表 | 通过 | 左侧会话列表不再显示 `ragflow` 文本；当前预览无真实 citation 数据，未触发引用详情弹窗点击链路 |
| 浏览器检查 `/publishing` 可发布文档 | 通过 | 当前 `localhost:3000/publishing` 存在 `.publishable-table`，表头为“文档 / 解析产物 / 状态 / 操作”，旧 `.publishing-row` 不存在，无横向溢出 |
| 浏览器 computed style 检查 `/publishing` | 通过 | `.publishable-card` 有边框和 16px 圆角，`.publishable-table` 有边框，`.publishable-row` 为 grid，表头背景为 `#fafbfc` |
| 浏览器检查 `/documents` 已解析文档 | 通过 | 选中“解析完成”文档时，“开始解析”按钮 `disabled=true` |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 使用 Vue 3 + Vite + Naive UI 实现，不直接引入原型 CDN 或脚本 | 是 | 未引入外部 CDN，仍使用项目内 Vue/Naive UI 组件 |
| 顶部导航和四个页面结构与原型结构高保真 | 是 | 已重建顶部导航、总览、解析、发布、问答布局；问答页已收敛为原型两列结构 |
| 上传、解析、发布、重试、同步、创建会话、发送问题、引用选择仍连接现有逻辑 | 是 | 未修改 API client 和路由名称，保留 page 层状态流 |
| 窄屏下页面无横向溢出 | 是 | 浏览器 390x844 检查四个路由无横向溢出 |
| 新增 Task 017 mapping 和 status | 是 | 已新增 task/status 并更新 mapping |

## 6. 遗留问题

- 当前检查未连接真实 API/Worker/RAGFlow，只验证前端构建和页面静态渲染结构；真实数据流仍需在联调环境手工走完整链路。
- 工作区中存在本任务开始前已有的未提交前端改动与原型文件，本次没有回退或拆分这些历史改动。
- 本次发现 `localhost:3000` 的 Vite style 模块曾返回旧 scoped CSS，导致 DOM 已更新但运行页样式未生效；已将该区域关键样式提升到全局 CSS 兜底。

## 7. 风险与影响

- 本次 CSS 变更覆盖范围较广，可能影响后续新增组件的默认视觉，需要继续沿用新的 token。
- 构建产物大小保持在 Vite 输出范围内，未新增依赖。
- API 契约和后端流程未变更。

## 8. 后续建议

- 在 API、Worker、Redis 可用时手工验证上传 DOCX、解析、发布、问答和引用追溯完整链路。
- 如后续需要更严格视觉验收，可增加 Playwright 截图基线。

## 9. 分支状态

- 当前分支：feature/v0.3.1_ui_prototype_topnav
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
