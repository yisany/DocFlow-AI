# Status：Task 011 入库失败重试策略

## 1. 文档信息

- 版本：v0.2
- Task 编号：011
- 状态：done
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_004_reindex_and_version_replace.md`
- 关联 task：`docs/task/v0_2/task_v0_2_011_indexing_retry_policy.md`
- 执行分支：`feature/v0.2_reindex_and_version_replace`
- 生成时间：2026-06-17

## 2. 执行摘要

为入库记录增加重试次数、当前有效标记和替换关联字段，并定义失败记录的受控重试策略。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `apps/api/src/docflow_api/db/models.py` | `IndexingRecord` 增加 `retry_count`、`is_current`、`replaced_by_record_id` |
| 新增 | `migrations/versions/20260617_0003_indexing_record_retry_replace.py` | 增加重试和替换字段迁移 |
| 修改 | `apps/api/src/docflow_api/services/indexing_records.py` | 增加最大重试次数、可重试判断和重试准备 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_retry_replace.py tests/test_indexing_worker.py tests/test_indexing_records.py tests/test_migrations.py -q` | 通过 | 17 passed |
| `$env:LLM_ENABLE='False'; .\.venv\Scripts\python.exe -m pytest -q` | 通过 | 216 passed, 1 warning |
| `.\.venv\Scripts\python.exe -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 入库记录保存重试次数 | 是 | `retry_count` 默认 0 |
| 仅失败状态允许重新提交 | 是 | `prepare_indexing_retry` 校验 `FAILED` |
| 超过最大重试次数时明确拒绝 | 是 | 最大重试次数为 3 |
| 错误信息不泄露外部服务密钥 | 是 | 沿用错误截断与假客户端测试 |

## 6. 遗留问题

错误分类初版以本地状态和最大次数控制为主，真实 RAGFlow 错误码细分需后续联调补充。

## 7. 风险与影响

新增数据库字段需要执行迁移；既有记录会获得默认重试次数和当前有效标记。

## 8. 后续建议

Feature 005 可在 API 层暴露重试入口和状态查询。

## 9. 分支状态

- 当前分支：`feature/v0.2_reindex_and_version_replace`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
