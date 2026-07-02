# v0.5 Baseline：DocType + Parser 路由重构与复杂文档格式扩展

## 1. 文档信息

- 版本：v0.5
- 状态：in_progress
- 创建时间：2026-07-02
- 最后更新：2026-07-02
- 关联 mapping：`docs/mapping/v0_5_mapping.md`（待创建）

## 2. 版本目标

先将现有“物理 Parser + Profile”路由重构为“Extractor + 业务 Parser”两层模型，统一
DocType、格式提取和业务解析的职责，再分阶段接入 PDF、PPTX、XLSX、图片和扫描件，形成
可扩展的多格式文档标准化解析能力。

## 3. 背景与问题

v0.4 使用 `document_type` 表示业务分类，使用 `parser_id` 表示物理格式解析器，并通过
Profile 表达业务解析方式。该模型在 Web 和 API 中同时暴露文档类型、Parser 和 Profile，
概念层次较多，也容易将文件格式、提取器和业务解析方式混淆。

复杂格式在版面、分页、表格、图片、文本层和 OCR 方面差异明显。进入复杂格式扩展前，
需要先固定 DocType、Extractor 和 Parser 的边界，避免后续格式继续依赖旧的 Profile 路由模型。

## 4. 版本范围

- 将 DocType 定义为文件的物理格式，由文件扩展名确定，首批支持 `txt`、`md`、`docx`。
- 建立 Extractor 与 Parser 两层能力注册和兼容性校验。
- 将 `text`、`markdown`、`docx` 定义为物理 Extractor。
- 将 `generic`、`job-guide` 定义为业务 Parser，不再使用 Profile 表达业务解析方式。
- 将解析入口收敛为“自动识别”和“指定 Parser”两种模式。
- 升级路由快照为 v2，记录 DocType、Extractor、Parser、选择来源、证据和组件版本。
- 接入文本型 PDF，提取页面文本、结构和媒体产物。
- 接入 PPTX，提取幻灯片文本、备注和图片。
- 接入 XLSX，按工作表输出结构化表格和可预览内容。
- 接入常见图片格式及扫描件 OCR 流程。
- 为复杂格式定义统一产物映射、能力声明、资源限制和降级行为。
- 复用上传、任务、存储、入库和问答流程。

## 5. 非目标范围

- 允许用户覆盖 DocType 或 Extractor。
- 继续对外暴露旧的 document_type/Profile/Parser 组合覆盖方式。
- 兼容旧解析请求字段或 v1 路由快照。
- 保证所有复杂版面和视觉样式完全还原。
- 支持所有 Office、PDF 和图片子格式。
- 在首版实现手写识别、公式识别或专业图纸理解。
- 将格式专属字段加入格式无关核心模型，除非经过明确评审。
- 无限制处理超大页数、超高分辨率或加密文件。

## 6. 设计原则

- DocType 只表示物理格式，不承载业务分类语义。
- DocType 必须由服务端根据文件扩展名确定，客户端只能读取，不能覆盖。
- Extractor 只负责物理内容提取，Parser 只负责业务语义处理。
- API 只接受可选业务 `parser_id`；不传表示自动识别，传入表示用户指定。
- Router 必须根据 DocType 校验 Extractor 与 Parser 的兼容性。
- 每类复杂格式作为相对独立的 Feature 开发和验收。
- 无法完整解析时返回明确的部分成功、警告或失败信息。
- 外部二进制工具和模型依赖必须封装、可配置且可测试替换。
- 对页数、文件大小、分辨率、运行时间和内存设置边界。

## 7. 基础能力矩阵

| DocType | 文件扩展名 | Extractor | 可用 Parser |
| --- | --- | --- | --- |
| `txt` | `.txt` | `text` | `generic` |
| `md` | `.md`、`.markdown` | `markdown` | `generic` |
| `docx` | `.docx` | `docx` | `generic`、`job-guide` |

机器标识约束：

- `doc_type` 使用小写格式标识，例如 `txt`、`md`、`docx`。
- `extractor_id` 使用 kebab-case，例如 `text`、`markdown`、`docx`。
- `parser_id` 使用 kebab-case，例如 `generic`、`job-guide`。

## 8. Feature 拆分

| Feature | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Feature 001 | `docs/feature/v0_5/feature_v0_5_001_doctype_parser_routing.md` | 重构 DocType、Extractor、Parser 契约、路由、API 和 Web 交互 | done |
| Feature 002 | `docs/feature/v0_5/feature_v0_5_002_complex_parser_contract.md` | 定义复杂格式能力、警告和降级契约 | 待创建 |
| Feature 003 | `docs/feature/v0_5/feature_v0_5_003_pdf_parser.md` | 接入文本型 PDF 解析 | 待创建 |
| Feature 004 | `docs/feature/v0_5/feature_v0_5_004_pptx_parser.md` | 接入 PPTX 解析 | 待创建 |
| Feature 005 | `docs/feature/v0_5/feature_v0_5_005_xlsx_parser.md` | 接入 XLSX 表格解析 | 待创建 |
| Feature 006 | `docs/feature/v0_5/feature_v0_5_006_image_ocr_parser.md` | 接入图片和扫描件 OCR | 待创建 |
| Feature 007 | `docs/feature/v0_5/feature_v0_5_007_complex_format_acceptance.md` | 完成资源限制、质量样例和全流程验收 | 待创建 |

