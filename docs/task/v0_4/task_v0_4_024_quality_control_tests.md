# Task 024：质量控制测试收口

## 1. 文档信息
- 版本：v0.4
- Task 编号：024
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_006_parse_quality_control.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_024_quality_control_tests.md`

## 2. 分支要求
使用 `feature/v0.4_parse_quality_control`。

## 3. 任务目标
覆盖质量分级、报告持久化、阶段错误、脱敏和 Web 动作的完整测试矩阵。

## 4. 修改范围
- 后端 Quality/Error 集成测试
- 前端质量与错误状态测试
- 脱敏 fixtures

## 5. 不允许修改范围
- 不使用真实外部服务或真实用户文档。
- 不跳过 failed 报告持久化断言。

## 6. 实施步骤
1. 覆盖空正文、缺标题、表格/媒体异常和乱码。
2. 覆盖四级质量状态。
3. 覆盖八类错误、重试和动作枚举。
4. 覆盖 failed 报告与 artifact 策略。
5. 覆盖 Web 展示和未知枚举降级。

## 7. 验收标准
- 每个质量等级和错误阶段有独立测试。
- 质量 failed 与 checker failed 不混淆。
- 日志、API 和报告均通过脱敏断言。

## 8. 测试要求
- 运行新增质量控制后端测试
- `python -m pytest tests/test_parse_job_worker.py`
- `npm --prefix apps/web test`
- 后端相关 Ruff 检查

## 9. 交付物
质量控制测试矩阵、fixtures 和 status。
