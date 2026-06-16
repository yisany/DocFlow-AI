# Task 006：Worker 解析与产物登记

## 1. 文档信息

- 版本：v0.1
- Task 编号：006
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_002_async_parse_jobs.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置依赖：Task 005 解析器注册机制
- 预期 status：`docs/status/v0_1/status_task_006_parse_job_worker.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认 Task 005 已完成并生成对应 status；
2. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
3. 切换到 `feature/v0.1_async_parse_jobs`；
4. 在该 feature 分支上完成本 task；
5. 完成后停留在该 feature 分支；
6. 不自动合并回 `dev`；
7. 不删除任何分支。

## 3. 任务目标

实现 Worker 基于 `parse_job_id` 加载任务、解析输入文件、登记标准产物，并完成成功或失败状态流转。

## 4. 背景说明

Worker 必须只接收稳定任务 ID，重新从数据库加载任务和文档版本，并通过存储适配器解析受控文件路径，避免在队列消息中传递绝对路径或大型对象。

## 5. 修改范围

允许修改：

- `apps/worker/src/docflow_worker/celery_app.py`
- `apps/worker/src/docflow_worker/tasks/`
- `apps/worker/src/docflow_worker/parsers/`
- `apps/api/src/docflow_api/db/`（仅限必要查询辅助，不改模型结构）
- `packages/storage/`
- `tests/`
- `docs/status/v0_1/status_task_006_parse_job_worker.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- API HTTP 路由；
- 数据库模型字段和 Alembic 迁移；
- 任务创建与投递服务；
- 幂等重试策略；
- DOCX 解析流水线内部实现；
- RAGFlow 客户端网络行为。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Task 005 status 和本 task。
2. 检查 `ParseJob`、`DocumentVersion`、`ParseArtifact` 模型和本地存储接口。
3. 新增 Worker 解析任务逻辑，基于任务 ID 加载记录。
4. 将任务从 `uploaded` 更新为 `parsing`，成功后更新为 `parsed`。
5. 解析失败时更新为 `failed` 并保存脱敏错误原因。
6. 将解析产物写入受控存储位置并登记 `ParseArtifact` 记录。
7. 使用同步调用、替身 parser 或 Celery eager 模式测试成功和失败路径。
8. 运行本 task 要求的验证命令。
9. 生成对应 status 文档。

## 8. 验收标准

- Worker 仅凭 `parse_job_id` 可加载任务并执行。
- 成功路径生成产物记录，并将任务状态更新为 `parsed`。
- 失败路径将任务状态更新为 `failed`，错误原因可展示且不泄露本机敏感路径。
- 测试不依赖实时 Redis、RAGFlow、LLM 或外部数据库服务。
- 不新增 HTTP 路由。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_parse_job_worker.py`
- `python -m ruff check apps/worker/src/docflow_worker apps/api/src/docflow_api packages/storage/src tests/test_parse_job_worker.py`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- Worker 解析任务执行逻辑。
- 产物登记逻辑。
- 成功与失败状态流转测试。
- `docs/status/v0_1/status_task_006_parse_job_worker.md`。

## 11. 注意事项

- 不在本 task 中实现任务创建 API。
- 不实现重试入口。
- 不依赖真实 Redis 运行单元测试。
