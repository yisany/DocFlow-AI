# Status：Task 026 分类质量样例集

- 状态：done
- 执行分支：`feature/v0.4_multiformat_acceptance`
- 生成时间：2026-06-30

新增 `v0.4-classification-samples:1` 脱敏数据集，覆盖明显、无标题结构化、通用、冲突、模糊和
空内容场景，并固定 `job-guide-rules:1` 的可比较混淆报告。当前规则对 job_guide 为 1/2 命中，
对 generic 为 6/6 命中；无标题结构化样例因 0.6 低于 0.75 阈值回退 generic，该限制保留为
后续校准依据，不修改规则迎合测试。假 LLM 分支验证受控低置信度补充路径。
