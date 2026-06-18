# Task 008：回答编排服务

## 1. 文档信息

- 版本：v0.3
- Task 编号：008
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_003_answer_generation.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 预期 status：`docs/status/v0_3/status_task_v0_3_008_answer_orchestration_service.md`

## 2. 分支要求

创建或切换到 `feature/v0.3_answer_generation`，完成后停留在该分支；不自动合并、发布或删除分支。

## 3. 任务目标

实现回答编排服务，串联会话持久化、检索上下文、prompt 构造、LLM 流式输出和最终消息保存。

## 4. 背景说明

SSE API 需要消费业务事件流，而不是直接操作检索和模型细节。本任务生成内部事件流，不定义 HTTP SSE 格式。

## 5. 修改范围

- `apps/api/src/docflow_api/services/`
- `apps/api/src/docflow_api/schemas/` 或内部 DTO
- `tests/` 中回答编排测试

## 6. 不允许修改范围

- 不新增 HTTP 路由。
- 不实现 Web。
- 不调用真实 RAGFlow 或真实 LLM。
- 不改变会话 API 契约。

## 7. 实施步骤

1. 确认 Task 001、002、005、007 已完成。
2. 定义内部回答事件：开始、增量、引用、完成、错误。
3. 实现 prompt 构造和基础上下文裁剪。
4. 串联假检索和假 LLM，保存用户消息、助手消息、引用和状态。
5. 处理检索失败、模型失败和空上下文。
6. 生成对应 status 文档。

## 8. 验收标准

- 服务输出可迭代的内部事件流。
- 成功回答会保存用户消息、助手消息和引用。
- 失败回答会保存失败状态和错误摘要。
- 上下文裁剪策略有测试覆盖。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_answer_generation.py`
- `python -m pytest tests/test_conversation_service.py`

## 10. 交付物

- 回答编排服务。
- 编排测试。
- `docs/status/v0_3/status_task_v0_3_008_answer_orchestration_service.md`。

## 11. 注意事项

- 不要让异常绕过消息状态更新。
- Prompt 内容不得包含密钥或过量外部原始响应。
