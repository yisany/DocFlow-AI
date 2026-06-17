# Status：Task 015 入库 API 契约

## 1. 文档信息

- 版本：v0.2
- Task 编号：015
- 状态：done
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_005_indexing_workspace.md`
- 关联 task：`docs/task/v0_2/task_v0_2_015_indexing_api_contract.md`
- 执行分支：`feature/v0.2_indexing_workspace`
- 生成时间：2026-06-17

## 2. 执行摘要

实现文档版本入库创建、查询和失败记录重试 API，并通过依赖注入隔离真实 Celery/RAGFlow 调用。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `apps/api/src/docflow_api/dependencies.py` | 增加入库记录入队依赖 |
| 修改 | `apps/api/src/docflow_api/routes/documents.py` | 新增入库创建、查询、重试端点 |
| 修改 | `apps/api/src/docflow_api/schemas/documents.py` | 新增 `IndexingRecordResponse` |
| 修改 | `apps/api/src/docflow_api/services/indexing_records.py` | 新增入库请求、重试请求和重复请求保护 |
| 修改 | `apps/worker/src/docflow_worker/tasks/indexing.py` | 新增提交既有入库记录的 Worker task |
| 新增 | `tests/test_indexing_api.py` | 覆盖入库 API 契约 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_api.py -q` | 通过 | 6 passed, 1 warning |
| `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_api.py tests/test_parse_job_api.py tests/test_indexing_worker.py tests/test_indexing_retry_replace.py -q` | 通过 | 24 passed, 1 warning |
| `$env:LLM_ENABLE='False'; .\.venv\Scripts\python.exe -m pytest -q` | 通过 | 222 passed, 1 warning |
| `.\.venv\Scripts\python.exe -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 创建 API 可创建或复用入库记录并入队 | 是 | `POST /api/document-versions/{id}/indexing` |
| 查询 API 可返回版本入库记录 | 是 | `GET /api/document-versions/{id}/indexing` |
| 重试 API 可受控重试失败记录 | 是 | `POST /api/indexing-records/{id}/retry` |
| 重复创建不会生成多个当前有效活跃记录 | 是 | 活跃或 ready 记录会复用 |

## 6. 遗留问题

API 暂未提供单独的远端状态同步触发端点，当前仍由后续 worker 同步流程承担。

## 7. 风险与影响

新增 API 不暴露 RAGFlow token；真实入库仍依赖 Worker、Redis 和 RAGFlow 配置。

## 8. 后续建议

在后续版本补充权限和租户隔离后，可限制不同用户对入库记录的访问范围。

## 9. 分支状态

- 当前分支：`feature/v0.2_indexing_workspace`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
