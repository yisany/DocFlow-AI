# Task 001：会话、消息和引用模型

## 1. 文档信息

- 版本：v0.3
- Task 编号：001
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_001_conversation_persistence.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 预期 status：`docs/status/v0_3/status_task_v0_3_001_conversation_models.md`

## 2. 分支要求

创建或切换到 `feature/v0.3_conversation_persistence`，完成后停留在该分支；不自动合并、发布或删除分支。

## 3. 任务目标

新增会话、消息和引用的数据库模型与迁移，为后续问答持久化提供最小数据结构。

## 4. 背景说明

v0.3 需要保存会话历史、回答状态和引用来源。本任务只建立数据结构，不实现问答流程。

## 5. 修改范围

- `apps/api/src/docflow_api/db/models.py`
- `migrations/versions/`
- `packages/shared/`（仅在需要共享枚举时）
- `tests/test_migrations.py`
- `tests/test_database_models.py` 或新增等价测试

## 6. 不允许修改范围

- 不调用 RAGFlow 或 LLM。
- 不实现 API 路由、SSE 或 Web 页面。
- 不修改生产配置、密钥或真实用户数据。
- 不重构现有文档、解析和入库模型。

## 7. 实施步骤

1. 阅读 v0.3 baseline、Feature 001 和 mapping。
2. 检查现有数据库模型、迁移命名和测试风格。
3. 设计 `conversations`、`messages`、`message_citations` 的最小字段和关系。
4. 增加 Alembic 迁移并确保可从 v0.2 向前升级。
5. 增加模型关系和迁移测试。
6. 生成对应 status 文档。

## 8. 验收标准

- 会话可关联知识库配置或知识库标识。
- 消息可保存角色、内容、状态、错误摘要和时间字段。
- 引用可关联助手消息并保存来源定位信息。
- 迁移测试覆盖新表存在和关键字段。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_migrations.py`
- `python -m pytest tests/test_database_models.py`

## 10. 交付物

- 数据库模型和迁移。
- 模型与迁移测试。
- `docs/status/v0_3/status_task_v0_3_001_conversation_models.md`。

## 11. 注意事项

- 字段命名保持与现有 SQLAlchemy 模型一致。
- 不保存外部服务 token 或完整敏感响应。
- 发现 v0.2 模型约束影响会话绑定时，在 status 中记录。
