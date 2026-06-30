# Status：Task 023 阶段错误与 Web 展示

- 状态：done
- 执行分支：`feature/v0.4_parse_quality_control`
- 生成时间：2026-06-30

Worker 持久化八类 PipelineStage、错误代码、retryable 和 UserAction，API 暴露质量及错误摘要。
Web 解析记录展示质量等级、指标、失败阶段、可重试性和受控建议动作；未知 UserAction 固定安全
降级为“联系管理员”，不解析或执行自由文本。

Web 77 项工作台检查及生产构建通过；构建保留既有大 chunk 警告。
