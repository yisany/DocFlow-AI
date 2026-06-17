# v0.1 Mapping

## 1. 文档信息

- 版本：v0.1
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 状态：done
- 创建时间：2026-06-15
- 最后更新：2026-06-17

## 2. Baseline 信息

| 类型 | 路径 | 状态 |
| --- | --- | --- |
| baseline | `docs/baseline/v0_1_baseline.md` | done |

## 3. Feature 信息

| Feature | Feature 文档 | 目标 | 状态 |
| --- | --- | --- | --- |
| Feature 001 | `docs/feature/v0_1/feature_v0_1_001_document_persistence.md` | 建立数据模型、迁移和本地存储 | done |
| Feature 002 | `docs/feature/v0_1/feature_v0_1_002_async_parse_jobs.md` | 实现异步解析、状态流转、幂等和重试 | done |
| Feature 003 | `docs/feature/v0_1/feature_v0_1_003_document_management_api.md` | 提供文档、任务和产物 HTTP 契约 | done |
| Feature 004 | `docs/feature/v0_1/feature_v0_1_004_web_document_workspace.md` | 接入上传、列表、预览、下载和重试界面 | done |
| Feature 005 | `docs/feature/v0_1/feature_v0_1_005_parse_workflow_acceptance.md` | 完成前后端闭环测试和版本验收 | done |
| Feature 006 | `docs/feature/v0_1/feature_v0_1_006_llm_parse_config.md` | 通过环境变量控制 LLM 解析和 deepseek 配置校验 | done |

## 4. Feature / Task / Status 映射

下列 Task 和 Status 路径用于跟踪 v0.1 执行状态，Feature 001、Feature 002、Feature 003、Feature 004、Feature 005 和 Feature 006 的 Task 与 Status 已生成。

| Feature | Task | Task 文档 | Status 文档 | 状态 |
| --- | --- | --- | --- | --- |
| Feature 001 | Task 001 | `docs/task/v0_1/task_001_database_session_and_models.md` | `docs/status/v0_1/status_task_001_database_session_and_models.md` | done |
| Feature 001 | Task 002 | `docs/task/v0_1/task_002_initial_alembic_migration.md` | `docs/status/v0_1/status_task_002_initial_alembic_migration.md` | done |
| Feature 001 | Task 003 | `docs/task/v0_1/task_003_local_file_storage.md` | `docs/status/v0_1/status_task_003_local_file_storage.md` | done |
| Feature 001 | Task 004 | `docs/task/v0_1/task_004_upload_file_validation.md` | `docs/status/v0_1/status_task_004_upload_file_validation.md` | done |
| Feature 002 | Task 005 | `docs/task/v0_1/task_005_parser_registry.md` | `docs/status/v0_1/status_task_005_parser_registry.md` | done |
| Feature 002 | Task 006 | `docs/task/v0_1/task_006_parse_job_worker.md` | `docs/status/v0_1/status_task_006_parse_job_worker.md` | done |
| Feature 002 | Task 007 | `docs/task/v0_1/task_007_parse_job_dispatch.md` | `docs/status/v0_1/status_task_007_parse_job_dispatch.md` | done |
| Feature 002 | Task 008 | `docs/task/v0_1/task_008_parse_job_retry_idempotency.md` | `docs/status/v0_1/status_task_008_parse_job_retry_idempotency.md` | done |
| Feature 003 | Task 009 | `docs/task/v0_1/task_009_document_upload_api.md` | `docs/status/v0_1/status_task_009_document_upload_api.md` | done |
| Feature 003 | Task 010 | `docs/task/v0_1/task_010_document_query_api.md` | `docs/status/v0_1/status_task_010_document_query_api.md` | done |
| Feature 003 | Task 011 | `docs/task/v0_1/task_011_parse_job_api.md` | `docs/status/v0_1/status_task_011_parse_job_api.md` | done |
| Feature 003 | Task 012 | `docs/task/v0_1/task_012_artifact_api.md` | `docs/status/v0_1/status_task_012_artifact_api.md` | done |
| Feature 003 | Task 013 | `docs/task/v0_1/task_013_api_errors_and_openapi.md` | `docs/status/v0_1/status_task_013_api_errors_and_openapi.md` | done |
| Feature 004 | Task 014 | `docs/task/v0_1/task_014_web_api_client.md` | `docs/status/v0_1/status_task_014_web_api_client.md` | done |
| Feature 004 | Task 015 | `docs/task/v0_1/task_015_web_upload_and_documents.md` | `docs/status/v0_1/status_task_015_web_upload_and_documents.md` | done |
| Feature 004 | Task 016 | `docs/task/v0_1/task_016_web_parse_job_polling.md` | `docs/status/v0_1/status_task_016_web_parse_job_polling.md` | done |
| Feature 004 | Task 017 | `docs/task/v0_1/task_017_web_artifact_preview.md` | `docs/status/v0_1/status_task_017_web_artifact_preview.md` | done |
| Feature 004 | Task 018 | `docs/task/v0_1/task_018_web_state_and_accessibility.md` | `docs/status/v0_1/status_task_018_web_state_and_accessibility.md` | done |
| Feature 005 | Task 019 | `docs/task/v0_1/task_019_backend_integration_tests.md` | `docs/status/v0_1/status_task_019_backend_integration_tests.md` | done |
| Feature 005 | Task 020 | `docs/task/v0_1/task_020_web_workflow_tests.md` | `docs/status/v0_1/status_task_020_web_workflow_tests.md` | done |
| Feature 005 | Task 021 | `docs/task/v0_1/task_021_full_parse_workflow_acceptance.md` | `docs/status/v0_1/status_task_021_full_parse_workflow_acceptance.md` | done |
| Feature 005 | Task 022 | `docs/task/v0_1/task_022_v0_1_documentation_closeout.md` | `docs/status/v0_1/status_task_022_v0_1_documentation_closeout.md` | done |
| Feature 006 | Task 023 | `docs/task/v0_1/task_023_llm_parse_config.md` | `docs/status/v0_1/status_task_023_llm_parse_config.md` | done |

