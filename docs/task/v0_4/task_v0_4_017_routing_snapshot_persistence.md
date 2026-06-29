# Task 017：RoutingSnapshot 持久化

## 1. 文档信息
- 版本：v0.4
- Task 编号：017
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_005_routing_persistence_api_web.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_017_routing_snapshot_persistence.md`

## 2. 分支要求
使用 `feature/v0.4_routing_persistence_api_web`。

## 3. 任务目标
为 ParseJob 持久化完整 RoutingSnapshot，并提供可查询、可迁移的数据边界。

## 4. 修改范围
- `apps/api/src/docflow_api/db/models.py`
- `migrations/versions/`
- API schemas/services
- 数据库与迁移测试

## 5. 不允许修改范围
- 不保存 sampled_text、密钥、完整 Prompt 或完整配置。
- 不自动重算历史任务路由。

## 6. 实施步骤
1. 选择受控 JSON/字段组合并定义 schema 版本。
2. 增加 Alembic 迁移和向前升级测试。
3. 保存分类、决策和各组件版本。
4. 提供序列化/读取服务。
5. 测试空 LLM 字段和配置指纹脱敏。

## 7. 验收标准
- 快照完整、可查询且不含敏感信息。
- SQLite 迁移可从当前版本升级。
- 普通重试可读取原快照。

## 8. 测试要求
- `python -m pytest tests/test_migrations.py tests/test_database_models.py`
- 新增 RoutingSnapshot 持久化测试
- `python -m ruff check apps/api/src tests`

## 9. 交付物
模型、迁移、服务、测试和 status。
