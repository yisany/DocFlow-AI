# v0.5 Baseline：复杂文档格式扩展

## 1. 文档信息

- 版本：v0.5
- 状态：draft
- 创建时间：2026-06-15
- 最后更新：2026-06-15
- 关联 mapping：`docs/mapping/v0_5_mapping.md`（待创建）

## 2. 版本目标

在统一解析架构和多格式流程经过验证后，分阶段接入 PDF、PPTX、XLSX、图片和扫描件，形成覆盖常见办公文档的标准化解析能力。

## 3. 背景与问题

复杂格式在版面、分页、表格、图片、文本层和 OCR 方面差异明显，依赖与失败模式也远多于纯文本格式。需要以独立 Feature 控制边界，避免一次性实现导致验收标准失焦。

## 4. 版本范围

- 接入文本型 PDF，提取页面文本、结构和媒体产物。
- 接入 PPTX，提取幻灯片文本、备注和图片。
- 接入 XLSX，按工作表输出结构化表格和可预览内容。
- 接入常见图片格式及扫描件 OCR 流程。
- 为复杂格式定义统一产物映射、能力声明和降级行为。
- 复用上传、任务、存储、入库和问答流程。
- 增加格式专属 fixtures、契约测试、质量样例和资源限制。

## 5. 非目标范围

- 保证所有复杂版面和视觉样式完全还原。
- 支持所有 Office、PDF 和图片子格式。
- 在首版实现手写识别、公式识别或专业图纸理解。
- 将格式专属字段加入格式无关核心模型，除非经过明确评审。
- 无限制处理超大页数、超高分辨率或加密文件。

## 6. 设计原则

- 每类复杂格式作为相对独立的 Feature 开发和验收。
- 解析器通过能力声明表达文本、表格、图片、分页和 OCR 支持情况。
- 无法完整解析时返回明确的部分成功、警告或失败信息。
- 外部二进制工具和模型依赖必须封装、可配置且可测试替换。
- 对页数、文件大小、分辨率、运行时间和内存设置边界。

## 7. Feature 拆分

| Feature | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Feature 001 | `docs/feature/v0_5/feature_v0_5_001_complex_parser_contract.md` | 定义复杂格式能力、警告和降级契约 | 待创建 |
| Feature 002 | `docs/feature/v0_5/feature_v0_5_002_pdf_parser.md` | 接入文本型 PDF 解析 | 待创建 |
| Feature 003 | `docs/feature/v0_5/feature_v0_5_003_pptx_parser.md` | 接入 PPTX 解析 | 待创建 |
| Feature 004 | `docs/feature/v0_5/feature_v0_5_004_xlsx_parser.md` | 接入 XLSX 表格解析 | 待创建 |
| Feature 005 | `docs/feature/v0_5/feature_v0_5_005_image_ocr_parser.md` | 接入图片和扫描件 OCR | 待创建 |
| Feature 006 | `docs/feature/v0_5/feature_v0_5_006_complex_format_acceptance.md` | 完成资源限制、质量样例和全流程验收 | 待创建 |

## 8. 关键设计

```text
Uploaded complex document
  -> validation and resource limits
  -> parser registry
  -> format-specific extraction
  -> normalized text, structure, tables and media
  -> warnings or partial-result metadata
  -> standard artifact and indexing workflows
```

PDF、PPTX、XLSX 和 OCR 的实施顺序应在 mapping 中明确。任一格式未达到独立验收条件时，不应阻塞已经完成格式的测试和评审，但 baseline 只有全部 Feature 完成后才能收口。

## 9. 验收标准

- PDF、PPTX、XLSX 和受支持图片均有对应解析器并实现统一协议。
- 每种格式至少有正常、无效、边界和资源限制测试样例。
- 标准产物可被既有 API、Web、入库和问答流程消费。
- 加密、损坏、超限或不支持的文件返回明确错误。
- OCR 和外部工具失败不会导致任务无限挂起。
- DOCX、Markdown 和 TXT 能力无回归。
- 文档说明支持范围、依赖、限制和质量预期。

## 10. 风险与限制

- OCR、PDF 版面和电子表格语义提取质量差异较大。
- 外部工具可能增加镜像体积、部署复杂度和安全维护成本。
- 复杂文件会显著增加 CPU、内存、磁盘和任务执行时间。
- 一个 baseline 同时包含多类格式，执行时必须通过 Feature 和 task 严格控制增量。

## 11. 后续建议

根据真实使用数据决定是否拆分后续版本，重点考虑解析质量评测、权限与多租户、对象存储、运维监控和规模化任务调度。
