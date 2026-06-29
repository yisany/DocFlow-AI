# Status：Task 006 DOCX Probe 与标准化提取

## 1. 文档信息

- 状态：done
- 关联 task：`docs/task/v0_4/task_v0_4_006_docx_preflight_extraction.md`
- 执行分支：`feature/v0.4_docx_job_guide_profile`
- 生成时间：2026-06-29

## 2. 执行摘要

实现有文件大小、标题、段落、表格和采样字符上限的 DOCX Probe；正式提取按原文顺序生成
标题、正文、列表、表格和图片 Block，并保留来源定位及资源引用。

## 3. 验收与测试

- Probe 不创建正式产物，损坏文件和资源上限返回明确错误。
- 表格、媒体引用完整，媒体内容由正式提取阶段读取；空表格或无图片不影响能力声明。
- DOCX/Profile 定向测试：89 passed。
- 完整后端测试：319 passed，1 warning；全仓 Ruff 通过。

## 4. 分支状态

- 当前分支：`feature/v0.4_docx_job_guide_profile`
- 是否已合并 dev：否，等待 Feature 002 提交后按授权合并。
- 是否删除分支：否。
