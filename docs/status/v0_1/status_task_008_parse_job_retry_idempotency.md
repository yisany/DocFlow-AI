# Status：Task 008 parse_job_retry_idempotency

## 1. 文档信息

- 版本：v0.1
- Task 编号：008
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_002_async_parse_jobs.md`
- 关联 task：`docs/task/v0_1/task_008_parse_job_retry_idempotency.md`
- 执行分支：`feature/v0.1_async_parse_jobs`
- 生成时间：2026-06-16

## 2. 执行摘要

在解析任务服务层增加活动任务幂等保护和失败任务显式重试；重复创建命中活动任务时复用已有任务，失败重试创建新任务，若已有活动重试任务则复用。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `apps/api/src/docflow_api/services/parse_jobs.py` | 增加活动状态、可重试状态、重复创建和重试逻辑 |
| 新增 | `tests/test_parse_job_retry_idempotency.py` | 覆盖重复创建、失败重试、非失败拒绝和活动重试复用 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\\.venv\\Scripts\\python -m pytest tests/test_parse_job_retry_idempotency.py` | 通过 | 4 passed |
| `.\\.venv\\Scripts\\python -m ruff check apps/api/src/docflow_api apps/worker/src/docflow_worker packages/shared/src/docflow_shared tests/test_parse_job_retry_idempotency.py` | 通过 | All checks passed |
| `.\\.venv\\Scripts\\python -m pytest` | 通过 | 133 passed, 1 warning |
| `.\\.venv\\Scripts\\python -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 同一版本无多个未受控活动任务 | 是 | 活动状态命中时返回已有任务 |
| 重复创建行为稳定 | 是 | 测试固定为复用活动任务且不再次投递 |
| 失败任务可显式重试 | 是 | 重试失败任务会创建新 job 并投递 |
| 非失败任务不能重试 | 是 | `parsing` 任务重试被拒绝 |
| 不引入无限自动重试 | 是 | 仅提供显式服务函数 |
| 测试不依赖外部服务 | 是 | 使用内存 SQLite 和替身 enqueue |

## 6. 遗留问题

- 暂无已知遗留问题。

## 7. 风险与影响

重试策略选择为“失败任务创建新任务；如果该版本已有活动任务则复用活动任务”，便于保留原失败记录。

## 8. 后续建议

Feature 003 实现 HTTP API 时，应复用这些服务函数并将异常映射为统一错误响应。

## 9. 分支状态

- 当前分支：`feature/v0.1_async_parse_jobs`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
