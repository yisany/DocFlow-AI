# v0.5 Baseline：DocType + Parser 路由重构

## 1. 文档信息

- 版本：v0.5
- 状态：done
- 创建时间：2026-07-02
- 最后更新：2026-07-02
- 关联 mapping：`docs/mapping/v0_5_mapping.md`

## 2. 版本目标

将“物理 Parser + Profile”路由重构为“Extractor + 业务 Parser”两层模型，统一 DocType、
格式提取和业务解析的职责，为后续复杂格式扩展建立稳定边界。

## 3. 版本范围

- DocType 由服务端按扩展名确定，支持 `txt`、`md`、`docx`。
- 建立 Extractor 与 Parser 能力注册和兼容性校验。
- `text`、`markdown`、`docx` 作为物理 Extractor。
- `generic`、`job-guide` 作为业务 Parser，不再对外使用 Profile。
- 解析入口收敛为自动识别和指定 Parser。
- 路由快照升级为 v2，普通重试复用原决策。
- API、Worker、Web 和测试同步迁移到新契约。

## 4. 非目标范围

- PDF、PPTX、XLSX、图片和扫描件 OCR。
- 允许客户端覆盖 DocType 或 Extractor。
- 兼容旧请求字段或 v1 路由快照。
- 与解析路由无关的上传、入库和问答重构。

## 5. 基础能力矩阵

| DocType | 文件扩展名 | Extractor | 可用 Parser |
| --- | --- | --- | --- |
| `txt` | `.txt` | `text` | `generic` |
| `md` | `.md`、`.markdown` | `markdown` | `generic` |
| `docx` | `.docx` | `docx` | `generic`、`job-guide` |

## 6. Feature 拆分

| Feature | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Feature 001 | `docs/feature/v0_5/feature_v0_5_001_doctype_parser_routing.md` | 重构路由契约、Worker、API 和 Web | done |

## 7. 关键设计

```text
Uploaded document
  -> derive DocType from filename
  -> select Extractor by DocType
  -> auto classify Parser or accept explicit parser_id
  -> validate capabilities
  -> extract and parse
  -> quality check and standard artifacts
```

API 只接受可选业务 `parser_id`。新任务写入 v2 路由快照；普通重试复用原 DocType、
Extractor 和 Parser 决策。

## 8. 验收结果

- TXT、Markdown、DOCX 的合法组合已通过能力矩阵校验。
- API 不再接受 DocType、Extractor、旧 document_type 或 Profile 覆盖。
- Worker、API 和 Web 使用一致的 v2 路由快照。
- 后端、Ruff、前端测试和生产构建均已通过，详见 v0.5 status 文档。

## 9. 后续版本

复杂格式扩展进入 v0.6，见 `docs/baseline/v0_6_baseline.md`。
