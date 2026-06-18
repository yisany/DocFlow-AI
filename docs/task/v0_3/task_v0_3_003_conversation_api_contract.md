# Task 003：会话 API 契约

## 1. 文档信息

- 版本：v0.3
- Task 编号：003
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_001_conversation_persistence.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 预期 status：`docs/status/v0_3/status_task_v0_3_003_conversation_api_contract.md`

## 2. 分支要求

创建或切换到 `feature/v0.3_conversation_persistence`，完成后停留在该分支；不自动合并、发布或删除分支。

## 3. 任务目标

提供会话创建、会话列表、单个会话详情和历史消息查询 API。

## 4. 背景说明

Web 问答工作台需要非流式 API 加载会话和历史消息；流式发送问题由后续 Feature 004 处理。

## 5. 修改范围

- `apps/api/src/docflow_api/routes/`
- `apps/api/src/docflow_api/schemas/`
- `apps/api/src/docflow_api/main.py`（仅注册路由）
- `tests/` 中会话 API 测试

## 6. 不允许修改范围

- 不实现 SSE 问答接口。
- 不调用 RAGFlow 或 LLM。
- 不修改 Web 页面。
- 不改变已有文档和入库 API 的响应结构。

## 7. 实施步骤

1. 确认 Task 001 和 Task 002 已完成。
2. 设计会话与消息响应 DTO。
3. 新增会话相关路由并复用服务层。
4. 处理不存在会话、非法请求和空历史。
5. 增加 API 测试和必要 OpenAPI 错误校验。
6. 生成对应 status 文档。

## 8. 验收标准

- 可通过 API 创建会话。
- 可查询会话列表和单个会话消息历史。
- 不存在的会话返回明确 404 或项目既有错误格式。
- API 响应不包含外部服务凭据。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_conversation_api.py`
- `python -m pytest tests/test_api_errors_and_openapi.py`

## 10. 交付物

- 会话 API 路由和 schema。
- API 测试。
- `docs/status/v0_3/status_task_v0_3_003_conversation_api_contract.md`。

## 11. 注意事项

- 新路由统一使用 `/api` 前缀下的现有注册方式。
- 保持错误格式与现有 API 一致。
