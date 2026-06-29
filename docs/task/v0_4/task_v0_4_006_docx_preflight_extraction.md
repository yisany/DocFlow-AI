# Task 006：DOCX Probe 与标准化提取

## 1. 文档信息
- 版本：v0.4
- Task 编号：006
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_002_docx_job_guide_profile.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_006_docx_preflight_extraction.md`

## 2. 分支要求
使用 `feature/v0.4_docx_job_guide_profile`。

## 3. 任务目标
实现有界 DOCX Probe，并将物理提取结果转换为有序 ExtractedDocument。

## 4. 修改范围
- `packages/docx_parser/src/docx_parser/`
- `packages/document_parser/`
- DOCX 脱敏 fixtures 与测试

## 5. 不允许修改范围
- Probe 不全文解析、不提取全部图片、不生成 Markdown、不执行 OCR。
- 不在本任务实现业务章节重组。

## 6. 实施步骤
1. 提取元数据、标题、前 N 段、表头和图片计数。
2. 复用现有 DOCX 结构/媒体提取构建 Block 流。
3. 生成段落、表格、媒体定位与 resource_ref。
4. 声明真实细粒度 Capability。
5. 覆盖损坏、空文档、资源边界和临时目录清理。

## 7. 验收标准
- Probe 与正式 Parser 边界清晰且无正式产物污染。
- ExtractedDocument 顺序稳定、引用完整。
- 无表格或图片不被误判为 Parser 能力不足。

## 8. 测试要求
- `python -m pytest tests/test_document_parser.py`
- 新增 DOCX Probe/提取测试
- `python -m ruff check packages/docx_parser/src packages/document_parser/src tests`

## 9. 交付物
DOCX Probe、提取适配、fixtures、测试和 status。
