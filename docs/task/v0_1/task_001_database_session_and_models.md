# Task 001：数据库会话与核心模型

## 1. 文档信息

- 版本：v0.1
- Task 编号：001
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_001_document_persistence.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 预期 status：`docs/status/v0_1/status_task_001_database_session_and_models.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.1_document_persistence`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

建立 v0.1 文档持久化所需的最小 SQLAlchemy 会话、FastAPI 数据库依赖和四类核心业务模型关系。

## 4. 背景说明

Feature 001 需要先稳定数据库访问边界和核心领域模型，后续 Alembic 迁移、本地存储、上传校验、异步解析和 HTTP API 都依赖这些模型契约。

## 5. 修改范围

允许修改：

- `apps/api/src/docflow_api/config.py`
- `apps/api/src/docflow_api/db/`
- `packages/shared/src/docflow_shared/`
- `tests/`
- `docs/status/v0_1/status_task_001_database_session_and_models.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- Web 前端业务页面；
- DOCX 解析流水线；
- RAGFlow 客户端网络行为；
- Alembic 迁移文件；
- 生产配置、密钥或真实 `storage/` 数据；
- 与本 task 无关的大范围重构。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping 和本 task。
2. 检查现有配置、测试和共享状态类型。
3. 在 API 模块中新增数据库 engine、session、Base 和 FastAPI session 依赖。
4. 定义 `documents`、`document_versions`、`parse_jobs`、`parse_artifacts` 最小模型及关系。
5. 将稳定状态枚举放在共享包中，避免 API 与 Worker 重复定义。
6. 增加使用临时 SQLite 数据库的模型关系测试。
7. 运行本 task 要求的验证命令。
8. 生成对应 status 文档。

## 8. 验收标准

- 可通过配置得到 SQLite 默认数据库 URL，且不依赖外部数据库服务。
- 四类核心模型可创建、关联、更新和查询。
- 数据库 session 生命周期可被 FastAPI 依赖安全管理。
- 模型只保存受控元数据和相对存储键，不保存客户端绝对路径。
- 测试使用临时目录或临时数据库，不污染用户真实 `storage/` 数据。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_database_models.py`
- `python -m ruff check apps/api/src/docflow_api packages/shared/src/docflow_shared tests/test_database_models.py`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 数据库配置、session、Base 和 FastAPI 依赖。
- 四类核心 SQLAlchemy 模型与关系。
- 模型关系测试。
- `docs/status/v0_1/status_task_001_database_session_and_models.md`。

## 11. 注意事项

- 不在本 task 中初始化 Alembic 或生成迁移。
- 不实现 HTTP 文档管理路由。
- 不投递或执行 Celery 解析任务。
- 不引入真实网络服务依赖。
