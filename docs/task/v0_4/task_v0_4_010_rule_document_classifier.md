# Task 010：本地规则文档分类器

## 1. 文档信息
- 版本：v0.4
- Task 编号：010
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_003_classifier_router.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_010_rule_document_classifier.md`

## 2. 分支要求
使用 `feature/v0.4_classifier_router`。

## 3. 任务目标
基于 PreflightResult 实现可版本化、可解释的 `job_guide`/`generic` 本地规则分类。

## 4. 修改范围
- `packages/document_parser/` 或 Worker 后的分类适配边界
- 分类规则配置与脱敏 fixtures
- 分类器单元测试

## 5. 不允许修改范围
- 不依赖文件名或 MIME 单独决定用途。
- 不调用 LLM，不硬编码未经样例评估的通过阈值。

## 6. 实施步骤
1. 定义标题、章节、编号、表格等受控证据代码。
2. 实现稳定评分与置信度输出。
3. 记录 classifier/rule 版本。
4. 对冲突、空样本和低置信度回退 generic。
5. 增加正反样例测试。

## 7. 验收标准
- 输出受控 document_type、confidence、evidence 和 source=rule/fallback。
- 相同输入与规则版本结果稳定。
- sampled_text 不进入日志或数据库。

## 8. 测试要求
- 新增规则分类器测试并运行 `python -m pytest <该测试文件>`
- `python -m ruff check packages/document_parser/src apps/worker/src tests`

## 9. 交付物
规则分类器、版本、fixtures、测试和 status。
