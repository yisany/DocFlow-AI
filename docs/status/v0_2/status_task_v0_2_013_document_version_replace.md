# Status：Task 013 文档版本替换策略

## 1. 文档信息

- 版本：v0.2
- Task 编号：013
- 状态：done
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_004_reindex_and_version_replace.md`
- 关联 task：`docs/task/v0_2/task_v0_2_013_document_version_replace.md`
- 执行分支：`feature/v0.2_reindex_and_version_replace`
- 生成时间：2026-06-17

## 2. 执行摘要

实现文档新版本入库后的本地替换标记。新记录提交成功后，同一文档其他当前记录会标记为 `SUPERSEDED` 并记录替换目标。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `apps/api/src/docflow_api/services/indexing_records.py` | 新增 `mark_previous_document_records_superseded` |
| 修改 | `apps/worker/src/docflow_worker/tasks/indexing.py` | 新增 `replace_document_version_indexing` 和 Celery task |
| 新增 | `tests/test_indexing_retry_replace.py` | 覆盖替换成功和替换失败 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_retry_replace.py tests/test_indexing_worker.py tests/test_indexing_records.py tests/test_migrations.py -q` | 通过 | 17 passed |
| `$env:LLM_ENABLE='False'; .\.venv\Scripts\python.exe -m pytest -q` | 通过 | 216 passed, 1 warning |
| `.\.venv\Scripts\python.exe -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 新版本成功入库后旧记录标记为 `SUPERSEDED` | 是 | 测试覆盖同一文档 v1 -> v2 |
| 新记录保留为当前有效记录 | 是 | `is_current=True` |
| 替换失败时不错误标记旧记录 | 是 | 上传失败测试保持旧记录 `READY` |
| 旧记录保存替换目标记录 ID | 是 | `replaced_by_record_id` 指向新记录 |

## 6. 遗留问题

当前仅做本地替换标记，未调用 RAGFlow 删除或停用旧文档接口。

## 7. 风险与影响

远端旧索引可能在一段时间内仍可检索，需在后续联调文档中说明一致性窗口。

## 8. 后续建议

如 RAGFlow 删除接口稳定，可在客户端适配层补充旧文档停用或删除能力。

## 9. 分支状态

- 当前分支：`feature/v0.2_reindex_and_version_replace`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
