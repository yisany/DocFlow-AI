# Feature 004：SSE 问答 API

## 1. 文档信息

- 版本：v0.3
- Feature 编号：004
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 推荐分支：`feature/v0.3_sse_chat_api`

## 2. 功能目标

提供可靠的流式问答 HTTP 契约，通过 SSE 返回开始、增量文本、引用、完成和错误事件，并保证消息状态与持久化结果可查询。

## 3. 背景与问题

用户发送问题后需要及时看到增量回答。API 必须明确事件类型、字段和终止语义，避免客户端无法判断回答是否完成或失败。流式协议还需要处理客户端断开和服务端异常。

## 4. 功能范围

- 定义并实现问答请求和 SSE 事件 DTO。
- 新增发送问题的流式 API 路由。
- 将回答编排内部事件映射为 SSE 事件。
- 处理检索失败、模型失败、持久化失败和客户端断开。
- 提供非流式历史查询复用 Feature 001 的会话 API。
- 增加 API 测试，验证事件顺序、完成状态和错误状态。

## 5. 非目标范围

- 不实现 Web 交互页面。
- 不实现 WebSocket。
- 不做公网匿名访问或完整鉴权体系。
- 不接入真实外部模型或真实 RAGFlow 服务进行单元测试。
- 不自动重试已断开的客户端连接。

## 6. 设计方案

SSE 路由只负责 HTTP 契约和事件转换。业务过程由回答编排服务驱动，持久化由服务层完成。事件类型建议至少包含：

```text
start -> delta* -> citation* -> done
start -> error
```

每个事件应包含 `conversation_id`、`message_id`、`event_type` 和必要 payload。错误事件必须可被 Web 展示为失败状态，同时服务端消息状态需要落库。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| `apps/api/src/docflow_api/routes/` | 新增或修改 | 增加 chat / conversations 路由 |
| `apps/api/src/docflow_api/schemas/` | 新增或修改 | 定义请求、响应和 SSE 事件 DTO |
| `apps/api/src/docflow_api/services/` | 修改 | 暴露可被路由消费的内部事件流 |
| `tests/` | 新增或修改 | 覆盖 SSE 事件顺序和错误语义 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 010 | `docs/task/v0_3/task_v0_3_010_sse_event_contract.md` | 定义问答请求和 SSE 事件契约 | ready |
| Task 011 | `docs/task/v0_3/task_v0_3_011_chat_stream_api.md` | 实现流式问答 API 和事件转换 | ready |
| Task 012 | `docs/task/v0_3/task_v0_3_012_chat_api_tests.md` | 覆盖 SSE 成功、错误和持久化状态测试 | ready |

## 9. 依赖关系

- 前置 Feature：Feature 001、Feature 003。
- 可选依赖：Feature 002 的真实检索适配可通过假服务先行测试。
- 后续 Feature：Feature 005。

## 10. 验收标准

- API 可通过 SSE 返回增量回答并明确结束或失败。
- 事件顺序可测试，客户端可根据事件类型更新 UI。
- 服务端保存最终回答、引用、状态和错误摘要。
- 客户端断开不会导致未捕获异常污染测试。
- OpenAPI 或文档中能理解非 SSE 的会话查询契约。

## 11. 风险与限制

- 测试框架对 SSE 流读取可能需要专门 helper，task 应优先使用现有测试工具。
- 服务端持久化与客户端显示可能在断开时不一致，首版需要记录明确状态。
- 长连接会受部署代理超时影响，v0.3 只定义应用层契约。

## 12. 后续建议

完成后进入 Feature 005，实现 Web 聊天工作台并执行 v0.3 验收收口。
