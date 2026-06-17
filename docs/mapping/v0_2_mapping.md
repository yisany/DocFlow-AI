# v0.2 Mapping

## 1. 文档信息

- 版本：v0.2
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 状态：draft
- 创建时间：2026-06-17
- 最后更新：2026-06-17

## 2. Baseline 信息

| 类型 | 路径 | 状态 |
| --- | --- | --- |
| baseline | `docs/baseline/v0_2_baseline.md` | draft |

## 3. Feature 信息

| Feature | Feature 文档 | 目标 | 状态 |
| --- | --- | --- | --- |
| Feature 001 | `docs/feature/v0_2/feature_v0_2_001_ragflow_client.md` | 实现 RAGFlow 客户端和错误边界 | draft |
| Feature 002 | `docs/feature/v0_2/feature_v0_2_002_kb_configuration_mapping.md` | 管理知识库配置和外部 ID 映射 | draft |
| Feature 003 | `docs/feature/v0_2/feature_v0_2_003_document_indexing_workflow.md` | 提交文档并同步索引状态 | draft |
| Feature 004 | `docs/feature/v0_2/feature_v0_2_004_reindex_and_version_replace.md` | 支持重试、重新入库和版本替换 | draft |
| Feature 005 | `docs/feature/v0_2/feature_v0_2_005_indexing_workspace.md` | 提供入库 API、Web 操作和联调文档 | draft |

## 4. Feature / Task / Status 映射

下列 Task 和 Status 路径为 v0.2 推荐拆分。当前已创建 Task 001-003，后续 Task 与全部 Status 文档仍需按推荐顺序生成，并补充逐 Task 的修改范围、禁止范围、测试命令和验收标准。

| Feature | Task | Task 文档 | Status 文档 | 状态 |
| --- | --- | --- | --- | --- |
| Feature 001 | Task 001 | `docs/task/v0_2/task_v0_2_001_ragflow_settings_and_errors.md` | `docs/status/v0_2/status_task_v0_2_001_ragflow_settings_and_errors.md` | Task 已创建，Status 待创建 |
| Feature 001 | Task 002 | `docs/task/v0_2/task_v0_2_002_ragflow_http_client.md` | `docs/status/v0_2/status_task_v0_2_002_ragflow_http_client.md` | Task 已创建，Status 待创建 |
| Feature 001 | Task 003 | `docs/task/v0_2/task_v0_2_003_ragflow_client_tests.md` | `docs/status/v0_2/status_task_v0_2_003_ragflow_client_tests.md` | Task 已创建，Status 待创建 |
| Feature 002 | Task 004 | `docs/task/v0_2/task_v0_2_004_kb_settings.md` | `docs/status/v0_2/status_task_v0_2_004_kb_settings.md` | 待创建 |
| Feature 002 | Task 005 | `docs/task/v0_2/task_v0_2_005_indexing_mapping_model.md` | `docs/status/v0_2/status_task_v0_2_005_indexing_mapping_model.md` | 待创建 |
| Feature 002 | Task 006 | `docs/task/v0_2/task_v0_2_006_indexing_status_model.md` | `docs/status/v0_2/status_task_v0_2_006_indexing_status_model.md` | 待创建 |
| Feature 003 | Task 007 | `docs/task/v0_2/task_v0_2_007_indexable_artifact_selection.md` | `docs/status/v0_2/status_task_v0_2_007_indexable_artifact_selection.md` | 待创建 |
| Feature 003 | Task 008 | `docs/task/v0_2/task_v0_2_008_indexing_worker_task.md` | `docs/status/v0_2/status_task_v0_2_008_indexing_worker_task.md` | 待创建 |
| Feature 003 | Task 009 | `docs/task/v0_2/task_v0_2_009_indexing_status_sync.md` | `docs/status/v0_2/status_task_v0_2_009_indexing_status_sync.md` | 待创建 |
| Feature 003 | Task 010 | `docs/task/v0_2/task_v0_2_010_indexing_workflow_tests.md` | `docs/status/v0_2/status_task_v0_2_010_indexing_workflow_tests.md` | 待创建 |
| Feature 004 | Task 011 | `docs/task/v0_2/task_v0_2_011_indexing_retry_policy.md` | `docs/status/v0_2/status_task_v0_2_011_indexing_retry_policy.md` | 待创建 |
| Feature 004 | Task 012 | `docs/task/v0_2/task_v0_2_012_reindex_operation.md` | `docs/status/v0_2/status_task_v0_2_012_reindex_operation.md` | 待创建 |
| Feature 004 | Task 013 | `docs/task/v0_2/task_v0_2_013_document_version_replace.md` | `docs/status/v0_2/status_task_v0_2_013_document_version_replace.md` | 待创建 |
| Feature 004 | Task 014 | `docs/task/v0_2/task_v0_2_014_reindex_replace_tests.md` | `docs/status/v0_2/status_task_v0_2_014_reindex_replace_tests.md` | 待创建 |
| Feature 005 | Task 015 | `docs/task/v0_2/task_v0_2_015_indexing_api_contract.md` | `docs/status/v0_2/status_task_v0_2_015_indexing_api_contract.md` | 待创建 |
| Feature 005 | Task 016 | `docs/task/v0_2/task_v0_2_016_web_indexing_status.md` | `docs/status/v0_2/status_task_v0_2_016_web_indexing_status.md` | 待创建 |
| Feature 005 | Task 017 | `docs/task/v0_2/task_v0_2_017_ragflow_readme.md` | `docs/status/v0_2/status_task_v0_2_017_ragflow_readme.md` | 待创建 |
| Feature 005 | Task 018 | `docs/task/v0_2/task_v0_2_018_v0_2_acceptance.md` | `docs/status/v0_2/status_task_v0_2_018_v0_2_acceptance.md` | 待创建 |

