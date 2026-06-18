# Status：Task 010 sse_event_contract

## 1. 文档信息

- 版本：v0.3
- Task 编号：010
- 状态：done
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_004_sse_chat_api.md`
- 关联 task：`docs/task/v0_3/task_v0_3_010_sse_event_contract.md`
- 执行分支：`feature/v0.3_sse_chat_api`
- 生成时间：2026-06-18

## 2. 执行摘要

定义问答请求 DTO、SSE 事件 DTO、引用 payload 和内部回答事件到 SSE 事件的转换与序列化。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/api/src/docflow_api/schemas/chat.py` | 新增 `ChatRequest`、`ChatSseEvent`、事件转换和 SSE 序列化 |
| 修改 | `apps/api/src/docflow_api/schemas/__init__.py` | 导出聊天相关 schema |
| 新增 | `tests/test_sse_event_contract.py` | 覆盖事件映射、JSON data 和错误截断 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\.venv\Scripts\python -m pytest tests/test_sse_event_contract.py` | 通过 | 3 passed |
| `.\.venv\Scripts\python -m pytest tests/test_sse_event_contract.py tests/test_chat_stream_api.py tests/test_conversation_api.py tests/test_answer_generation.py tests/test_api_errors_and_openapi.py` | 通过 | 21 passed，存在现有 TestClient 弃用警告 |
| `.\.venv\Scripts\python -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 每类事件字段明确且可序列化 | 是 | `start`、`delta`、`citation`、`done`、`error` 均映射到 `ChatSseEvent` |
| 事件包含会话和消息定位字段 | 是 | data 包含 `conversation_id` 和 `message_id` |
| 错误事件能表达失败原因但不泄露敏感信息 | 是 | 错误摘要最多 500 字符，不输出 prompt 或外部响应全文 |
| Web 可按事件类型更新状态 | 是 | SSE `event:` 字段与 data `event_type` 保持一致 |

## 6. 遗留问题

- 暂无已知遗留问题。

## 7. 风险与影响

事件字段将作为后续 Web 消费契约，后续修改需同步前端和测试。

## 8. 后续建议

继续使用 Task 011 路由将内部事件流转换为 `text/event-stream`。

## 9. 分支状态

- 当前分支：`feature/v0.3_sse_chat_api`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
