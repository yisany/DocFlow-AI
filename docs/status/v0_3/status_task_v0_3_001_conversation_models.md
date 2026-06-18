# Status：Task 001 conversation_models

## 1. 文档信息

- 版本：v0.3
- Task 编号：001
- 状态：done
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_001_conversation_persistence.md`
- 关联 task：`docs/task/v0_3/task_v0_3_001_conversation_models.md`
- 执行分支：`feature/v0.3_conversation_persistence`
- 生成时间：2026-06-18

## 2. 执行摘要

新增会话、消息和消息引用的 SQLAlchemy 模型、共享枚举和 Alembic 迁移，为 v0.3 问答历史持久化提供基础结构。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `apps/api/src/docflow_api/db/models.py` | 新增 `Conversation`、`Message`、`MessageCitation` 模型和关系 |
| 修改 | `apps/api/src/docflow_api/db/__init__.py` | 导出新增模型 |
| 修改 | `packages/shared/src/docflow_shared/status.py` | 新增 `MessageRole`、`MessageStatus` 枚举 |
| 新增 | `migrations/versions/20260618_0004_conversation_persistence.py` | 创建会话、消息和引用表 |
| 修改 | `tests/test_migrations.py` | 覆盖新表和关键字段 |
| 修改 | `tests/test_database_models.py` | 覆盖会话、消息、引用关系往返 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `python -m pytest tests/test_migrations.py` | 失败 | 全局 Python 缺少 `alembic`，收集阶段失败 |
| `python -m pytest tests/test_database_models.py` | 失败 | 全局 Python 缺少 `pydantic_settings`，收集阶段失败 |
| `.\.venv\Scripts\python -m pytest tests/test_migrations.py` | 通过 | 1 passed |
| `.\.venv\Scripts\python -m pytest tests/test_database_models.py` | 通过 | 4 passed |
| `.\.venv\Scripts\python -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 会话可关联知识库配置或知识库标识 | 是 | `conversations.ragflow_dataset_id` 非空并建索引 |
| 消息可保存角色、内容、状态、错误摘要和时间字段 | 是 | `messages` 包含 role/content/status/error_message 和时间字段 |
| 引用可关联助手消息并保存来源定位信息 | 是 | `message_citations` 关联消息，并保存文档、版本、章节、片段、排序和快照 |
| 迁移测试覆盖新表存在和关键字段 | 是 | 已更新 `tests/test_migrations.py` |

## 6. 遗留问题

- v0.3 baseline 当前仍为 `draft`，但用户明确指定执行 Feature 001，且 task 文档为 `ready`。

## 7. 风险与影响

新增三张表和共享枚举，不修改现有文档、解析和入库 API 响应结构。SQLite 长消息体积控制和归档策略留待后续任务。

## 8. 后续建议

继续执行 Task 002 的服务层封装，避免后续路由直接操作 SQLAlchemy 模型。

## 9. 分支状态

- 当前分支：`feature/v0.3_conversation_persistence`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
