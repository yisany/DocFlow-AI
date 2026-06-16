# Feature 002：异步解析任务

## 1. 文档信息

- 版本：v0.1
- Feature 编号：002
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 推荐分支：`feature/v0.1_async_parse_jobs`

## 2. 功能目标

建立可持久化、可重试且具备基本幂等保障的异步解析流程，使 API 只负责创建任务，Celery Worker 通过统一解析器协议独立完成 DOCX 转换和产物登记。

## 3. 背景与问题

当前 Celery 只完成 Redis broker/backend 初始化，没有业务任务、解析器注册表或状态更新逻辑。直接在 API 中解析会阻塞请求，也无法可靠记录失败原因和任务恢复信息。

## 4. 功能范围

- 建立格式到 `DocumentParser` 的解析器注册机制，首版只注册 DOCX。
- 定义解析任务创建、投递和 Worker 执行流程。
- 实现 `uploaded -> parsing -> parsed | failed` 状态流转。
- 保存阶段级进度、产物清单和结构化失败原因。
- 实现重复投递保护、任务占用检查和受控重试。
- 处理数据库提交与 Celery 投递之间的失败补偿。
- 使用同步调用、Celery eager 模式或替身测试，不依赖实时 Redis。

## 5. 非目标范围

- API 路由和 Web 页面实现。
- 精确到解析器内部步骤的实时百分比进度。
- 分布式锁平台、复杂优先级队列和大规模调度。
- 自动无限重试或无法审计的后台恢复。
- DOCX 以外的格式注册。

## 6. 设计方案

API 或应用服务先在数据库中创建可追踪的 `parse_job`，事务提交后再投递 Celery 任务。Worker 只接收稳定标识符，重新加载文档版本、存储键和任务记录，不传递本地绝对路径或大型对象。

```text
create parse job
  -> commit job record
  -> enqueue job id
  -> worker claims job
  -> parser registry selects DocxParser
  -> parser writes controlled output
  -> artifacts persisted
  -> job marked parsed or failed
```

重试必须复用或明确关联原任务，避免同一版本同时存在多个未受控的活动任务。具体幂等键、重试次数和错误分类在 Task 文档中确定。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| `apps/worker/src/docflow_worker/celery_app.py` | 修改 | 注册任务和必要配置 |
| `apps/worker/src/docflow_worker/tasks/` | 新增 | 解析任务执行逻辑 |
| `apps/worker/src/docflow_worker/parsers/` | 新增 | 解析器注册与解析编排 |
| `apps/api/src/docflow_api/services/` | 新增 | 任务创建与投递服务 |
| `packages/document_parser/` | 复用或小范围修改 | 保持格式无关协议边界 |
| `tests/` | 修改或新增 | 状态流转、幂等、失败和重试测试 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 005 | `docs/task/v0_1/task_005_parser_registry.md` | 建立首版解析器注册机制 | done |
| Task 006 | `docs/task/v0_1/task_006_parse_job_worker.md` | 实现 Worker 解析与产物登记 | done |
| Task 007 | `docs/task/v0_1/task_007_parse_job_dispatch.md` | 实现任务创建、提交后投递和补偿 | done |
| Task 008 | `docs/task/v0_1/task_008_parse_job_retry_idempotency.md` | 实现幂等保护和受控重试 | done |

## 9. 依赖关系

- 前置 Feature：Feature 001。
- 后续 Feature：Feature 003、Feature 004、Feature 005。
- 阻塞条件：`document_versions`、`parse_jobs`、`parse_artifacts` 和存储适配器未完成前，不应实现正式 Worker 流程。

## 10. 验收标准

- API 层可创建任务记录并快速返回，不同步执行 DOCX 解析。
- Worker 可仅凭任务 ID 加载输入，通过 `DocumentParser` 完成转换。
- 成功任务进入 `parsed` 并保存标准产物记录。
- 失败任务进入 `failed` 并保存可展示且不泄露敏感信息的错误原因。
- 同一文档版本不会产生多个未受控的并发活动任务。
- 允许重试的失败可被显式重试，不允许无限自动重试。
- 测试覆盖成功、解析失败、重复投递、投递失败和重试路径，且不依赖实时 Redis。

## 11. 风险与限制

- 数据库提交成功而消息投递失败会形成待补偿任务。
- Worker 异常退出可能留下 `parsing` 状态，需要超时恢复策略。
- Celery 的至少一次投递语义要求业务逻辑本身具备幂等性。

## 12. 后续建议

完成后由 Feature 003 暴露任务创建与查询契约，并由 Feature 004 在 Web 中轮询和展示状态。
