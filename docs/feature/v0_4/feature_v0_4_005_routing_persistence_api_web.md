# Feature 005：路由快照、API 与 Web

## 1. 文档信息

- 版本：v0.4
- Feature 编号：005
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 推荐分支：`feature/v0.4_routing_persistence_api_web`

## 2. 功能目标

持久化完整 RoutingSnapshot，打通 API、Worker 和 Web 的分类结果、路由覆盖、重试复用与审计展示。

## 3. 功能范围

- ParseJob 路由快照数据结构与迁移。
- 创建任务时三种覆盖请求和 4xx 校验。
- Worker 使用冻结路由执行，普通重试不重新分类。
- Web 展示分类、Parser/Profile、来源、覆盖模式和警告。

## 4. 非目标范围

- 不在浏览器存储 LLM 或外部服务凭据。
- 不自动重新分类历史任务。
- 不修改入库和问答公共协议。

## 5. 设计方案

API 在入队前校验覆盖请求；Worker 加载快照执行。快照记录注册表、规则、适配器、Prompt、配置和选中实现版本。重新分类是显式新操作，不复用普通重试语义。

## 6. 涉及模块

- `apps/api/src/docflow_api/db/`
- `apps/api/src/docflow_api/routes/` 与 `services/`
- `apps/worker/src/docflow_worker/tasks/`
- `apps/web/src/`

## 7. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| 017 | `docs/task/v0_4/task_v0_4_017_routing_snapshot_persistence.md` | 快照持久化 | draft |
| 018 | `docs/task/v0_4/task_v0_4_018_parse_job_override_api.md` | 覆盖 API | draft |
| 019 | `docs/task/v0_4/task_v0_4_019_worker_routing_retry.md` | Worker 与重试 | draft |
| 020 | `docs/task/v0_4/task_v0_4_020_web_routing_controls.md` | Web 控制展示 | draft |

## 8. 依赖关系

- 前置：Feature 001–004。
- 后续：Feature 006、007。

## 9. 验收标准

- 快照可查询且普通重试复用原决策。
- 非法覆盖不创建 ParseJob。
- Web 能区分自动分类与用户覆盖。

## 10. 风险

- 快照字段较多；必须保存版本或无敏感指纹，不保存配置密钥和完整 Prompt。
