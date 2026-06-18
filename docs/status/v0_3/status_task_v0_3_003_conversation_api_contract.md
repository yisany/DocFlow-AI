# Status：Task 003 conversation_api_contract

## 1. 文档信息

- 版本：v0.3
- Task 编号：003
- 状态：done
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_001_conversation_persistence.md`
- 关联 task：`docs/task/v0_3/task_v0_3_003_conversation_api_contract.md`
- 执行分支：`feature/v0.3_conversation_persistence`
- 生成时间：2026-06-18

## 2. 执行摘要

新增非流式会话 API，提供创建会话、分页查询会话列表、查询会话详情和查询历史消息能力。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/api/src/docflow_api/routes/conversations.py` | 新增 `/api/conversations` 相关路由 |
| 新增 | `apps/api/src/docflow_api/schemas/conversations.py` | 新增会话、消息和引用响应 DTO |
| 修改 | `apps/api/src/docflow_api/schemas/__init__.py` | 导出新增 DTO |
| 修改 | `apps/api/src/docflow_api/main.py` | 注册会话路由 |
| 新增 | `tests/test_conversation_api.py` | 覆盖创建、列表、详情、历史和 404 |
| 修改 | `tests/test_api_errors_and_openapi.py` | 覆盖 OpenAPI 路径 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `python -m pytest tests/test_conversation_api.py` | 失败 | 全局 Python 缺少 `pydantic_settings`，收集阶段失败 |
| `python -m pytest tests/test_api_errors_and_openapi.py` | 失败 | 全局 Python 缺少 `pydantic_settings`，收集阶段失败 |
| `.\.venv\Scripts\python -m pytest tests/test_conversation_api.py` | 通过 | 4 passed，存在现有 TestClient 弃用警告 |
| `.\.venv\Scripts\python -m pytest tests/test_api_errors_and_openapi.py` | 通过 | 2 passed，存在现有 TestClient 弃用警告 |
| `.\.venv\Scripts\python -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 可通过 API 创建会话 | 是 | `POST /api/conversations` 使用默认或请求中的 dataset |
| 可查询会话列表和单个会话消息历史 | 是 | `GET /api/conversations`、详情和 messages 路由已测试 |
| 不存在的会话返回明确 404 或项目既有错误格式 | 是 | 返回 `conversation_not_found` |
| API 响应不包含外部服务凭据 | 是 | 响应仅包含会话、消息、引用和 dataset 标识，不包含 token |

## 6. 遗留问题

- 暂无已知遗留问题。

## 7. 风险与影响

本任务只增加非流式读取/创建 API，不实现发送问题、SSE、检索或模型调用，不改变现有文档和入库 API 响应结构。

## 8. 后续建议

可继续执行 Feature 002 或后续 v0.3 task，基于当前持久化模型接入检索适配和回答编排。

## 9. 分支状态

- 当前分支：`feature/v0.3_conversation_persistence`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
