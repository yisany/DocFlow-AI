# Feature 001：会话持久化模型

## 1. 文档信息

- 版本：v0.3
- Feature 编号：001
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 推荐分支：`feature/v0.3_conversation_persistence`

## 2. 功能目标

建立会话、消息、引用和执行状态的最小持久化模型，为知识库问答、历史消息查询、失败恢复和引用展示提供稳定数据基础。

## 3. 背景与问题

v0.2 完成文档入库后，系统仍缺少会话和消息记录。没有持久化模型时，API 无法创建绑定知识库的会话，也无法在刷新或服务重启后恢复用户问题、助手回答、失败原因和引用证据。

## 4. 功能范围

- 新增 `conversations`、`messages`、`message_citations` 等最小数据结构。
- 会话必须绑定可用知识库或默认知识库配置。
- 消息记录区分用户、助手和系统状态，保存状态、错误摘要和生成时间。
- 引用记录保存文档、章节、片段、排序和来源快照。
- 提供服务层函数用于创建会话、追加消息、更新状态和查询历史。
- 增加迁移、模型和服务测试。

## 5. 非目标范围

- 不实现真实检索或模型生成。
- 不实现 SSE 流式接口。
- 不实现 Web 聊天页面。
- 不引入完整权限、多租户或匿名访问体系。
- 不保存 RAGFlow、LLM Token 或其他敏感配置。

## 6. 设计方案

会话持久化位于 API 数据库边界内。HTTP 路由只调用服务函数；后续检索、回答生成和 SSE 编排依赖这些服务函数记录过程状态，不直接操作 SQLAlchemy 模型。

建议最小关系：

```text
conversations 1 -> N messages
messages      1 -> N message_citations
```

内部消息状态建议覆盖 `pending`、`streaming`、`completed`、`failed`、`cancelled`，具体枚举由 task 根据现有 shared 类型风格确定。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| `apps/api/src/docflow_api/db/models.py` | 修改 | 增加会话、消息和引用模型 |
| `migrations/versions/` | 新增 | 增加 v0.3 会话相关迁移 |
| `apps/api/src/docflow_api/services/` | 新增或修改 | 增加会话持久化服务 |
| `apps/api/src/docflow_api/schemas/` | 新增或修改 | 增加会话与消息 DTO |
| `tests/` | 新增或修改 | 覆盖迁移、模型关系和服务行为 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 001 | `docs/task/v0_3/task_v0_3_001_conversation_models.md` | 新增会话、消息和引用模型及迁移 | ready |
| Task 002 | `docs/task/v0_3/task_v0_3_002_conversation_service.md` | 实现会话创建、消息追加、状态更新和历史查询服务 | ready |
| Task 003 | `docs/task/v0_3/task_v0_3_003_conversation_api_contract.md` | 提供会话创建、列表和历史消息 API | ready |

## 9. 依赖关系

- 前置 Feature：依赖 v0.2 知识库配置和入库状态基础。
- 后续 Feature：Feature 003、Feature 004、Feature 005。
- 阻塞条件：会话和消息模型未稳定前，不应实现可持久化的流式问答。

## 10. 验收标准

- 可创建绑定知识库的会话。
- 可保存用户消息、助手消息、状态、错误摘要和引用记录。
- 可查询会话列表和单个会话历史消息。
- 数据库迁移可在现有 v0.2 数据库上前进升级。
- 测试覆盖模型关系、状态更新和历史查询。

## 11. 风险与限制

- 引用字段需要兼容后续 RAGFlow 返回结构，首版应保留来源快照但避免保存敏感内容。
- 长消息和长引用片段可能影响 SQLite 存储体积，需要后续增加裁剪和归档策略。
- 权限模型不在 v0.3 范围内，首版会话默认面向本地单用户场景。

## 12. 后续建议

完成后进入 Feature 002，基于稳定的数据模型封装 RAGFlow 检索结果和引用归一化。
