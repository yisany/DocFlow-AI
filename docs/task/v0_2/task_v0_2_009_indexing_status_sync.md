# Task 009：入库状态同步

## 1. 文档信息

- 版本：v0.2
- Task 编号：009
- 状态：ready
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_003_document_indexing_workflow.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 前置任务：Task 007、Task 008
- 预期 status：`docs/status/v0_2/status_task_v0_2_009_indexing_status_sync.md`

## 2. 任务目标

实现远端文档状态查询和内部状态转换，将 RAGFlow 文档状态同步到本地入库记录。

## 3. 修改范围

- `apps/worker/src/docflow_worker/tasks/indexing.py`
- `tests/test_indexing_worker.py`

## 4. 不允许修改范围

- 不实现前端轮询或 HTTP 状态接口。
- 不把 RAGFlow 原始状态作为内部公共状态。

## 5. 验收标准

- `GREEN` 映射为 `ready`。
- `RED` 映射为 `failed`。
- 其他状态映射为 `indexing`。
- 同步保存外部状态快照。

## 6. 测试要求

- `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_worker.py -q`
- `.\.venv\Scripts\python.exe -m ruff check apps/worker/src/docflow_worker/tasks/indexing.py tests/test_indexing_worker.py`
