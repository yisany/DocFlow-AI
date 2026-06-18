# Status：Task 011 chat_stream_api

## 1. 文档信息

- 版本：v0.3
- Task 编号：011
- 状态：done
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_004_sse_chat_api.md`
- 关联 task：`docs/task/v0_3/task_v0_3_011_chat_stream_api.md`
- 执行分支：`feature/v0.3_sse_chat_api`
- 生成时间：2026-06-18

## 2. 执行摘要

新增流式问答 API 路由，将回答编排内部事件转换为 SSE HTTP 响应，并为测试提供可覆盖的回答事件生成依赖。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/api/src/docflow_api/routes/chat.py` | 新增 `POST /api/conversations/{conversation_id}/chat/stream` |
| 修改 | `apps/api/src/docflow_api/main.py` | 注册聊天路由 |
| 修改 | `apps/api/src/docflow_api/dependencies.py` | 新增可覆盖的 `get_answer_event_generator` 依赖 |
| 新增 | `tests/test_chat_stream_api.py` | 覆盖成功、错误、404、校验和未配置依赖 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\.venv\Scripts\python -m pytest tests/test_chat_stream_api.py` | 通过 | 6 passed，存在现有 TestClient 弃用警告 |
| `.\.venv\Scripts\python -m pytest tests/test_conversation_api.py` | 通过 | 4 passed，存在现有 TestClient 弃用警告 |
| `.\.venv\Scripts\python -m pytest tests/test_sse_event_contract.py tests/test_chat_stream_api.py tests/test_conversation_api.py tests/test_answer_generation.py tests/test_api_errors_and_openapi.py` | 通过 | 21 passed，存在现有 TestClient 弃用警告 |
| `.\.venv\Scripts\python -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| API 可返回 `text/event-stream` | 是 | 成功测试断言响应 content-type |
| 成功路径包含开始、增量、引用和完成事件 | 是 | 事件顺序测试覆盖 |
| 失败路径返回错误事件并落库失败状态 | 是 | 检索失败和模型失败测试覆盖 |
| 客户端断开不产生未处理异常 | 是 | 生成器显式透传 `GeneratorExit`，测试路径无未捕获异常 |

## 6. 遗留问题

- 默认路由依赖当前返回未配置错误事件，真实 RAGFlow / LLM 装配留给后续集成任务或部署配置。

## 7. 风险与影响

本任务不实现 Web UI、不引入 WebSocket、不访问真实外部服务；会话历史查询 API 未改变。

## 8. 后续建议

Feature 005 可基于该 SSE 契约实现前端聊天工作台。

## 9. 分支状态

- 当前分支：`feature/v0.3_sse_chat_api`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
