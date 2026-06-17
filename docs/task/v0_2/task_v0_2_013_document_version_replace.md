# Task 013：文档版本替换策略

## 1. 文档信息

- 版本：v0.2
- Task 编号：013
- 状态：ready
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_004_reindex_and_version_replace.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 前置任务：Task 011、Task 012
- 预期 status：`docs/status/v0_2/status_task_v0_2_013_document_version_replace.md`

## 2. 任务目标

实现同一文档新版本成功入库后的本地替换标记，让 DocFlow 能识别当前有效索引记录并追踪旧记录被哪个新记录替换。

## 3. 修改范围

- `apps/api/src/docflow_api/db/models.py`
- `apps/api/src/docflow_api/services/indexing_records.py`
- `apps/worker/src/docflow_worker/tasks/indexing.py`
- `tests/test_indexing_retry_replace.py`
- 必要的 status / mapping 回写

## 4. 不允许修改范围

- 不调用真实 RAGFlow 删除接口。
- 不保证远端旧索引立即不可检索。
- 不改变文档版本表的创建规则。

## 5. 验收标准

- 新版本成功入库后，同一文档旧版本有效记录标记为 `SUPERSEDED`。
- 新记录保留为当前有效记录。
- 替换失败时不错误标记旧记录。
- 旧记录保存替换目标记录 ID。

## 6. 测试要求

- `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_retry_replace.py -q`
- `$env:LLM_ENABLE='False'; .\.venv\Scripts\python.exe -m pytest -q`
- `.\.venv\Scripts\python.exe -m ruff check .`
