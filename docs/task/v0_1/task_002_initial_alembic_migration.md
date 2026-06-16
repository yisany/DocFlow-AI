# Task 002：初始 Alembic 迁移

## 1. 文档信息

- 版本：v0.1
- Task 编号：002
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_001_document_persistence.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置任务：Task 001 数据库会话与核心模型
- 预期 status：`docs/status/v0_1/status_task_002_initial_alembic_migration.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认 Task 001 已完成并生成对应 status；
2. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
3. 切换到 `feature/v0.1_document_persistence`；
4. 在该 feature 分支上完成本 task；
5. 完成后停留在该 feature 分支；
6. 不自动合并回 `dev`；
7. 不删除任何分支。

## 3. 任务目标

初始化 Alembic 配置并生成首个可复现迁移，使空 SQLite 数据库可升级到包含四类核心表的当前结构。

## 4. 背景说明

Task 001 建立模型后，需要用 Alembic 固化数据库结构，保证服务重启、环境重建和后续 schema 演进都具备可重复执行的迁移路径。

## 5. 修改范围

允许修改：

- `alembic.ini`
- `migrations/`
- `apps/api/src/docflow_api/db/`
- `tests/`
- `docs/status/v0_1/status_task_002_initial_alembic_migration.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- Task 001 已稳定的公共模型字段语义；
- Web 前端业务页面；
- DOCX 解析流水线；
- RAGFlow 客户端网络行为；
- 生产配置、密钥或真实数据库文件；
- 与迁移无关的大范围重构。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Task 001 status 和本 task。
2. 检查 Task 001 的模型 metadata 暴露方式。
3. 初始化 Alembic 配置，使迁移环境读取项目模型 metadata。
4. 生成包含 `documents`、`document_versions`、`parse_jobs`、`parse_artifacts` 的初始迁移。
5. 增加迁移验证测试，使用临时 SQLite 数据库执行 upgrade。
6. 如支持受控 downgrade，验证 downgrade 不影响用户真实数据。
7. 运行本 task 要求的验证命令。
8. 生成对应 status 文档。

## 8. 验收标准

- `alembic upgrade head` 可在空临时 SQLite 数据库上成功创建四类核心表。
- 迁移不依赖外部数据库服务。
- Alembic metadata 来源清晰，后续模型变更可被迁移环境发现。
- 迁移测试不读写仓库真实数据库或用户 `storage/` 数据。
- 迁移文件可复现，不包含本机绝对路径或敏感信息。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_migrations.py`
- `python -m ruff check alembic.ini migrations apps/api/src/docflow_api tests/test_migrations.py`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- Alembic 配置。
- 初始迁移脚本。
- 迁移验证测试。
- `docs/status/v0_1/status_task_002_initial_alembic_migration.md`。

## 11. 注意事项

- 不新增 HTTP 路由。
- 不实现本地文件存储适配器。
- 不修改真实数据库文件。
- 不将 SQLite 文件或迁移测试产物提交到仓库。
