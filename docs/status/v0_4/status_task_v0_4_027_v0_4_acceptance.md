# Status：Task 027 v0.4 验收收口

- 状态：done
- 执行分支：`feature/v0.4_multiformat_acceptance`
- 生成时间：2026-06-30

Task 001–027 的 Task、Feature、Status 与 Mapping 已逐项核验并收口。DOCX job-guide/generic、
Markdown/TXT generic 共用上传、Worker、路由快照、质量报告、产物和下载流程；覆盖、重试、
阶段错误与 Web 展示由版本测试矩阵验证。README 和架构说明已更新支持矩阵与已知限制。

最终验证：后端 364 passed、1 条既有 Starlette 弃用警告；Ruff 全仓通过；Web 77 项检查通过；
生产构建通过，保留既有大 chunk 警告。未调用真实 Redis、RAGFlow、LLM 或外部数据库，未创建
release、未推送远端、未合并 main。分类规则的无标题 job_guide 低置信度限制已明确记录。
