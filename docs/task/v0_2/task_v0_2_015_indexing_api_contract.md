# Task 015：入库 API 契约

## 1. 文档信息

- 版本：v0.2
- Task 编号：015
- 状态：ready
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_005_indexing_workspace.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 前置任务：Task 011、Task 012、Task 013、Task 014
- 预期 status：`docs/status/v0_2/status_task_v0_2_015_indexing_api_contract.md`

## 2. 任务目标

定义并实现文档版本入库创建、状态查询和失败记录重试 API，让 Web 只通过 DocFlow API 操作入库流程。

## 3. 修改范围

- `apps/api/src/docflow_api/dependencies.py`
- `apps/api/src/docflow_api/routes/documents.py`
- `apps/api/src/docflow_api/schemas/`
- `apps/api/src/docflow_api/services/indexing_records.py`
- `apps/worker/src/docflow_worker/tasks/indexing.py`
- `tests/test_indexing_api.py`
- 必要的 status / mapping 回写

## 4. 不允许修改范围

- 不访问真实 RAGFlow 网络服务。
- 不在 API 响应中暴露 RAGFlow token。
- 不改变既有上传、解析和产物 API 契约。

## 5. 验收标准

- `POST /api/document-versions/{id}/indexing` 可创建或复用入库记录并入队。
- `GET /api/document-versions/{id}/indexing` 可查询该版本入库记录。
- `POST /api/indexing-records/{id}/retry` 可受控重试失败记录。
- 重复创建不会生成多个当前有效的活跃记录。

## 6. 测试要求

- `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_api.py -q`
- `.\.venv\Scripts\python.exe -m pytest tests/test_parse_job_api.py tests/test_indexing_worker.py -q`
- `.\.venv\Scripts\python.exe -m ruff check .`
