# Task 011：入库失败重试策略

## 1. 文档信息

- 版本：v0.2
- Task 编号：011
- 状态：ready
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_004_reindex_and_version_replace.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 前置任务：Task 007、Task 008、Task 009、Task 010
- 预期 status：`docs/status/v0_2/status_task_v0_2_011_indexing_retry_policy.md`

## 2. 任务目标

定义入库失败后的可重试条件、重试次数记录和不可重试保护，保证失败记录不会被无限或静默重复提交。

## 3. 修改范围

- `apps/api/src/docflow_api/db/models.py`
- `migrations/versions/`
- `apps/api/src/docflow_api/services/indexing_records.py`
- 必要的测试与 status / mapping 回写

## 4. 不允许修改范围

- 不访问真实 RAGFlow 网络服务。
- 不新增用户可见 API 或 Web 操作入口。
- 不改变现有解析产物选择规则。

## 5. 验收标准

- 入库记录保存重试次数。
- 仅失败状态允许重新提交。
- 超过最大重试次数时明确拒绝。
- 错误信息不泄露外部服务密钥。

## 6. 测试要求

- `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_retry_replace.py -q`
- `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_records.py tests/test_migrations.py -q`
- `.\.venv\Scripts\python.exe -m ruff check .`
