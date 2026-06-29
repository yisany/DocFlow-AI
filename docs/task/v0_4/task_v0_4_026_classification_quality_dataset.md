# Task 026：分类质量样例集

## 1. 文档信息
- 版本：v0.4
- Task 编号：026
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_007_multiformat_acceptance.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_026_classification_quality_dataset.md`

## 2. 分支要求
使用 `feature/v0.4_multiformat_acceptance`。

## 3. 任务目标
建立版本化、脱敏的 job_guide/generic 分类样例与混淆报告，校准规则阈值而不承诺未经评估的准确率。

## 4. 修改范围
- `tests/fixtures/` 或现有等价测试数据目录
- 分类质量测试与报告模板
- 必要的规则配置说明

## 5. 不允许修改范围
- 不提交真实敏感文档或完整用户正文。
- 不使用测试集数据硬编码文件名命中。
- 不要求真实 LLM。

## 6. 实施步骤
1. 定义样例 schema、标签和证据预期。
2. 覆盖明显、模糊、冲突和空内容样例。
3. 记录规则分类混淆矩阵和低置信度率。
4. 用假 LLM 覆盖补充分支。
5. 版本化规则和数据集说明。

## 7. 验收标准
- 数据集不含秘密或真实文档内容。
- 规则变化可产生可比较报告。
- 阈值有样例依据且失败样例可追踪。

## 8. 测试要求
- 运行分类质量测试文件
- `python -m ruff check` 相关测试与分类模块

## 9. 交付物
脱敏数据集、质量报告测试、说明和 status。
