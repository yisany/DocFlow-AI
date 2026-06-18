# Task 012：问答 API 测试收口

## 1. 文档信息

- 版本：v0.3
- Task 编号：012
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_004_sse_chat_api.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 预期 status：`docs/status/v0_3/status_task_v0_3_012_chat_api_tests.md`

## 2. 分支要求

创建或切换到 `feature/v0.3_sse_chat_api`，完成后停留在该分支；不自动合并、发布或删除分支。

## 3. 任务目标

补齐问答 API 事件顺序、错误终止、消息持久化和断开处理测试。

## 4. 背景说明

SSE 是前后端协作边界，必须在 Web 接入前用测试锁定事件顺序和状态语义。

## 5. 修改范围

- `tests/test_chat_stream_api.py`
- `tests/api_test_utils.py`（仅必要的 SSE 测试 helper）
- 当前 feature 范围内的小修复

## 6. 不允许修改范围

- 不接入真实外部服务。
- 不实现 Web。
- 不修改已确认的事件字段，除非同步更新 Task 010 status 和相关测试。

## 7. 实施步骤

1. 确认 Task 011 已完成。
2. 增加成功流、检索失败、模型失败、会话不存在和客户端断开测试。
3. 断言消息最终状态和引用持久化结果。
4. 修复当前 feature 暴露的小问题。
5. 运行 API 相关测试。
6. 生成对应 status 文档。

## 8. 验收标准

- SSE 事件顺序被测试覆盖。
- 错误事件和持久化失败状态一致。
- 测试使用替身，不访问真实模型或 RAGFlow。
- status 记录所有验证命令和结果。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_chat_stream_api.py tests/test_answer_generation.py`

## 10. 交付物

- 问答 API 测试。
- 必要的小范围修复。
- `docs/status/v0_3/status_task_v0_3_012_chat_api_tests.md`。

## 11. 注意事项

- SSE 测试 helper 应保持小而局部，避免影响现有 API 测试。
- 不得跳过失败测试后声称完成。
