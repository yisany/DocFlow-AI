# Task 019：Worker 路由执行与重试

## 1. 文档信息
- 版本：v0.4
- Task 编号：019
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_005_routing_persistence_api_web.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_019_worker_routing_retry.md`

## 2. 分支要求
使用 `feature/v0.4_routing_persistence_api_web`。

## 3. 任务目标
让 Worker 按冻结 RoutingSnapshot 调用 Parser 与 Processor，并确保普通重试不重新分类。

## 4. 修改范围
- `apps/worker/src/docflow_worker/tasks/parse.py`
- Worker Parser/Profile 编排
- `tests/test_parse_job_worker.py` 与重试测试

## 5. 不允许修改范围
- 不在普通重试时静默升级规则或 Profile。
- 不依赖实时 Redis、LLM 或 RAGFlow。

## 6. 实施步骤
1. 加载或首次生成路由快照。
2. 调用选定 Parser 生成 ExtractedDocument。
3. 调用选定 Processor 和 Writer。
4. 映射阶段错误并保留快照。
5. 验证 retry/reclassification 区别。

## 7. 验收标准
- 规则或配置变化不改变普通重试选择。
- Parser/Processor 失败阶段可区分。
- DONE 幂等行为保持。

## 8. 测试要求
- `python -m pytest tests/test_parse_job_worker.py tests/test_parse_job_retry_idempotency.py`
- `python -m ruff check apps/worker/src apps/api/src tests`

## 9. 交付物
Worker 编排、重试逻辑、测试和 status。
