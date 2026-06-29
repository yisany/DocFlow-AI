# Task 021：Parse Quality Checker

## 1. 文档信息
- 版本：v0.4
- Task 编号：021
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_006_parse_quality_control.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_021_parse_quality_checker.md`

## 2. 分支要求
使用 `feature/v0.4_parse_quality_control`。

## 3. 任务目标
实现确定性 Parse Quality Checker 和 ok/warning/degraded/failed 分级。

## 4. 修改范围
- `packages/document_parser/` 质量契约/检查器
- Processor 输出适配
- 质量检查单元测试

## 5. 不允许修改范围
- 不调用在线模型评估质量。
- 不把内容不存在误判为 Parser 无能力。

## 6. 实施步骤
1. 统计正文、标题、表格、媒体和定位指标。
2. 检查空输出、悬空引用、定位缺失和疑似乱码。
3. 定义可配置、版本化分级规则。
4. 区分 quality failed 与 checker exception。
5. 增加格式/Profile 场景测试。

## 7. 验收标准
- Checker 输出完整 ParseQualityReport。
- warning/degraded 可继续，failed 标记不可用。
- Checker 自身异常映射 quality_check_failed。

## 8. 测试要求
- 新增 Quality Checker 测试
- `python -m pytest tests/test_document_parser.py`
- `python -m ruff check packages/document_parser/src tests`

## 9. 交付物
检查器、规则、测试和 status。
