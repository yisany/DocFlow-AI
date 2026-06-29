# Task 007：Generic Profile Processor

## 1. 文档信息
- 版本：v0.4
- Task 编号：007
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_002_docx_job_guide_profile.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_007_generic_profile_processor.md`

## 2. 分支要求
使用 `feature/v0.4_docx_job_guide_profile`。

## 3. 任务目标
实现只强依赖 paragraphs、按可选能力增强的 generic Processor 和基础知识库分块提示。

## 4. 修改范围
- `packages/document_parser/` 的 Processor 协议实现边界
- `packages/docx_parser/` 可复用 Writer/处理器
- Generic Processor 测试

## 5. 不允许修改范围
- 不生成作业指导书、合同等业务章节。
- 不补写原文不存在的标题和事实。

## 6. 实施步骤
1. 注册 generic ProfileCapability。
2. 按 Block 顺序保留标题、列表、表格和媒体位置。
3. 对缺失可选能力输出警告而非路由失败。
4. 生成基础结构和 chunk hints。
5. 测试无标题、纯文本、表格和媒体场景。

## 7. 验收标准
- Generic 不是空操作，也不做业务语义强制重写。
- 保留现有可获得的结构和顺序。
- is_fallback 不改写原 ClassificationResult。

## 8. 测试要求
- 新增 Generic Processor 测试文件
- `python -m pytest tests/test_document_parser.py`
- `python -m ruff check packages/document_parser/src packages/docx_parser/src tests`

## 9. 交付物
Generic Processor、能力声明、测试和 status。
