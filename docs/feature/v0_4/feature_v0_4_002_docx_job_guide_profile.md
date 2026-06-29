# Feature 002：DOCX 提取与作业指导书 Profile

## 1. 文档信息

- 版本：v0.4
- Feature 编号：002
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 推荐分支：`feature/v0.4_docx_job_guide_profile`

## 2. 功能目标

将现有 DOCX 物理提取与作业指导书业务重组解耦，产出有序 ExtractedDocument，并提供 `generic` 与 `job-guide` Processor。

## 3. 功能范围

- DOCX 有界 Probe 和格式校验。
- 段落、标题、表格、媒体、顺序与来源定位提取。
- Generic Processor 最小语义。
- 将固定六章节规则和专属 Prompt 迁入 JobGuideProcessor。
- 保持 Markdown、图片、知识库和 RAGFlow 核心产物兼容。

## 4. 非目标范围

- 不实现合同、会议纪要等新业务 Profile。
- 不引入 PDF/OCR。
- 不重新设计公共上传接口。

## 5. 设计方案

DOCX Parser 只生成格式无关 ExtractedDocument；Processor 根据 Profile 组织语义。表格和媒体在 Block 流中占位并通过 resource_ref 关联明细。Generic 缺少可选能力时降级并警告，不伪造结构。

## 6. 涉及模块

- `packages/docx_parser/`
- `packages/document_parser/`
- `tests/test_document_parser.py`
- DOCX 脱敏 fixtures

## 7. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| 006 | `docs/task/v0_4/task_v0_4_006_docx_preflight_extraction.md` | DOCX Probe 与提取 | draft |
| 007 | `docs/task/v0_4/task_v0_4_007_generic_profile_processor.md` | Generic Processor | draft |
| 008 | `docs/task/v0_4/task_v0_4_008_job_guide_profile_processor.md` | JobGuideProcessor | draft |
| 009 | `docs/task/v0_4/task_v0_4_009_docx_profile_regression.md` | DOCX 回归 | draft |

## 8. 依赖关系

- 前置：Feature 001。
- 后续：Feature 003、005、006、007。

## 9. 验收标准

- 非作业指导书 DOCX 不被强制套用六章节结构。
- 作业指导书通过 `docx + job-guide` 保持核心产物无回归。
- Generic 保留顺序、标题、表格和媒体相对位置。

## 10. 风险

- 现有转换流水线耦合较深；迁移必须使用固定 fixtures 做小步回归。
