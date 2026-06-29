# Status：Task 009 DOCX Profile 回归

## 1. 文档信息

- 状态：done
- 关联 task：`docs/task/v0_4/task_v0_4_009_docx_profile_regression.md`
- 执行分支：`feature/v0.4_docx_job_guide_profile`
- 生成时间：2026-06-29

## 2. 执行摘要

增加临时生成的脱敏 DOCX 样例，覆盖有界 Probe、标题/正文/表格/图片顺序、Generic 输出、
Job Guide 章节归属及旧转换流水线兼容入口。

## 3. 验收与测试

- Job Guide 原有离线规则、知识库与 RAGFlow 流水线回归通过。
- Generic 正文保留且不生成六章节占位，测试不依赖真实 LLM、Redis 或 RAGFlow。
- 完整后端测试：319 passed，1 warning。
- `python -m ruff check .`：通过。

## 4. 已知限制

- DOCX 来源定位为段落、表格和节点级；未伪造 DOCX 原生不存在的精确页码。

## 5. 分支状态

- 当前分支：`feature/v0.4_docx_job_guide_profile`
- 是否已合并 dev：否，等待 Feature 002 提交后按授权合并。
- 是否删除分支：否。
