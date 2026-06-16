# Task 013：统一 API 错误与 OpenAPI

## 1. 文档信息

- 版本：v0.1
- Task 编号：013
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_003_document_management_api.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置依赖：Task 012 解析产物 API
- 预期 status：`docs/status/v0_1/status_task_013_api_errors_and_openapi.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认 Task 012 已完成并生成对应 status；
2. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
3. 切换到 `feature/v0.1_document_management_api`；
4. 在该 feature 分支上完成本 task；
5. 完成后停留在该 feature 分支；
6. 不自动合并回 `dev`；
7. 不删除任何分支。

## 3. 任务目标

统一 Feature 003 新增 API 的错误响应结构、状态码语义和 OpenAPI 描述，确保 Web 可稳定消费错误与分页模型。

## 4. 背景说明

上传、查询、解析和产物接口会产生多类错误。需要统一错误结构，避免浏览器端解析内部异常文本或依赖不稳定响应。

## 5. 修改范围

允许修改：

- `apps/api/src/docflow_api/main.py`
- `apps/api/src/docflow_api/routes/`
- `apps/api/src/docflow_api/schemas/`
- `apps/api/src/docflow_api/services/`
- `tests/`
- `docs/status/v0_1/status_task_013_api_errors_and_openapi.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- Worker 解析逻辑；
- 数据库模型字段和 Alembic 迁移；
- Web 前端；
- RAGFlow 客户端网络行为；
- 已经通过测试固定的成功响应字段，除非为统一契约必须调整并同步测试。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Task 012 status 和本 task。
2. 定义统一错误响应 schema，包含稳定错误码和安全消息。
3. 为新增 API 路由统一异常转换，不返回堆栈或服务器路径。
4. 确认分页、上传、任务和产物 schema 出现在 OpenAPI。
5. 补充测试覆盖典型错误结构和 OpenAPI 路由存在性。
6. 运行本 task 要求的验证命令。
7. 生成对应 status 文档。

## 8. 验收标准

- Feature 003 首版路由都出现在 OpenAPI 中。
- 常见错误返回统一结构和稳定错误码。
- 不向客户端返回服务器绝对路径、堆栈或内部异常对象。
- 分页结构、任务结构和产物结构可被 OpenAPI 描述。
- API 测试不依赖真实 Redis、Worker 或外部网络。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_api_errors_and_openapi.py`
- `python -m ruff check apps/api/src/docflow_api tests/test_api_errors_and_openapi.py`
- `python -m pytest`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 统一错误 schema 和异常转换。
- OpenAPI 描述补充。
- 错误与 OpenAPI 测试。
- `docs/status/v0_1/status_task_013_api_errors_and_openapi.md`。

## 11. 注意事项

- 不引入认证、权限或多租户。
- 不返回内部路径和堆栈。
- 不扩大到 Feature 004 的前端实现。
