# Task 014：重试与替换测试补充

## 1. 文档信息

- 版本：v0.2
- Task 编号：014
- 状态：ready
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_004_reindex_and_version_replace.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 前置任务：Task 011、Task 012、Task 013
- 预期 status：`docs/status/v0_2/status_task_v0_2_014_reindex_replace_tests.md`

## 2. 任务目标

补齐 Feature 004 的自动化测试闭环，覆盖重试策略、失败记录重新入库、重复请求保护、版本替换成功和替换失败。

## 3. 修改范围

- `tests/test_indexing_retry_replace.py`
- 必要时更新既有 indexing 测试断言
- 必要的 status / mapping 回写

## 4. 不允许修改范围

- 不访问真实 RAGFlow 网络服务。
- 不以降低现有测试覆盖为代价通过测试。
- 不跳过迁移测试。

## 5. 验收标准

- Feature 004 相关测试通过。
- 既有入库 worker 和记录模型测试继续通过。
- 完整后端测试和 ruff 通过或真实记录失败原因。

## 6. 测试要求

- `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_retry_replace.py tests/test_indexing_worker.py tests/test_indexing_records.py tests/test_migrations.py -q`
- `$env:LLM_ENABLE='False'; .\.venv\Scripts\python.exe -m pytest -q`
- `.\.venv\Scripts\python.exe -m ruff check .`
