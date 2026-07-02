# Status：Task 005 v0.5 路由重构验收

- 状态：done
- 执行分支：`feature/v0.5_doctype_parser_routing`
- 关联 task：`docs/task/v0_5/task_v0_5_005_routing_acceptance.md`
- 生成时间：2026-07-02

## 执行摘要

完成 TXT、Markdown、DOCX 的 Extractor/Parser 路由回归，更新 README、架构、baseline、feature 和 mapping，并核对 v2 快照不包含采样正文或密钥。

补充 DOCX 表格单元格有界采样回归：使用脱敏的表格正文作业指导书样例，确认自动路由选择 `job-guide`；DOCX Extractor 版本升级为 2。

## 测试结果

- 路由相关窄测试：49 passed。
- 跨格式修复回归：8 passed。
- `.venv\Scripts\python.exe -m pytest -q`：333 passed，1 个第三方弃用警告。
- `.venv\Scripts\python.exe -m ruff check .`：通过。
- `npm --prefix apps/web test`：82 项检查通过。
- `npm --prefix apps/web run build`：通过，保留既有大 chunk 警告。

## 风险与遗留问题

- v1 快照和旧 API 字段不兼容，符合 Feature 明确边界。
- 前端构建存在既有 chunk 大小警告，不影响构建成功。
