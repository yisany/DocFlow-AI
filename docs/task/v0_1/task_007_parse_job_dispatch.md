# Task 007：解析任务创建与投递

## 1. 文档信息

- 版本：v0.1
- Task 编号：007
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_002_async_parse_jobs.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置依赖：Task 006 Worker 解析与产物登记
- 预期 status：`docs/status/v0_1/status_task_007_parse_job_dispatch.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认 Task 006 已完成并生成对应 status；
2. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
3. 切换到 `feature/v0.1_async_parse_jobs`；
4. 在该 feature 分支上完成本 task；
5. 完成后停留在该 feature 分支；
6. 不自动合并回 `dev`；
7. 不删除任何分支。

## 3. 任务目标

实现 API 应用服务层的解析任务创建与提交后投递，使调用方可创建 `ParseJob` 并异步投递 Worker，而不在请求路径同步解析 DOCX。

## 4. 背景说明

Feature 002 要求 API 只负责任务编排，不直接执行解析。服务层应先提交数据库任务记录，再投递 Celery，避免未提交记录被 Worker 读取。

## 5. 修改范围

允许修改：

- `apps/api/src/docflow_api/services/`
- `apps/api/src/docflow_api/db/`（仅限必要查询辅助，不改模型结构）
- `apps/worker/src/docflow_worker/`
- `tests/`
- `docs/status/v0_1/status_task_007_parse_job_dispatch.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- API HTTP 路由；
- 数据库模型字段和 Alembic 迁移；
- Worker 解析核心流程；
- 幂等重试策略；
- Web 前端；
- RAGFlow 客户端网络行为。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Task 006 status 和本 task。
2. 检查现有数据库 session、Celery app 和 Worker task 暴露方式。
3. 新增应用服务函数，基于 `document_version_id` 创建 `ParseJob`。
4. 提交数据库事务后投递 Celery 任务，仅传递 `parse_job_id`。
5. 投递失败时记录可补偿状态或错误原因，避免虚假成功。
6. 使用替身 Celery sender 测试成功投递和投递失败路径。
7. 运行本 task 要求的验证命令。
8. 生成对应 status 文档。

## 8. 验收标准

- 服务层可创建 `ParseJob` 并快速返回。
- Celery 投递只传递任务 ID。
- 数据库提交发生在投递前。
- 投递失败被明确记录，不声称任务已成功入队。
- 测试不依赖实时 Redis 或外部服务。
- 不新增 HTTP 路由。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_parse_job_dispatch.py`
- `python -m ruff check apps/api/src/docflow_api apps/worker/src/docflow_worker tests/test_parse_job_dispatch.py`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 解析任务创建与投递服务。
- 投递成功和失败补偿测试。
- `docs/status/v0_1/status_task_007_parse_job_dispatch.md`。

## 11. 注意事项

- 不在本 task 中实现 HTTP API。
- 不直接调用解析器。
- 不实现完整幂等和重试策略。
