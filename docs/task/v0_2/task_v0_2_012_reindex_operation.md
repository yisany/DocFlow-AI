# Task 012：失败记录重新入库

## 1. 文档信息

- 版本：v0.2
- Task 编号：012
- 状态：ready
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_004_reindex_and_version_replace.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 前置任务：Task 011
- 预期 status：`docs/status/v0_2/status_task_v0_2_012_reindex_operation.md`

## 2. 任务目标

实现失败入库记录的重新提交流程，复用原入库记录并通过状态校验避免重复请求生成多个不可追踪的有效记录。

## 3. 修改范围

- `apps/api/src/docflow_api/services/indexing_records.py`
- `apps/worker/src/docflow_worker/tasks/indexing.py`
- `tests/test_indexing_retry_replace.py`
- 必要的 status / mapping 回写

## 4. 不允许修改范围

- 不实现浏览器按钮或 HTTP API。
- 不访问真实 RAGFlow 网络服务。
- 不删除远端 RAGFlow 文档。

## 5. 验收标准

- 失败记录可重新进入提交流程。
- 重试时清理上一次远端状态快照和错误信息。
- 非失败记录重复重试会被拒绝。
- 重试成功后记录保存新的远端文档状态。

## 6. 测试要求

- `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_retry_replace.py -q`
- `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_worker.py -q`
- `.\.venv\Scripts\python.exe -m ruff check .`