## 5. 推荐执行顺序

1. Task 001：定义 RAGFlow 配置、错误类型和客户端协议。
2. Task 002：实现 HTTP 客户端请求封装、鉴权、超时和响应解析。
3. Task 003：使用假传输层覆盖客户端成功、错误和无效响应。
4. Task 004：增加默认知识库配置读取、校验和示例环境变量。
5. Task 005：新增外部 ID 映射模型和迁移。
6. Task 006：定义内部入库状态、状态转换和数据访问测试。
7. Task 007：定义解析产物入库选择和前置校验。
8. Task 008：实现文档提交、外部 ID 保存和入库任务状态流转。
9. Task 009：实现远端状态查询、转换和本地同步。
10. Task 010：补充假 RAGFlow 客户端驱动的流程测试。
11. Task 011：定义错误分类、重试条件和重试次数记录。
12. Task 012：实现失败记录重新入库和幂等保护。
13. Task 013：实现新版本入库后的旧版本替换策略。
14. Task 014：覆盖重试、重复请求、替换成功和替换失败测试。
15. Task 015：定义并实现入库创建、查询和重试 API。
16. Task 016：在 Web 展示入库状态、失败摘要和操作入口。
17. Task 017：编写 RAGFlow 配置、联调和测试边界说明。
18. Task 018：执行 v0.2 后端、前端和文档验收收口。

## 6. 跨 Feature 依赖

```text
Feature 001 RAGFlow 客户端与错误边界
  -> Feature 002 知识库配置与外部 ID 映射
  -> Feature 003 文档入库与索引状态同步
  -> Feature 004 失败重试、重新入库与版本替换
  -> Feature 005 入库 API、Web 工作台与联调文档
```

- Feature 002 依赖 Feature 001 的配置和错误边界，但模型设计可以先行评审。
- Feature 003 必须等待 Feature 001 和 Feature 002 的客户端、配置与映射模型稳定后执行。
- Feature 004 必须等待基础入库和状态同步完成后执行。
- Feature 005 的 API 契约可在 Feature 003 后半段开始设计；重试和替换入口依赖 Feature 004。

## 7. 当前完成情况

| 类型 | 总数 | 已完成 | 未完成 | 阻塞 |
| --- | --- | --- | --- | --- |
| Feature | 5 | 0 | 5 | 0 |
| Task | 18 | 0 | 18 | 0 |
| Status | 18 | 0 | 18 | 0 |

## 8. 状态说明

- Baseline 和 Feature 001-005 当前均为 `draft`，等待用户确认后可标记为 `ready`。
- Task 001-003 已创建，Task 004-018 仍为推荐拆分；执行未创建 task 前必须先生成对应 task 并明确修改范围、测试命令和验收标准。
- v0.2 所有自动化测试必须使用 mock 或假客户端隔离真实 RAGFlow 服务。
- 不自动创建分支、合并到 `dev`、创建 release 或发布版本。
