# v0.3 Mapping

## 1. 文档信息

- 版本：v0.3
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 状态：ready
- 创建时间：2026-06-18
- 最后更新：2026-06-18

## 2. Baseline 信息

| 类型 | 路径 | 状态 |
| --- | --- | --- |
| baseline | `docs/baseline/v0_3_baseline.md` | draft |

## 3. Feature 信息

| Feature | Feature 文档 | 目标 | 状态 |
| --- | --- | --- | --- |
| Feature 001 | `docs/feature/v0_3/feature_v0_3_001_conversation_persistence.md` | 建立会话、消息和引用数据模型 | ready |
| Feature 002 | `docs/feature/v0_3/feature_v0_3_002_retrieval_adapter.md` | 封装知识库检索和结果转换 | ready |
| Feature 003 | `docs/feature/v0_3/feature_v0_3_003_answer_generation.md` | 编排检索上下文和模型回答 | ready |
| Feature 004 | `docs/feature/v0_3/feature_v0_3_004_sse_chat_api.md` | 提供可靠的流式问答 HTTP 契约 | ready |
| Feature 005 | `docs/feature/v0_3/feature_v0_3_005_chat_workspace.md` | 展示会话、流式回答和引用来源 | ready |

## 4. Feature / Task / Status 映射

下列 Task 和 Status 路径为 v0.3 推荐拆分。Task 编号按 `docs/task/v0_3` 版本目录从 001 重新计数。

| Feature | Task | Task 文档 | Status 文档 | 状态 |
| --- | --- | --- | --- | --- |
| Feature 001 | Task 001 | `docs/task/v0_3/task_v0_3_001_conversation_models.md` | `docs/status/v0_3/status_task_v0_3_001_conversation_models.md` | ready |
| Feature 001 | Task 002 | `docs/task/v0_3/task_v0_3_002_conversation_service.md` | `docs/status/v0_3/status_task_v0_3_002_conversation_service.md` | ready |
| Feature 001 | Task 003 | `docs/task/v0_3/task_v0_3_003_conversation_api_contract.md` | `docs/status/v0_3/status_task_v0_3_003_conversation_api_contract.md` | ready |
| Feature 002 | Task 004 | `docs/task/v0_3/task_v0_3_004_ragflow_retrieval_client.md` | `docs/status/v0_3/status_task_v0_3_004_ragflow_retrieval_client.md` | ready |
| Feature 002 | Task 005 | `docs/task/v0_3/task_v0_3_005_retrieval_normalization.md` | `docs/status/v0_3/status_task_v0_3_005_retrieval_normalization.md` | ready |
| Feature 002 | Task 006 | `docs/task/v0_3/task_v0_3_006_retrieval_tests.md` | `docs/status/v0_3/status_task_v0_3_006_retrieval_tests.md` | ready |
| Feature 003 | Task 007 | `docs/task/v0_3/task_v0_3_007_llm_settings_and_protocol.md` | `docs/status/v0_3/status_task_v0_3_007_llm_settings_and_protocol.md` | ready |
| Feature 003 | Task 008 | `docs/task/v0_3/task_v0_3_008_answer_orchestration_service.md` | `docs/status/v0_3/status_task_v0_3_008_answer_orchestration_service.md` | ready |
| Feature 003 | Task 009 | `docs/task/v0_3/task_v0_3_009_answer_generation_tests.md` | `docs/status/v0_3/status_task_v0_3_009_answer_generation_tests.md` | ready |
| Feature 004 | Task 010 | `docs/task/v0_3/task_v0_3_010_sse_event_contract.md` | `docs/status/v0_3/status_task_v0_3_010_sse_event_contract.md` | ready |
| Feature 004 | Task 011 | `docs/task/v0_3/task_v0_3_011_chat_stream_api.md` | `docs/status/v0_3/status_task_v0_3_011_chat_stream_api.md` | ready |
| Feature 004 | Task 012 | `docs/task/v0_3/task_v0_3_012_chat_api_tests.md` | `docs/status/v0_3/status_task_v0_3_012_chat_api_tests.md` | ready |
| Feature 005 | Task 013 | `docs/task/v0_3/task_v0_3_013_web_chat_api_client.md` | `docs/status/v0_3/status_task_v0_3_013_web_chat_api_client.md` | ready |
| Feature 005 | Task 014 | `docs/task/v0_3/task_v0_3_014_web_chat_workspace.md` | `docs/status/v0_3/status_task_v0_3_014_web_chat_workspace.md` | ready |
| Feature 005 | Task 015 | `docs/task/v0_3/task_v0_3_015_web_chat_states_tests.md` | `docs/status/v0_3/status_task_v0_3_015_web_chat_states_tests.md` | ready |
| Feature 005 | Task 016 | `docs/task/v0_3/task_v0_3_016_v0_3_acceptance.md` | `docs/status/v0_3/status_task_v0_3_016_v0_3_acceptance.md` | ready |

## 5. 推荐执行顺序

1. Task 001：新增会话、消息和引用模型及迁移。
2. Task 002：实现会话创建、消息追加、状态更新和历史查询服务。
3. Task 003：提供会话创建、列表和历史消息 API。
4. Task 004：扩展 RAGFlow 检索客户端协议和模型。
5. Task 005：实现检索命中到上下文和引用的归一化服务。
6. Task 006：使用假客户端覆盖成功、空结果和错误场景。
7. Task 007：定义 LLM 配置、协议、事件和错误边界。
8. Task 008：实现检索、prompt、模型流和消息持久化编排。
9. Task 009：使用假检索和假 LLM 覆盖回答编排测试。
10. Task 010：定义问答请求和 SSE 事件契约。
11. Task 011：实现流式问答 API 和事件转换。
12. Task 012：覆盖 SSE 成功、错误和持久化状态测试。
13. Task 013：增加 Web 会话、消息和 SSE API 客户端。
14. Task 014：实现会话列表、历史消息、流式回答和引用展示。
15. Task 015：覆盖前端状态、错误处理和构建验证。
16. Task 016：完成 v0.3 文档、测试和验收收口。

## 6. 跨 Feature 依赖

```text
Feature 001 会话持久化模型
  -> Feature 003 回答生成编排
  -> Feature 004 SSE 问答 API
  -> Feature 005 问答工作台

Feature 002 检索适配与引用归一化
  -> Feature 003 回答生成编排
```

- Feature 001 是 Feature 003、Feature 004 和 Feature 005 的持久化基础。
- Feature 002 可在 Feature 001 之后或并行评审，但回答编排落库引用依赖两者都稳定。
- Feature 003 必须等待 LLM 协议和检索归一化完成后再进入 API 流式契约。
- Feature 004 的事件字段稳定后，Feature 005 才能固化前端流式消费逻辑。
- Task 016 只有在 Task 001-015 均完成并生成 status 后才能执行。

## 7. 当前完成情况

| 类型 | 总数 | 已完成 | 未完成 | 阻塞 |
| --- | --- | --- | --- | --- |
| Feature | 5 | 0 | 5 | 0 |
| Task | 16 | 0 | 16 | 0 |
| Status | 16 | 0 | 16 | 0 |

## 8. 状态说明

- v0.3 baseline 当前仍为 `draft`，本 mapping 和 feature / task 文档已按 baseline 范围拆解为 `ready`。
- 所有任务默认使用 mock、假客户端或假模型隔离真实 RAGFlow 和 LLM 服务。
- 不自动创建分支、合并到 `dev`、创建 release 或发布版本。
- 如果执行期间发现 v0.2 入库能力未满足问答前置条件，应在对应 task status 中记录阻塞或调整建议。
