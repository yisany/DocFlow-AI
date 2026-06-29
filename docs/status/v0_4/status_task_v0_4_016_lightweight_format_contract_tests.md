# Status：Task 016 轻量格式契约测试

## 1. 文档信息

- 状态：done
- 关联 task：`docs/task/v0_4/task_v0_4_016_lightweight_format_contract_tests.md`
- 执行分支：`feature/v0.4_markdown_text_parsers`
- 生成时间：2026-06-29

## 2. 执行摘要

补齐 DOCX、Markdown、TXT 在 Parser Registry、ExtractedDocument、Generic Profile、Router 和
ParseResult 边界上的共享契约测试。

## 3. 验收与测试

- Markdown/TXT 高置信度 `job_guide` 建议在无兼容专属 Profile 时回退 Generic，且不改写分类。
- 格式别名与规范格式分离，不复制上传或 Worker 任务流程。
- 完整后端测试：346 passed，1 warning；`python -m ruff check .` 通过。

## 4. 分支状态

- 当前分支：`feature/v0.4_markdown_text_parsers`
- 是否已合并 dev：否，等待 Feature 004 提交后按授权合并。
