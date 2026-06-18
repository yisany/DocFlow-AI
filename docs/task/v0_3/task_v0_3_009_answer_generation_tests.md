# Task 009：回答生成测试收口

## 1. 文档信息

- 版本：v0.3
- Task 编号：009
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_003_answer_generation.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 预期 status：`docs/status/v0_3/status_task_v0_3_009_answer_generation_tests.md`

## 2. 分支要求

创建或切换到 `feature/v0.3_answer_generation`，完成后停留在该分支；不自动合并、发布或删除分支。

## 3. 任务目标

使用假检索和假 LLM 完整覆盖回答编排的成功、空检索、检索失败、模型失败和持久化状态。

## 4. 背景说明

回答生成是 v0.3 的核心业务过程，必须在进入 SSE API 前确认事件顺序和落库状态稳定。

## 5. 修改范围

- `tests/test_answer_generation.py`
- 必要的测试 fixture、假检索服务和假 LLM
- 当前 feature 范围内的小修复

## 6. 不允许修改范围

- 不接入真实模型或真实 RAGFlow。
- 不实现 HTTP SSE。
- 不做无关重构。

## 7. 实施步骤

1. 确认 Task 008 已完成。
2. 梳理回答编排关键路径和失败路径。
3. 增加事件顺序、消息状态、引用保存和错误摘要断言。
4. 修复当前 feature 暴露的问题。
5. 运行回答生成相关测试。
6. 生成对应 status 文档。

## 8. 验收标准

- 成功路径事件顺序稳定。
- 失败路径均有持久化状态。
- 测试不访问真实网络服务。
- status 记录测试命令和结果。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_answer_generation.py`

## 10. 交付物

- 回答生成测试。
- 必要的小范围修复。
- `docs/status/v0_3/status_task_v0_3_009_answer_generation_tests.md`。

## 11. 注意事项

- 不要为了测试通过而弱化错误状态语义。
- 测试断言不应包含真实密钥或外部响应全文。
