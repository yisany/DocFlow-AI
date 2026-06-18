# Task 011：流式问答 API

## 1. 文档信息

- 版本：v0.3
- Task 编号：011
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_004_sse_chat_api.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 预期 status：`docs/status/v0_3/status_task_v0_3_011_chat_stream_api.md`

## 2. 分支要求

创建或切换到 `feature/v0.3_sse_chat_api`，完成后停留在该分支；不自动合并、发布或删除分支。

## 3. 任务目标

实现发送问题的流式问答 API，将回答编排内部事件转换为 SSE HTTP 响应。

## 4. 背景说明

用户需要在 Web 中看到增量回答；API 必须明确完成和错误终止状态。

## 5. 修改范围

- `apps/api/src/docflow_api/routes/`
- `apps/api/src/docflow_api/schemas/`
- `apps/api/src/docflow_api/main.py`（仅注册路由）
- `tests/` 中聊天 API 测试

## 6. 不允许修改范围

- 不实现 Web UI。
- 不调用真实 RAGFlow 或 LLM。
- 不改变会话历史查询 API。
- 不引入 WebSocket。

## 7. 实施步骤

1. 确认 Task 010 已完成。
2. 新增聊天流式路由并接入回答编排服务。
3. 将内部事件转换为 SSE 文本格式。
4. 处理业务错误、未找到会话和客户端断开。
5. 增加 API 测试。
6. 生成对应 status 文档。

## 8. 验收标准

- API 可返回 `text/event-stream`。
- 成功路径包含开始、增量、引用和完成事件。
- 失败路径返回错误事件并落库失败状态。
- 客户端断开不产生未处理异常。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_chat_stream_api.py`
- `python -m pytest tests/test_conversation_api.py`

## 10. 交付物

- 流式问答 API。
- API 测试。
- `docs/status/v0_3/status_task_v0_3_011_chat_stream_api.md`。

## 11. 注意事项

- SSE 格式必须易于前端解析。
- 不要在错误事件中返回密钥、prompt 全文或外部响应全文。
