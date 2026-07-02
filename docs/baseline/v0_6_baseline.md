# v0.6 Baseline：复杂文档格式扩展

## 1. 文档信息

- 版本：v0.6
- 状态：ready
- 创建时间：2026-06-15
- 最后更新：2026-07-02
- 前置版本：v0.5 DocType + Parser 路由重构
- 关联 mapping：`docs/mapping/v0_6_mapping.md`

## 2. 版本目标

在 v0.5 的 DocType、Extractor 和业务 Parser 架构上，分阶段接入 PDF、PPTX、XLSX、图片
和扫描件，形成覆盖常见办公文档的标准化解析能力。

## 3. 背景与问题

复杂格式在分页、版面、表格、图片、文本层和 OCR 方面差异明显，依赖与失败模式远多于
纯文本格式。各格式必须独立开发和验收，同时复用统一路由、产物和质量检查链路。

## 4. 版本范围

- 定义复杂格式的能力声明、warning、降级和资源边界契约。
- 接入文本型 PDF，保留页级来源定位并提取文本、表格和媒体。
- 接入 PPTX，保留幻灯片来源定位并提取正文、备注和图片。
- 接入 XLSX，按工作表输出结构化表格和可预览内容。
- 接入受控图片格式及扫描件 OCR 流程。
- 复用上传、任务、存储、入库和问答流程。
- 增加格式专属 fixtures、契约测试、质量样例和资源限制测试。

## 5. 非目标范围

- 完全还原所有复杂版面和视觉样式。
- 支持全部 Office、PDF 和图片子格式。
- 手写识别、公式识别、专业图纸理解或视觉问答。
- 将格式专属字段直接加入格式无关核心模型。
- 无限制处理加密、超大页数、超高分辨率或超长运行任务。

## 6. 设计原则

- 复用 v0.5 路由，不重新引入 Profile 或客户端 DocType/Extractor 覆盖。
- 每类格式作为独立 Feature 开发和验收。
- 优先复用现有 `ExtractedDocument`、来源定位、表格、媒体和质量报告契约。
- 部分成功、降级和失败必须使用稳定、可测试的受控语义。
- 外部二进制工具和 OCR 适配器必须可配置、可替换，测试不得依赖真实网络。
- 对文件大小、页数、工作表数、像素数、运行时间和产物量设置显式边界。

## 7. Feature 拆分

| Feature | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Feature 001 | `docs/feature/v0_6/feature_v0_6_001_complex_extraction_contract.md` | 固化复杂格式公共契约 | ready |
| Feature 002 | `docs/feature/v0_6/feature_v0_6_002_pdf_extractor.md` | 接入文本型 PDF | draft |
| Feature 003 | `docs/feature/v0_6/feature_v0_6_003_pptx_extractor.md` | 接入 PPTX | draft |
| Feature 004 | `docs/feature/v0_6/feature_v0_6_004_xlsx_extractor.md` | 接入 XLSX | draft |
| Feature 005 | `docs/feature/v0_6/feature_v0_6_005_image_ocr_extractor.md` | 接入图片与扫描件 OCR | draft |
| Feature 006 | `docs/feature/v0_6/feature_v0_6_006_complex_format_acceptance.md` | 完成跨格式验收 | draft |

Feature 001 是 Feature 002–006 的前置条件。各具体格式 Feature 进入 `ready` 前必须明确依赖、
资源阈值、fixture 许可和独立验收标准。

## 8. 关键流程

```text
Uploaded complex document
  -> validate type and resource bounds
  -> derive DocType and select Extractor
  -> extract normalized blocks, tables and media
  -> attach page/slide/worksheet source locations
  -> select compatible business Parser
  -> quality check with warnings or controlled degradation
  -> standard artifact and indexing workflows
```

## 9. 实施顺序

公共契约 → PDF → PPTX → XLSX → 图片/OCR → 跨格式验收。具体格式可分支独立评审，
但 Feature 006 完成前 baseline 不得标记为 `done`。

## 10. 验收标准

- PDF、PPTX、XLSX 和受支持图片均有对应 Extractor 并进入 v0.5 建立的能力矩阵。
- 每种格式至少覆盖正常、无效、边界和资源限制样例。
- 来源定位、表格、媒体、warnings 和标准产物保持格式无关。
- 标准产物可被既有 API、Web、入库和问答流程消费。
- 加密、损坏、超限或不支持文件返回稳定错误。
- OCR 和外部工具失败不会导致任务无限挂起。
- DOCX、Markdown 和 TXT 能力无回归。

## 11. 风险与限制

- OCR、PDF 版面和电子表格语义提取质量差异较大。
- 外部工具会增加镜像体积、部署复杂度和安全维护成本。
- 复杂文件会显著增加 CPU、内存、磁盘和任务执行时间。
- fixture 必须使用可提交的受控样例，不得包含真实敏感文档。
