# Status：Task 012 失败记录重新入库

## 1. 文档信息

- 版本：v0.2
- Task 编号：012
- 状态：done
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_004_reindex_and_version_replace.md`
- 关联 task：`docs/task/v0_2/task_v0_2_012_reindex_operation.md`
- 执行分支：`feature/v0.2_reindex_and_version_replace`
- 生成时间：2026-06-17

## 2. 执行摘要

实现失败入库记录的重新提交入口，复用原记录并在重试前清理上一次远端状态和错误信息。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `apps/api/src/docflow_api/services/indexing_records.py` | `prepare_indexing_retry` 负责幂等状态校验和字段清理 |
| 修改 | `apps/worker/src/docflow_worker/tasks/indexing.py` | 新增 `retry_indexing_record` 和 Celery task |
| 新增 | `tests/test_indexing_retry_replace.py` | 覆盖重试成功和重复重试拒绝 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_retry_replace.py tests/test_indexing_worker.py tests/test_indexing_records.py tests/test_migrations.py -q` | 通过 | 17 passed |
| `$env:LLM_ENABLE='False'; .\.venv\Scripts\python.exe -m pytest -q` | 通过 | 216 passed, 1 warning |
| `.\.venv\Scripts\python.exe -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 失败记录可重新进入提交流程 | 是 | `retry_indexing_record` 复用原记录 |
| 重试时清理旧状态和错误 | 是 | 远端 ID、状态快照和错误信息会清空 |
| 非失败记录重复重试会被拒绝 | 是 | 状态已变为 `PARSING` 后再次重试抛错 |
| 重试成功后保存新的远端状态 | 是 | 测试验证新的 RAGFlow document id |

## 6. 遗留问题

Worker 崩溃后停留在 `SUBMITTING` 的恢复策略尚未实现，后续可结合定时巡检补充。

## 7. 风险与影响

重新入库仍依赖本地事务和状态判断，暂不调用远端旧文档删除能力。

## 8. 后续建议

Feature 005 在 API 层暴露重试操作时，应返回不可重试原因。

## 9. 分支状态

- 当前分支：`feature/v0.2_reindex_and_version_replace`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
