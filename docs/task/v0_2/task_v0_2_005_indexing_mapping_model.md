# Task 005：入库映射模型与迁移

## 1. 文档信息

- 版本：v0.2
- Task 编号：005
- 状态：ready
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_002_kb_configuration_mapping.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 前置任务：Task 004
- 预期 status：`docs/status/v0_2/status_task_v0_2_005_indexing_mapping_model.md`

## 2. 分支要求

在 `feature/v0.2_kb_configuration_mapping` 分支执行，完成后不自动合并回 `dev`。

## 3. 任务目标

新增本地 `indexing_records` 模型和 Alembic 迁移，用于保存文档版本与 RAGFlow 数据集、文档等外部 ID 的映射。

## 4. 背景说明

Feature 003 的入库任务需要可持久化的本地记录来保存外部 ID、状态快照和错误摘要。该 task 只建立模型和迁移，不执行真实入库。

## 5. 修改范围

- `apps/api/src/docflow_api/db/models.py`
- `migrations/versions/`
- `tests/` 中的模型或迁移测试

## 6. 不允许修改范围

- 不实现 Worker 入库任务。
- 不实现 Web 或 API 操作入口。
- 不访问真实 RAGFlow 服务。

## 7. 实施步骤

1. 新增 `IndexingRecord` SQLAlchemy 模型。
2. 建立 `DocumentVersion` 到 `IndexingRecord` 的一对多关系。
3. 新增迁移创建 `indexing_records` 表和必要索引。
4. 增加模型关系测试。

## 8. 验收标准

- `document_versions` 可关联多条入库记录。
- 映射记录可保存 `ragflow_dataset_id`、`ragflow_document_id`、外部状态快照和错误摘要。
- 迁移可从 v0.1 schema 向前升级并可受控降级。

## 9. 测试要求

- `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_records.py -q`
- `.\.venv\Scripts\python.exe -m pytest tests/test_migrations.py -q`
- `.\.venv\Scripts\python.exe -m ruff check apps/api/src/docflow_api/db/models.py migrations tests/test_indexing_records.py tests/test_migrations.py`

## 10. 交付物

- 模型与迁移。
- 模型 / 迁移测试。
- status 文档。
