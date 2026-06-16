# Status：Task 006 parse_job_worker

## 1. 文档信息

- 版本：v0.1
- Task 编号：006
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_002_async_parse_jobs.md`
- 关联 task：`docs/task/v0_1/task_006_parse_job_worker.md`
- 执行分支：`feature/v0.1_async_parse_jobs`
- 生成时间：2026-06-16

## 2. 执行摘要

新增 Worker 解析任务函数和 Celery task，基于 `parse_job_id` 加载数据库记录、解析受控存储文件、登记产物并更新成功或失败状态。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `apps/worker/src/docflow_worker/celery_app.py` | 自动发现 Worker tasks |
| 新增 | `apps/worker/src/docflow_worker/tasks/` | `process_parse_job` 和 Celery task |
| 新增 | `tests/test_parse_job_worker.py` | 覆盖成功解析、产物登记和失败脱敏 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\\.venv\\Scripts\\python -m pytest tests/test_parse_job_worker.py` | 通过 | 2 passed |
| `.\\.venv\\Scripts\\python -m ruff check apps/worker/src/docflow_worker apps/api/src/docflow_api packages/storage/src tests/test_parse_job_worker.py` | 通过 | All checks passed |
| `.\\.venv\\Scripts\\python -m pytest` | 通过 | 133 passed, 1 warning |
| `.\\.venv\\Scripts\\python -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 仅凭 `parse_job_id` 执行 | 是 | Worker 函数重新加载数据库记录 |
| 成功路径登记产物并标记 parsed | 是 | 测试覆盖 Markdown 和 JSON 产物 |
| 失败路径标记 failed 并脱敏错误 | 是 | 测试确认错误中不包含临时存储根目录 |
| 不依赖实时 Redis | 是 | 测试直接调用函数并注入 session/parser |
| 不新增 HTTP 路由 | 是 | 未修改路由模块 |

## 6. 遗留问题

- 暂无已知遗留问题。

## 7. 风险与影响

Worker 目前提供阶段级进度；解析内部细粒度进度仍不在 v0.1 本任务范围内。

## 8. 后续建议

继续执行任务创建与投递服务，确保 API 服务层只投递任务 ID。

## 9. 分支状态

- 当前分支：`feature/v0.1_async_parse_jobs`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
