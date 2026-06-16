# Task 008：解析任务幂等与受控重试

## 1. 文档信息

- 版本：v0.1
- Task 编号：008
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_002_async_parse_jobs.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置依赖：Task 007 解析任务创建与投递
- 预期 status：`docs/status/v0_1/status_task_008_parse_job_retry_idempotency.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认 Task 007 已完成并生成对应 status；
2. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
3. 切换到 `feature/v0.1_async_parse_jobs`；
4. 在该 feature 分支上完成本 task；
5. 完成后停留在该 feature 分支；
6. 不自动合并回 `dev`；
7. 不删除任何分支。

## 3. 任务目标

实现同一文档版本的解析任务幂等保护、活动任务占用检查和失败任务显式重试能力，避免重复投递和无限自动重试。

## 4. 背景说明

Celery 具有至少一次投递语义，业务层必须保证重复请求或重复投递不会产生多个未受控活动任务。失败重试应由显式服务入口控制，并保留可审计记录。

## 5. 修改范围

允许修改：

- `apps/api/src/docflow_api/services/`
- `apps/worker/src/docflow_worker/`
- `apps/api/src/docflow_api/db/`（仅限必要查询辅助，不改模型结构）
- `packages/shared/src/docflow_shared/`（仅限必要状态常量）
- `tests/`
- `docs/status/v0_1/status_task_008_parse_job_retry_idempotency.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- API HTTP 路由；
- 数据库模型字段和 Alembic 迁移；
- DOCX 解析流水线内部实现；
- Web 前端；
- RAGFlow 客户端网络行为；
- 自动无限重试或后台扫描恢复机制。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Task 007 status 和本 task。
2. 明确定义活动状态集合和可重试状态集合。
3. 在任务创建服务中检查同一 `document_version_id` 是否已有活动任务。
4. 重复请求命中活动任务时返回已有任务或明确拒绝，行为需在测试中固定。
5. 新增显式重试服务，只允许失败任务重试。
6. 重试时创建可审计的新任务或复用原任务，选择必须在 status 中记录。
7. 覆盖重复创建、重复投递、失败重试和非失败重试拒绝测试。
8. 运行本 task 要求的验证命令。
9. 生成对应 status 文档。

## 8. 验收标准

- 同一文档版本不会出现多个未受控活动任务。
- 重复创建请求的行为稳定且有测试覆盖。
- 失败任务可被显式重试。
- 非失败任务不能被重试。
- 不引入无限自动重试或后台恢复任务。
- 测试不依赖实时 Redis、RAGFlow、LLM 或外部数据库服务。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_parse_job_retry_idempotency.py`
- `python -m ruff check apps/api/src/docflow_api apps/worker/src/docflow_worker packages/shared/src/docflow_shared tests/test_parse_job_retry_idempotency.py`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 解析任务幂等保护逻辑。
- 显式重试服务。
- 幂等与重试测试。
- `docs/status/v0_1/status_task_008_parse_job_retry_idempotency.md`。

## 11. 注意事项

- 不在本 task 中实现 HTTP API。
- 不新增后台扫描或无限重试。
- 不改变 Feature 001 已稳定的模型结构，除非另行确认迁移任务。
