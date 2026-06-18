# Feature 003：回答生成编排

## 1. 文档信息

- 版本：v0.3
- Feature 编号：003
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 推荐分支：`feature/v0.3_answer_generation`

## 2. 功能目标

编排用户问题、会话历史、检索上下文和 LLM 适配层，生成可流式消费、可持久化并携带引用证据的助手回答。

## 3. 背景与问题

系统需要将检索结果变成回答，但不能让 HTTP 路由直接拼 prompt、调用模型或写消息状态。回答生成应独立成服务层，便于测试检索失败、模型失败、空上下文和历史裁剪等场景。

## 4. 功能范围

- 定义 LLM 服务端配置、协议和错误类型。
- 实现回答编排服务，组合会话历史、检索上下文和引用。
- 支持流式 token / delta 形式的生成结果。
- 保存用户消息、助手消息状态、错误摘要和最终回答。
- 提供基础上下文裁剪策略，避免首版无限追加历史。
- 使用假 LLM 和假检索服务覆盖编排测试。

## 5. 非目标范围

- 不实现模型训练、微调或自建推理平台。
- 不引入复杂多智能体、工具调用或工作流引擎。
- 不实现 SSE HTTP 契约细节。
- 不做回答质量评测体系。
- 不在前端暴露模型配置或密钥。

## 6. 设计方案

回答生成作为 API 服务层能力，依赖会话持久化服务、检索适配服务和可替换 LLM 协议。服务输出内部事件流，后续 SSE API 只负责把内部事件映射为 HTTP 流式事件。

建议数据流：

```text
question
  -> persist user message
  -> retrieve context
  -> build prompt messages
  -> stream LLM deltas
  -> persist assistant result and citations
```

模型配置通过服务端环境变量读取，测试中必须使用替身，不访问真实模型服务。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| `apps/api/src/docflow_api/config.py` | 修改 | 增加无敏感默认值的 LLM 配置读取 |
| `apps/api/src/docflow_api/services/` | 新增或修改 | 增加回答编排、prompt 构造和事件流服务 |
| `apps/api/src/docflow_api/db/models.py` | 修改 | 如需补充消息状态或错误字段 |
| `.env.example` | 修改 | 补充服务端 LLM 配置变量名 |
| `tests/` | 新增或修改 | 覆盖编排成功、失败和持久化结果 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 007 | `docs/task/v0_3/task_v0_3_007_llm_settings_and_protocol.md` | 定义 LLM 配置、协议、事件和错误边界 | ready |
| Task 008 | `docs/task/v0_3/task_v0_3_008_answer_orchestration_service.md` | 实现检索、prompt、模型流和消息持久化编排 | ready |
| Task 009 | `docs/task/v0_3/task_v0_3_009_answer_generation_tests.md` | 使用假检索和假 LLM 覆盖回答编排测试 | ready |

## 9. 依赖关系

- 前置 Feature：Feature 001 的会话持久化、Feature 002 的检索适配。
- 后续 Feature：Feature 004、Feature 005。
- 阻塞条件：没有可替换 LLM 协议前，不应把真实模型 SDK 直接写入路由。

## 10. 验收标准

- 回答编排可在测试中通过假检索和假 LLM 完成。
- 用户消息和助手最终消息可持久化。
- 检索失败、模型失败和空上下文有明确状态和错误摘要。
- 生成结果可用内部事件流消费，为 SSE API 提供输入。
- 模型密钥只存在于服务端配置，不进入 Web 或日志。

## 11. 风险与限制

- 不同模型的流式协议差异较大，首版协议应保持供应商无关。
- 上下文裁剪策略会影响回答质量，v0.3 只做基础长度限制。
- 模型输出不可完全控制，后续需要评测和提示词迭代。

## 12. 后续建议

完成后进入 Feature 004，将内部回答事件映射为稳定的 SSE HTTP 契约。