## 5. 推荐执行顺序

1. Task 001：建立数据库会话、模型和关系。
2. Task 002：初始化并验证 Alembic 迁移。
3. Task 003：实现本地文件存储适配器。
4. Task 004：实现上传文件安全校验。
5. Task 005：建立 DOCX 解析器注册机制。
6. Task 006：实现 Worker 解析和产物登记。
7. Task 007：实现任务创建、提交后投递和失败补偿。
8. Task 008：实现任务幂等保护和受控重试。
9. Task 009：实现文档上传 API。
10. Task 010：实现文档列表、详情和分页 API。
11. Task 011：实现解析创建、状态查询和重试 API。
12. Task 012：实现产物列表、预览和下载 API。
13. Task 013：统一 API 错误结构并完善 OpenAPI。
14. Task 014：建立 Web API 客户端和类型。
15. Task 015：接入 Web 上传、列表和详情。
16. Task 016：接入任务创建、轮询和重试。
17. Task 017：实现 Markdown 预览和产物下载。
18. Task 018：完善 Web 状态反馈、测试和基础可访问性。
19. Task 019：补充后端集成测试。
20. Task 020：补充 Web 关键流程测试。
21. Task 021：执行真实服务组合的完整解析闭环验收。
22. Task 022：更新运行文档并完成 v0.1 收口记录。
23. Task 023：新增 LLM_ENABLE 开关、deepseek 配置校验和 Worker 传参。

## 6. 跨 Feature 依赖

```text
Feature 001 文档持久化与本地存储
  -> Feature 002 异步解析任务
  -> Feature 003 文档管理 API
  -> Feature 004 Web 文档工作台
  -> Feature 005 解析闭环验收
  -> Feature 006 LLM 解析配置开关
```

- Feature 003 的上传、列表和详情契约可在 Feature 002 后半段并行开发，但解析创建和真实状态查询依赖 Feature 002。
- Feature 004 可在 API 契约稳定后使用替身并行开发，接入验收仍依赖 Feature 002 和 Feature 003。
- Feature 005 必须等待前四个 Feature 的 Task 和 Status 完整后执行。

## 7. 当前完成情况

| 类型 | 总数 | 已完成 | 未完成 | 阻塞 |
| --- | --- | --- | --- | --- |
| Feature | 6 | 6 | 0 | 0 |
| Task | 23 | 23 | 0 | 0 |
| Status | 23 | 23 | 0 | 0 |

## 8. 状态说明

- Baseline、Feature 001-006 均已标记为 `done`。
- Feature 001 的 Task 001-004、Feature 002 的 Task 005-008、Feature 003 的 Task 009-013、Feature 004 的 Task 014-018 和 Feature 005 的 Task 019-022 已完成并生成 status。
- Feature 006 的 Task 023 已完成并生成 status，用于记录 LLM 解析配置开关和 deepseek 校验。
- 用户确认 Feature 拆分后，应按推荐顺序生成 Task 文档，补充逐 Task 的修改范围、禁止范围、测试命令和验收标准。
- Feature 005 只负责集成验收和版本收口，不应承载前置 Feature 未完成的主体开发。
- v0.1 可提交给用户做 release 前确认；是否创建 release 分支仍需用户明确指令。
- 不自动创建分支、合并到 `dev`、创建 release 或发布版本。
