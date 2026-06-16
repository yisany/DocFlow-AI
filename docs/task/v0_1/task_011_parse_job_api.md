# Task 011：解析任务 API

## 1. 文档信息

- 版本：v0.1
- Task 编号：011
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_003_document_management_api.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置依赖：Task 010 文档查询 API
- 预期 status：`docs/status/v0_1/status_task_011_parse_job_api.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认 Task 010 已完成并生成对应 status；
2. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
3. 切换到 `feature/v0.1_document_management_api`；
4. 在该 feature 分支上完成本 task；
5. 完成后停留在该 feature 分支；
6. 不自动合并回 `dev`；
7. 不删除任何分支。

## 3. 任务目标

实现显式解析任务创建、任务状态查询和失败任务重试 API，使请求快速返回任务记录，不同步等待解析完成。

## 4. 背景说明

Feature 002 已提供解析任务服务层和 Worker 任务。Feature 003 需要将其封装为 HTTP 契约，并使用可替换投递函数在测试中隔离 Redis。

## 5. 修改范围

允许修改：

- `apps/api/src/docflow_api/routes/`
- `apps/api/src/docflow_api/schemas/`
- `apps/api/src/docflow_api/services/`
- `tests/`
- `docs/status/v0_1/status_task_011_parse_job_api.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- Worker 解析核心流程；
- 数据库模型字段和 Alembic 迁移；
- 文档上传契约；
- Web 前端；
- RAGFlow 客户端网络行为。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Task 010 status 和本 task。
2. 实现 `POST /api/documents/{id}/parse`，选择文档最新版本创建解析任务。
3. 实现 `GET /api/parse-jobs/{id}`，返回状态、进度和安全错误原因。
4. 实现失败任务显式重试接口，复用 Feature 002 的重试服务。
5. 对不存在、状态冲突、不可重试等场景返回明确错误。
6. 使用替身任务投递测试成功、冲突、失败补偿和重试。
7. 运行本 task 要求的验证命令。
8. 生成对应 status 文档。

## 8. 验收标准

- 创建解析任务接口不阻塞等待解析结果。
- 任务查询可展示状态、进度和安全失败原因。
- 重复创建和重试行为与 Feature 002 服务层一致。
- 不存在和不可重试场景有明确状态码。
- 测试不依赖实时 Redis、Worker 或外部网络。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_parse_job_api.py`
- `python -m ruff check apps/api/src/docflow_api tests/test_parse_job_api.py`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 解析创建、查询和重试路由。
- 解析任务响应 schema。
- API 测试。
- `docs/status/v0_1/status_task_011_parse_job_api.md`。

## 11. 注意事项

- 不在 HTTP 请求内直接执行解析。
- 不依赖真实 Redis。
- 不暴露内部异常堆栈。
