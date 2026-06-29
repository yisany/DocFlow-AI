# Task 022：质量报告持久化

## 1. 文档信息
- 版本：v0.4
- Task 编号：022
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_006_parse_quality_control.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_022_quality_report_persistence.md`

## 2. 分支要求
使用 `feature/v0.4_parse_quality_control`。

## 3. 任务目标
持久化 ParseQualityReport 摘要，并在允许写产物时生成标准 JSON 报告。

## 4. 修改范围
- API 数据库模型与迁移
- Worker 质量报告写入
- Artifact 类型/响应（仅必要变更）
- 持久化与迁移测试

## 5. 不允许修改范围
- 不因 quality_level=failed 丢弃已成功生成的报告。
- 不在报告中保存完整敏感正文。

## 6. 实施步骤
1. 设计质量摘要字段/JSON 和 checker_version。
2. 增加迁移与服务序列化。
3. Worker 在决定最终任务状态前写入报告。
4. Writer 被允许时登记 JSON 产物。
5. 测试 failed、artifact failure 和 checker failure。

## 7. 验收标准
- failed 任务仍可查询失败原因和质量指标。
- checker failure 与质量 failed 清晰区分。
- 报告写入遵循临时存储和脱敏规则。

## 8. 测试要求
- `python -m pytest tests/test_migrations.py tests/test_database_models.py tests/test_parse_job_worker.py`
- 新增质量持久化测试
- `python -m ruff check apps/api/src apps/worker/src tests`

## 9. 交付物
迁移、持久化、JSON 产物、测试和 status。
