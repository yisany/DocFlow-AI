# Status：Task 001 database_session_and_models

## 1. 文档信息

- 版本：v0.1
- Task 编号：001
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_001_document_persistence.md`
- 关联 task：`docs/task/v0_1/task_001_database_session_and_models.md`
- 执行分支：`feature/v0.1_document_persistence`
- 生成时间：2026-06-16

## 2. 执行摘要

完成 SQLite 默认数据库配置、SQLAlchemy Base/session/FastAPI 依赖、四类核心模型及关系测试。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `apps/api/src/docflow_api/config.py` | 默认数据库切换为 SQLite，并补充上传大小配置 |
| 新增 | `apps/api/src/docflow_api/db/` | 新增 Base、session 工厂、FastAPI session 依赖和业务模型 |
| 修改 | `packages/shared/src/docflow_shared/status.py` | 增加文档状态和产物类型枚举 |
| 新增 | `tests/test_database_models.py` | 覆盖配置、engine 和模型关系 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `python -m pytest tests/test_database_models.py` | 失败 | 系统 Python 缺少项目依赖，改用项目虚拟环境验证 |
| `.\\.venv\\Scripts\\python -m pytest tests/test_database_models.py` | 通过 | 3 passed |
| `.\\.venv\\Scripts\\python -m ruff check apps/api/src/docflow_api packages/shared/src/docflow_shared tests/test_database_models.py` | 通过 | All checks passed |
| `.\\.venv\\Scripts\\python -m pytest` | 通过 | 121 passed, 1 warning |
| `.\\.venv\\Scripts\\python -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| SQLite 默认数据库 URL | 是 | 代码默认值为 `sqlite:///storage/docflow.sqlite3` |
| 四类核心模型可关联查询 | 是 | 测试覆盖 document/version/job/artifact 关系 |
| FastAPI session 生命周期 | 是 | `get_db_session()` 使用 context manager 关闭 session |
| 只保存受控元数据和相对存储键 | 是 | 模型使用 `storage_key` 字段，不保存客户端路径 |
| 测试不污染真实数据 | 是 | 使用内存 SQLite 和临时目录 |

## 6. 遗留问题

- 暂无已知遗留问题。

## 7. 风险与影响

默认数据库从 PostgreSQL URL 调整为本地 SQLite；本地 `.env` 仍可通过 `DOCFLOW_DATABASE_URL` 覆盖。

## 8. 后续建议

继续执行依赖模型 metadata 的迁移和后续异步解析任务。

## 9. 分支状态

- 当前分支：`feature/v0.1_document_persistence`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
