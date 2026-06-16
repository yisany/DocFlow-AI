# Feature 001：文档持久化与本地存储

## 1. 文档信息

- 版本：v0.1
- Feature 编号：001
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 推荐分支：`feature/v0.1_document_persistence`

## 2. 功能目标

建立文档解析闭环所需的最小持久化与文件存储能力，使上传文件、文档版本、解析任务和解析产物在服务重启后仍可安全查询和关联。

## 3. 背景与问题

当前项目没有 SQLAlchemy 业务模型、数据库会话和 Alembic 迁移，也没有统一的文件存储边界。解析器只能返回本地产物路径，API 和 Worker 无法可靠管理文件生命周期与业务状态。v0.1 初版选择 SQLite 降低本地闭环部署复杂度。

## 4. 功能范围

- 配置面向 SQLite 的 SQLAlchemy Engine、Session 和 FastAPI 数据库依赖。
- 定义 `documents`、`document_versions`、`parse_jobs`、`parse_artifacts` 最小模型。
- 初始化 Alembic 并生成首个可复现迁移。
- 定义本地文件存储协议与实现，隔离物理路径组织方式。
- 实现 DOCX 扩展名、文件大小、文件名和路径安全校验。
- 使用临时目录与测试数据库验证模型关系、迁移和存储行为。

## 5. 非目标范围

- 提供完整文档管理 HTTP 路由。
- 投递或执行 Celery 解析任务。
- 云对象存储、文件去重和垃圾回收策略。
- 用户、权限、多租户和审计模型。
- RAGFlow 外部 ID 或会话数据模型。

## 6. 设计方案

数据库只保存业务元数据和受控的相对存储键，不保存不受约束的客户端路径。文件操作统一通过存储适配器完成，API、Worker 和解析器不自行拼接根目录。

v0.1 使用 SQLite 文件数据库作为默认实现，模型和迁移避免使用 SQLite 专属语义，便于后续切换 PostgreSQL。SQLite 数据库文件应位于受控本地数据目录，不能提交到仓库。

建议最小关系：

```text
documents 1 -> N document_versions
document_versions 1 -> N parse_jobs
parse_jobs 1 -> N parse_artifacts
```

上传文件先写入临时位置，完成校验后再原子移动到受控目录。模型字段、唯一约束、级联行为和状态枚举由 Task 文档进一步确定，不在 Feature 阶段固定未经验证的细节。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| `apps/api/src/docflow_api/config.py` | 修改 | 增加 SQLite 数据库和存储配置 |
| `apps/api/src/docflow_api/db/` | 新增 | Engine、Session、依赖和基础模型 |
| `packages/shared/` | 修改或新增 | 稳定的业务状态与存储类型 |
| `packages/storage/` 或现有适配层目录 | 新增 | 本地文件存储协议与实现，实际路径由 Task 确认 |
| `alembic.ini`、`migrations/` | 新增 | Alembic 配置和首个迁移 |
| `tests/` | 修改或新增 | 模型、迁移、校验和存储测试 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 001 | `docs/task/v0_1/task_001_database_session_and_models.md` | 建立数据库会话、基础模型和关系 | done |
| Task 002 | `docs/task/v0_1/task_002_initial_alembic_migration.md` | 初始化 Alembic 并验证迁移 | done |
| Task 003 | `docs/task/v0_1/task_003_local_file_storage.md` | 实现本地存储协议与适配器 | done |
| Task 004 | `docs/task/v0_1/task_004_upload_file_validation.md` | 实现 DOCX 上传安全校验 | done |

## 9. 依赖关系

- 前置 Feature：无，依赖 v0.0 已完成的解析协议与 DOCX 解析器。
- 后续 Feature：Feature 002、Feature 003。
- 阻塞条件：模型、迁移或存储适配器未稳定前，不应实现依赖其契约的业务任务和完整 API。

## 10. 验收标准

- 四类核心记录可创建、关联、更新和查询。
- Alembic 可从空数据库升级到当前版本，并可执行受控降级验证。
- 上传原文件和解析产物只能写入配置的存储根目录内。
- 非 DOCX、超限、危险文件名和路径穿越输入被明确拒绝。
- 服务重启后，数据库记录和文件映射仍可恢复查询。
- 自动化测试不依赖外部数据库服务或用户真实 `storage/` 数据。

## 11. 风险与限制

- SQLite 并发写能力有限，不适合作为高并发或多实例部署数据库。
- 后续迁移 PostgreSQL 时，需要重新验证约束、事务、类型和锁行为。
- 数据库记录与文件写入无法天然构成单一事务，需要补偿策略。
- 本地存储适配器只适合单机或共享卷部署。

## 12. 后续建议

完成后拆解并执行 Feature 002 的异步任务，同时允许 Feature 003 先定义依赖已稳定模型的只读 HTTP 契约。
