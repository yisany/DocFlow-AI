# Task 010：SSE 事件契约

## 1. 文档信息

- 版本：v0.3
- Task 编号：010
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_004_sse_chat_api.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 预期 status：`docs/status/v0_3/status_task_v0_3_010_sse_event_contract.md`

## 2. 分支要求

创建或切换到 `feature/v0.3_sse_chat_api`，完成后停留在该分支；不自动合并、发布或删除分支。

## 3. 任务目标

定义问答请求 DTO、SSE 事件类型、事件 payload 和错误事件语义。

## 4. 背景说明

Web 客户端必须依赖稳定事件字段更新 UI；事件契约应先于 API 实现明确。

## 5. 修改范围

- `apps/api/src/docflow_api/schemas/`
- `apps/api/src/docflow_api/services/`（仅事件转换 helper）
- `tests/` 中事件序列化测试

## 6. 不允许修改范围

- 不实现真实路由。
- 不实现 Web。
- 不改变内部回答编排业务逻辑。

## 7. 实施步骤

1. 确认 Feature 003 内部事件已稳定。
2. 定义 `start`、`delta`、`citation`、`done`、`error` 等事件结构。
3. 定义请求字段和响应错误格式。
4. 增加事件序列化或转换测试。
5. 生成对应 status 文档。

## 8. 验收标准

- 每类事件字段明确且可序列化。
- 事件包含会话和消息定位字段。
- 错误事件能表达失败原因但不泄露敏感信息。
- Web 可按事件类型更新状态。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_sse_event_contract.py`

## 10. 交付物

- SSE 事件 schema 或转换 helper。
- 事件契约测试。
- `docs/status/v0_3/status_task_v0_3_010_sse_event_contract.md`。

## 11. 注意事项

- 事件字段一旦被 Web 使用，后续 task 不应随意改名。
- 保持 JSON payload 简洁，避免输出大段原始外部响应。
