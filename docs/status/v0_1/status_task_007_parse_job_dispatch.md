# Status：Task 007 parse_job_dispatch

## 1. 文档信息

- 版本：v0.1
- Task 编号：007
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_002_async_parse_jobs.md`
- 关联 task：`docs/task/v0_1/task_007_parse_job_dispatch.md`
- 执行分支：`feature/v0.1_async_parse_jobs`
- 生成时间：2026-06-16

## 2. 执行摘要

新增 API 服务层解析任务创建与投递函数，提交 `ParseJob` 后再调用可注入的投递函数，投递失败时记录失败状态。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/api/src/docflow_api/services/` | 解析任务创建、投递和异常类型 |
| 新增 | `tests/test_parse_job_dispatch.py` | 覆盖提交后投递、投递失败补偿和缺失版本 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\\.venv\\Scripts\\python -m pytest tests/test_parse_job_dispatch.py` | 通过 | 3 passed |
| `.\\.venv\\Scripts\\python -m ruff check apps/api/src/docflow_api apps/worker/src/docflow_worker tests/test_parse_job_dispatch.py` | 通过 | All checks passed |
| `.\\.venv\\Scripts\\python -m pytest` | 通过 | 133 passed, 1 warning |
| `.\\.venv\\Scripts\\python -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 服务层可创建 `ParseJob` | 是 | 测试覆盖持久化记录 |
| 投递只传任务 ID | 是 | 投递函数只接收 `job.id` |
| 数据库提交在投递前 | 是 | 测试在投递回调后查询持久化记录 |
| 投递失败明确记录 | 是 | 失败时 job 标记为 `failed` 并保存错误 |
| 测试不依赖实时 Redis | 是 | 使用替身 enqueue 函数 |
| 不新增 HTTP 路由 | 是 | 未修改路由模块 |

## 6. 遗留问题

- 暂无已知遗留问题。

## 7. 风险与影响

投递失败当前直接将任务标记为失败，后续可在更高层增加人工或后台补偿入口。

## 8. 后续建议

继续执行幂等和显式重试，稳定重复请求与失败重试行为。

## 9. 分支状态

- 当前分支：`feature/v0.1_async_parse_jobs`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
