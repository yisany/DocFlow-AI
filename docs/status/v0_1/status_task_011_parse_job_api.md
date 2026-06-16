# Status：Task 011 parse_job_api

## 1. 文档信息

- 版本：v0.1
- Task 编号：011
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_003_document_management_api.md`
- 关联 task：`docs/task/v0_1/task_011_parse_job_api.md`
- 执行分支：`feature/v0.1_document_management_api`
- 生成时间：2026-06-16

## 2. 执行摘要

实现解析任务创建、状态查询和失败任务重试 API，复用 Feature 002 服务层并通过依赖覆盖隔离真实 Celery/Redis。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/api/src/docflow_api/dependencies.py` | 可覆盖的 settings 和任务投递依赖 |
| 新增 | `apps/api/src/docflow_api/routes/documents.py` | 解析创建、查询和重试路由 |
| 新增 | `tests/test_parse_job_api.py` | 创建、查询和不可重试测试 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\\.venv\\Scripts\\python -m pytest tests/test_parse_job_api.py` | 通过 | 3 passed |
| `.\\.venv\\Scripts\\python -m ruff check apps/api/src/docflow_api tests/test_parse_job_api.py` | 通过 | All checks passed |
| `.\\.venv\\Scripts\\python -m pytest` | 通过 | 147 passed, 1 warning |
| `.\\.venv\\Scripts\\python -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 创建任务不阻塞解析 | 是 | 仅创建 job 并调用 enqueue |
| 查询展示状态进度 | 是 | 返回 `status` 和 `progress_percent` |
| 行为复用 Feature 002 | 是 | 使用 `create_parse_job` / `retry_parse_job` |
| 不存在/不可重试有明确响应 | 是 | 测试覆盖不可重试 409 |
| 不依赖真实 Redis | 是 | 测试覆盖替身 enqueue |

## 6. 遗留问题

- 暂无已知遗留问题。

## 7. 风险与影响

HTTP 层当前没有认证和租户隔离，符合 v0.1 非目标范围。

## 8. 后续建议

Web 轮询应使用 `GET /api/parse-jobs/{id}`。

## 9. 分支状态

- 当前分支：`feature/v0.1_document_management_api`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
