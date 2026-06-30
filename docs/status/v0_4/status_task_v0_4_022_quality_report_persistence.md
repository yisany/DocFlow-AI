# Status：Task 022 质量报告持久化

- 状态：done
- 执行分支：`feature/v0.4_parse_quality_control`
- 生成时间：2026-06-30

ParseJob 新增 `quality_report` 与 `pipeline_error` JSON 字段及 Alembic 迁移。Worker 在决定最终
状态前提交质量摘要；可继续的报告写入 `parse_quality.json` 并登记产物，质量 failed 保留报告
但不生成解析产物。报告只保存指标、规则标识和受控提示，不保存完整正文。

迁移、模型、Worker 和 API 相关测试通过。