Feature 001 是 Feature 002–007 的前置条件。后续 Feature 不得重新引入 Profile 或允许客户端
覆盖 DocType、Extractor。

## 9. 关键设计

### 9.1 路由流程

```text
Uploaded document
  -> derive DocType from filename
  -> select Extractor by DocType
  -> auto classify Parser or accept explicit parser_id
  -> validate DocType + Extractor + Parser capability
  -> physical extraction
  -> business parsing
  -> quality check and standard artifacts
```

自动识别模式由分类器推荐业务 Parser；无法高置信度识别时回退到 `generic`。指定 Parser 模式
跳过业务分类选择，但仍必须执行能力校验。TXT 和 Markdown 只能使用 `generic`；DOCX 可以使用
`generic` 或 `job-guide`。

### 9.2 API 契约

创建解析任务的请求体只允许以下两种语义：

```json
{}
```

表示自动识别；或：

```json
{
  "parser_id": "job-guide"
}
```

表示指定业务 Parser。请求不得包含 `doc_type`、`extractor_id`、`document_type` 或 `profile`。
未知 Parser 或不兼容组合返回明确的 4xx 路由错误。

### 9.3 路由快照 v2

新解析任务只写入 v2 路由快照，至少记录：

- `schema_version`；
- `doc_type`；
- `extractor_id` 与 Extractor 版本；
- `parser_id` 与 Parser 版本；
- Parser 选择来源（自动分类、回退或用户指定）；
- 自动分类的置信度和证据；
- Router 版本和能力校验结果。

普通重试复用原任务的 v2 路由决策，避免分类规则变化导致解析行为漂移。

### 9.4 复杂格式扩展

```text
Uploaded complex document
  -> validation and resource limits
  -> derive DocType and select Extractor
  -> normalized text, structure, tables and media
  -> select compatible business Parser
  -> warnings or partial-result metadata
  -> standard artifact and indexing workflows
```

PDF、PPTX、XLSX 和 OCR 的实施顺序应在 mapping 中明确。任一格式未达到独立验收条件时，
不应阻塞已经完成格式的测试和评审，但 baseline 只有全部 Feature 完成后才能收口。

## 10. 兼容与迁移边界

- 旧 API 中的 `document_type`、`profile` 和物理 `parser_id` 覆盖字段直接停止支持。
- v1 路由快照不迁移、不兼容，新代码只读取和展示 v2 快照。
- 开发和部署环境中的历史解析任务需要清理或重新解析后才能使用新展示和重试流程。
- 该变更属于破坏性契约调整，必须在 Feature 001 验收完成后再实施复杂格式 Feature。

## 11. 验收标准

- baseline 与 Feature 001 对 DocType、Extractor 和 Parser 的定义一致。
- TXT、Markdown、DOCX 使用能力矩阵中定义的合法组合。
- 用户只能选择自动识别或指定兼容的业务 Parser，不能覆盖 DocType 或 Extractor。
- API 只接受可选业务 `parser_id`，非法字段和组合返回明确错误。
- 新任务写入完整的 v2 路由快照，重试复用原路由决策。
- 新架构不再使用 Profile 表达业务解析方式。
- PDF、PPTX、XLSX 和受支持图片最终均有对应 Extractor 并实现统一协议。
- 每种复杂格式至少有正常、无效、边界和资源限制测试样例。
- 标准产物可被既有 API、Web、入库和问答流程消费。
- 加密、损坏、超限或不支持的文件返回明确错误。
- OCR 和外部工具失败不会导致任务无限挂起。

## 12. 风险与限制

- 旧 API 和 v1 快照不兼容会影响历史记录展示与重试，实施前必须明确数据处理方式。
- Extractor/Parser 重命名涉及共享契约、Worker、API、Web 和测试，必须按 task 分阶段完成。
- OCR、PDF 版面和电子表格语义提取质量差异较大。
- 外部工具可能增加镜像体积、部署复杂度和安全维护成本。
- 复杂文件会显著增加 CPU、内存、磁盘和任务执行时间。

## 13. 后续建议

Feature 001 进入 ready 前，应先拆分契约、Router/Worker、API、Web 和验收 task，并创建
`docs/mapping/v0_5_mapping.md`。根据真实使用数据继续评估解析质量、权限与多租户、对象存储、
运维监控和规模化任务调度。
