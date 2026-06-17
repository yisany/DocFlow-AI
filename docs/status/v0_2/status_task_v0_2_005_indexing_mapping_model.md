# Status：Task 005 入库映射模型与迁移

## 1. 文档信息

- 版本：v0.2
- Task 编号：005
- 状态：done
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_002_kb_configuration_mapping.md`
- 关联 task：`docs/task/v0_2/task_v0_2_005_indexing_mapping_model.md`
- 执行分支：`feature/v0.2_kb_configuration_mapping`
- 生成时间：2026-06-17

## 2. 执行摘要

新增 `indexing_records` 本地映射表、SQLAlchemy 模型和 Alembic 迁移，用于保存文档版本与 RAGFlow 数据集、文档、任务和外部状态快照的关系。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `apps/api/src/docflow_api/db/models.py` | 新增 `IndexingRecord` 和 `DocumentVersion.indexing_records` |
| 修改 | `apps/api/src/docflow_api/db/__init__.py` | 导出 `IndexingRecord` |
| 新增 | `migrations/versions/20260617_0002_indexing_records.py` | 新增映射表迁移 |
| 新增 | `tests/test_indexing_records.py` | 覆盖模型关系和 JSON 状态快照 |
| 修改 | `tests/test_migrations.py` | 验证迁移包含 `indexing_records` |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\.venv\Scripts\python.exe -m pytest tests/test_api_config.py tests/test_indexing_records.py tests/test_indexing_service.py tests/test_migrations.py -q` | 通过 | 10 passed |
| `$env:LLM_ENABLE='False'; .\.venv\Scripts\python.exe -m pytest -q` | 通过 | 197 passed, 1 warning |
| `.\.venv\Scripts\python.exe -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 文档版本可关联多条入库记录 | 是 | 已建立一对多关系 |
| 保存 RAGFlow 外部 ID | 是 | 支持 dataset、document、job ID |
| 保存外部状态快照和错误摘要 | 是 | 支持 JSON 快照、外部状态和错误信息 |
| 迁移可升级并降级 | 是 | `tests/test_migrations.py` 已覆盖 upgrade head 和 downgrade base |

## 6. 遗留问题

暂无已知遗留问题。

## 7. 风险与影响

迁移新增表，不修改已有表字段；后续版本替换策略可能需要补充唯一约束或有效版本标记。

## 8. 后续建议

Feature 004 设计版本替换时再细化当前有效记录约束。

## 9. 分支状态

- 当前分支：`feature/v0.2_kb_configuration_mapping`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
