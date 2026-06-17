# Task 008：文档入库 Worker 流程

## 1. 文档信息

- 版本：v0.2
- Task 编号：008
- 状态：ready
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_003_document_indexing_workflow.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 前置任务：Task 007
- 预期 status：`docs/status/v0_2/status_task_v0_2_008_indexing_worker_task.md`

## 2. 任务目标

实现可测试的入库处理函数和 Celery 任务：创建本地入库记录、上传 Markdown 产物到 RAGFlow、保存外部文档 ID 并触发解析。

## 3. 修改范围

- `apps/worker/src/docflow_worker/tasks/indexing.py`
- `tests/test_indexing_worker.py`

## 4. 不允许修改范围

- 不实现失败重试、版本替换、HTTP API 或 Web。
- 单元测试不得访问真实 RAGFlow。

## 5. 验收标准

- 成功提交后本地记录保存 `ragflow_document_id`。
- 远端错误会把入库记录标记为 `failed`，错误摘要不包含敏感配置。
- 测试使用假 RAGFlow 客户端。

## 6. 测试要求

- `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_worker.py -q`
- `.\.venv\Scripts\python.exe -m ruff check apps/worker/src/docflow_worker/tasks/indexing.py tests/test_indexing_worker.py`
