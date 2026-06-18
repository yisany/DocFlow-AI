# v0.3 Baseline：知识库问答

## 1. 文档信息

- 版本：v0.3
- 状态：draft
- 创建时间：2026-06-15
- 最后更新：2026-06-18
- 关联 mapping：`docs/mapping/v0_3_mapping.md`

## 2. 版本目标

基于已完成入库的知识库提供可追溯的智能问答能力，支持创建会话、流式生成回答、保存消息历史并展示引用来源。

## 3. 背景与问题

完成文档入库后，系统仍缺少面向用户的检索和问答入口，也没有会话数据模型、流式响应协议及引用证据展示能力。

## 4. 版本范围

- 建立 `conversations` 和 `messages` 等最小会话数据模型。
- 创建会话并绑定一个可用知识库。
- 通过适配层调用 RAGFlow 检索能力。
- 调用配置的大模型生成回答。
- 通过 SSE 返回增量回答和终止状态。
- 保存用户消息、助手回答、执行状态和错误信息。
- 保存并展示引用文档、章节和片段。
- 提供会话列表、历史消息和问答 Web 界面。
- 使用替身覆盖检索、模型和流式响应测试。

## 5. 非目标范围

- 多智能体编排、复杂工作流或自主工具调用。
- 面向公众开放的匿名访问和完整权限体系。
- 模型微调、训练和自建推理平台。
- 对回答正确率作无依据的绝对承诺。
- 多知识库自动路由和跨租户共享。

## 6. 设计原则

- 检索、回答生成和 HTTP 流式协议保持分层。
- 回答必须尽可能携带可定位的引用证据。
- 会话历史持久化与流式传输失败可恢复。
- LLM 和 RAGFlow 凭据只存在于服务端配置。
- 单元测试不请求真实模型或外部检索服务。

## 7. Feature 拆分

| Feature | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Feature 001 | `docs/feature/v0_3/feature_v0_3_001_conversation_persistence.md` | 建立会话、消息和引用数据模型 | ready |
| Feature 002 | `docs/feature/v0_3/feature_v0_3_002_retrieval_adapter.md` | 封装知识库检索和结果转换 | ready |
| Feature 003 | `docs/feature/v0_3/feature_v0_3_003_answer_generation.md` | 编排检索上下文和模型回答 | ready |
| Feature 004 | `docs/feature/v0_3/feature_v0_3_004_sse_chat_api.md` | 提供可靠的流式问答 HTTP 契约 | ready |
| Feature 005 | `docs/feature/v0_3/feature_v0_3_005_chat_workspace.md` | 展示会话、流式回答和引用来源 | ready |

## 8. 关键设计

```text
User question
  -> conversation service
  -> RAGFlow retrieval adapter
  -> normalized citations and context
  -> LLM adapter
  -> SSE events
  -> persisted message and citations
```

需要定义明确的 SSE 事件类型，例如开始、增量文本、引用、完成和错误；具体字段由 Feature 文档确定。

## 9. 验收标准

- 用户可创建绑定知识库的会话并发送问题。
- API 可通过 SSE 持续返回回答内容并明确结束或失败。
- 会话和消息在刷新或重启后仍可查询。
- 回答可展示关联文档、章节或片段引用。
- 检索失败、模型失败和客户端断开具有明确处理逻辑。
- Web 不接触 RAGFlow、LLM 或数据库凭据。
- 测试可使用替身验证流式事件顺序和持久化结果。

## 10. 风险与限制

- 检索质量和模型输出存在不确定性，需要后续评测体系。
- SSE 连接中断可能造成客户端显示与服务端持久化状态不一致。
- 引用粒度受 RAGFlow 返回结构和切片策略限制。
- 长会话需要上下文裁剪和成本控制，首版仅提供基础策略。

## 11. 后续建议

在问答闭环稳定后扩展更多输入格式，并逐步补充检索质量评测、权限和运营能力。
