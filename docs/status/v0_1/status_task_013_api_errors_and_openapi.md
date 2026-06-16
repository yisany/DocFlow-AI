# Status：Task 013 api_errors_and_openapi

## 1. 文档信息

- 版本：v0.1
- Task 编号：013
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_003_document_management_api.md`
- 关联 task：`docs/task/v0_1/task_013_api_errors_and_openapi.md`
- 执行分支：`feature/v0.1_document_management_api`
- 生成时间：2026-06-16

## 2. 执行摘要

新增统一 API 错误 envelope 和 OpenAPI 响应模型，确认 Feature 003 首版路由都出现在 OpenAPI 中。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/api/src/docflow_api/errors.py` | 统一错误异常和响应结构 |
| 新增 | `apps/api/src/docflow_api/schemas/documents.py` | 错误、分页、文档、任务和产物 schema |
| 修改 | `apps/api/src/docflow_api/main.py` | 注册文档管理路由 |
| 新增 | `tests/test_api_errors_and_openapi.py` | OpenAPI 路由和错误结构测试 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\\.venv\\Scripts\\python -m pytest tests/test_api_errors_and_openapi.py` | 通过 | 2 passed |
| `.\\.venv\\Scripts\\python -m ruff check apps/api/src/docflow_api tests/test_api_errors_and_openapi.py` | 通过 | All checks passed |
| `.\\.venv\\Scripts\\python -m pytest` | 通过 | 147 passed, 1 warning |
| `.\\.venv\\Scripts\\python -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 首版路由出现在 OpenAPI | 是 | 测试覆盖文档、任务和下载路径 |
| 错误结构稳定 | 是 | `detail.error.code/message` |
| 不返回内部路径或堆栈 | 是 | 错误由 API 层显式构造 |
| Schema 可被 OpenAPI 描述 | 是 | response_model 覆盖主要路由 |
| 不依赖外部服务 | 是 | 测试使用依赖覆盖 |

## 6. 遗留问题

- 暂无已知遗留问题。

## 7. 风险与影响

错误 envelope 当前位于 FastAPI 默认 `detail` 字段内；Web 应按 `detail.error.code/message` 消费。

## 8. 后续建议

Feature 004 接入前端时，应固定这些响应字段并避免依赖未公开字段。

## 9. 分支状态

- 当前分支：`feature/v0.1_document_management_api`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
