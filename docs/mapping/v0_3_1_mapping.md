# v0.3.1 Mapping

## 1. 文档信息

- 版本：v0.3.1
- 关联 baseline：docs/baseline/v0_3_1_baseline.md
- 状态：ready
- 创建时间：2026-06-24
- 最后更新：2026-06-24

## 2. Baseline 信息

| 类型 | 路径 | 状态 |
| --- | --- | --- |
| baseline | docs/baseline/v0_3_1_baseline.md | ready |

## 3. Feature / Task / Status 映射

| Feature | Feature 文档 | Task | Task 文档 | Status 文档 | 状态 |
| --- | --- | --- | --- | --- | --- |
| Feature 001 | docs/feature/v0_3_1/feature_v0_3_1_001_naive_ui_design_system.md | Task 001 | docs/task/v0_3_1/task_v0_3_1_001_install_naive_ui_provider.md | docs/status/v0_3_1/status_task_v0_3_1_001_install_naive_ui_provider.md | ready |
| Feature 001 | docs/feature/v0_3_1/feature_v0_3_1_001_naive_ui_design_system.md | Task 002 | docs/task/v0_3_1/task_v0_3_1_002_add_common_ui_components.md | docs/status/v0_3_1/status_task_v0_3_1_002_add_common_ui_components.md | ready |
| Feature 001 | docs/feature/v0_3_1/feature_v0_3_1_001_naive_ui_design_system.md | Task 003 | docs/task/v0_3_1/task_v0_3_1_003_define_theme_tokens.md | docs/status/v0_3_1/status_task_v0_3_1_003_define_theme_tokens.md | ready |
| Feature 002 | docs/feature/v0_3_1/feature_v0_3_1_002_app_shell_overview_dashboard.md | Task 004 | docs/task/v0_3_1/task_v0_3_1_004_add_app_shell_navigation.md | docs/status/v0_3_1/status_task_v0_3_1_004_add_app_shell_navigation.md | ready |
| Feature 002 | docs/feature/v0_3_1/feature_v0_3_1_002_app_shell_overview_dashboard.md | Task 005 | docs/task/v0_3_1/task_v0_3_1_005_add_overview_dashboard.md | docs/status/v0_3_1/status_task_v0_3_1_005_add_overview_dashboard.md | ready |
| Feature 002 | docs/feature/v0_3_1/feature_v0_3_1_002_app_shell_overview_dashboard.md | Task 006 | docs/task/v0_3_1/task_v0_3_1_006_add_dashboard_todo_panel.md | docs/status/v0_3_1/status_task_v0_3_1_006_add_dashboard_todo_panel.md | ready |
| Feature 003 | docs/feature/v0_3_1/feature_v0_3_1_003_document_parsing_workbench.md | Task 007 | docs/task/v0_3_1/task_v0_3_1_007_refactor_document_upload_list.md | docs/status/v0_3_1/status_task_v0_3_1_007_refactor_document_upload_list.md | ready |
| Feature 003 | docs/feature/v0_3_1/feature_v0_3_1_003_document_parsing_workbench.md | Task 008 | docs/task/v0_3_1/task_v0_3_1_008_add_document_detail_parse_timeline.md | docs/status/v0_3_1/status_task_v0_3_1_008_add_document_detail_parse_timeline.md | ready |
| Feature 003 | docs/feature/v0_3_1/feature_v0_3_1_003_document_parsing_workbench.md | Task 009 | docs/task/v0_3_1/task_v0_3_1_009_optimize_markdown_preview.md | docs/status/v0_3_1/status_task_v0_3_1_009_optimize_markdown_preview.md | ready |
| Feature 004 | docs/feature/v0_3_1/feature_v0_3_1_004_knowledge_publishing_center.md | Task 010 | docs/task/v0_3_1/task_v0_3_1_010_add_publishing_center_layout.md | docs/status/v0_3_1/status_task_v0_3_1_010_add_publishing_center_layout.md | ready |
| Feature 004 | docs/feature/v0_3_1/feature_v0_3_1_004_knowledge_publishing_center.md | Task 011 | docs/task/v0_3_1/task_v0_3_1_011_optimize_indexing_record_list.md | docs/status/v0_3_1/status_task_v0_3_1_011_optimize_indexing_record_list.md | ready |
| Feature 004 | docs/feature/v0_3_1/feature_v0_3_1_004_knowledge_publishing_center.md | Task 012 | docs/task/v0_3_1/task_v0_3_1_012_add_indexing_detail_drawer.md | docs/status/v0_3_1/status_task_v0_3_1_012_add_indexing_detail_drawer.md | ready |
| Feature 005 | docs/feature/v0_3_1/feature_v0_3_1_005_chat_citation_workspace.md | Task 013 | docs/task/v0_3_1/task_v0_3_1_013_refactor_chat_layout.md | docs/status/v0_3_1/status_task_v0_3_1_013_refactor_chat_layout.md | ready |
| Feature 005 | docs/feature/v0_3_1/feature_v0_3_1_005_chat_citation_workspace.md | Task 014 | docs/task/v0_3_1/task_v0_3_1_014_optimize_chat_thread_composer.md | docs/status/v0_3_1/status_task_v0_3_1_014_optimize_chat_thread_composer.md | ready |
| Feature 005 | docs/feature/v0_3_1/feature_v0_3_1_005_chat_citation_workspace.md | Task 015 | docs/task/v0_3_1/task_v0_3_1_015_add_citation_evidence_panel.md | docs/status/v0_3_1/status_task_v0_3_1_015_add_citation_evidence_panel.md | ready |

## 4. 推荐执行顺序

1. Task 001：安装 Naive UI 并接入全局 Provider。
2. Task 002：沉淀通用状态、空态、错误和加载组件。
3. Task 003：定义主题 token 和基础视觉规范。
4. Task 004：建立 AppShell、导航和页面头部。
5. Task 005：新增工作台总览页和核心统计卡片。
6. Task 006：补充最近文档、待办和异常任务面板。
7. Task 007：优化上传区与文档列表。
8. Task 008：新增文档详情面板和解析流程展示。
9. Task 009：优化 Markdown 预览与产物操作。
10. Task 010：新增发布中心页面与状态概览。
11. Task 011：优化入库记录列表、同步和重试操作。
12. Task 012：新增入库详情抽屉与错误展示。
13. Task 013：重构问答页三栏布局与会话列表。
14. Task 014：优化消息流、输入区与 SSE 状态。
15. Task 015：新增引用证据面板与高亮交互。

## 5. 当前完成情况

| 类型 | 总数 | 已完成 | 未完成 | 阻塞 |
| --- | --- | --- | --- | --- |
| Feature | 5 | 0 | 5 | 0 |
| Task | 15 | 0 | 15 | 0 |

## 6. 备注

- 本版本 task 已按 `docs/task/v0_3_1/task_v0_3_1_$no_$desc.md` 规则拆分，版本内从 `001` 重新计数。
- 每个 task 默认状态为 `ready`，执行后需生成对应 `docs/status/v0_3_1/` 文档。
- 推荐先完成 Feature 001 的设计系统基座，再推进 AppShell、解析工作台、发布中心和问答工作台。
- 本版本不应改动后端业务闭环、RAGFlow 协议、DOCX 解析算法和 SSE 协议。
