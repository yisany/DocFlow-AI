# Feature 006：解析质量与阶段错误控制

## 1. 文档信息

- 版本：v0.4
- Feature 编号：006
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 推荐分支：`feature/v0.4_parse_quality_control`

## 2. 功能目标

在 Processor 后生成 ParseQualityReport，统一阶段错误与 UserAction，并让 API/Web 清晰展示完整成功、警告、降级和失败。

## 3. 功能范围

- 确定性质量指标与分级。
- failed 质量报告先持久化，再决定产物写入。
- PipelineError 阶段代码、脱敏、retryable 和 UserAction。
- API/Web 质量详情和错误动作展示。

## 4. 非目标范围

- 不使用在线模型评估质量。
- 不宣称自动修复所有质量问题。
- 不把 warning/degraded 伪装为完整成功。

## 5. 设计方案

Quality Checker 同时检查 ExtractedDocument 和 Processor 输出。Checker 成功但质量 failed 与 Checker 自身异常严格分离。所有错误通过共享结构传递，Web 只根据受控 UserAction 决定提示。

## 6. 涉及模块

- `packages/document_parser/`
- Worker 解析编排
- API ParseJob/Artifact 模型与响应
- Web 任务详情

## 7. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| 021 | `docs/task/v0_4/task_v0_4_021_parse_quality_checker.md` | Quality Checker | draft |
| 022 | `docs/task/v0_4/task_v0_4_022_quality_report_persistence.md` | 报告持久化 | draft |
| 023 | `docs/task/v0_4/task_v0_4_023_pipeline_error_web_display.md` | 错误与 Web | draft |
| 024 | `docs/task/v0_4/task_v0_4_024_quality_control_tests.md` | 质量控制测试 | draft |

## 8. 依赖关系

- 前置：Feature 001、002、004、005。
- 后续：Feature 007。

## 9. 验收标准

- 每个完成 Processor 的任务具有质量报告。
- warning/degraded 继续产物，failed 与 checker 异常行为明确。
- 用户看到错误阶段、可重试性和建议动作。

## 10. 风险

- 阈值不应未经样例评估硬编码；首版优先结构完整性与明显乱码检查。
