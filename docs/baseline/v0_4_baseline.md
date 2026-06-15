# v0.4 Baseline：轻量文本格式扩展

## 1. 文档信息

- 版本：v0.4
- 状态：draft
- 创建时间：2026-06-15
- 最后更新：2026-06-15
- 关联 mapping：`docs/mapping/v0_4_mapping.md`（待创建）

## 2. 版本目标

验证统一解析架构的可扩展性，接入 Markdown 和 TXT 等轻量文本格式，使其复用现有上传、异步任务、产物、入库和问答流程。

## 3. 背景与问题

当前解析实现只覆盖 DOCX。Markdown 和 TXT 依赖少、结构相对简单，适合作为新增解析器的第一批格式，用于验证解析器注册、格式识别和标准产物契约是否真正与 DOCX 解耦。

## 4. 版本范围

- 实现 Markdown 解析器并输出统一 `ParseResult`。
- 实现 TXT 解析器，处理明确支持的文本编码。
- 扩展格式识别、扩展名校验和解析器注册机制。
- 复用既有上传、异步任务、产物下载和知识库入库流程。
- 更新 Web 格式提示、文件选择和错误展示。
- 增加跨格式契约测试和端到端回归测试。

## 5. 非目标范围

- PDF、PPTX、XLSX、图片和扫描件。
- OCR、复杂版面还原或多媒体内容识别。
- 对任意未知编码进行无损自动判断。
- 为每种格式单独复制上传、任务或入库流程。

## 6. 设计原则

- 所有解析器实现同一格式无关协议。
- 格式差异封装在解析器适配层中。
- 上层流程根据能力和产物类型工作，不依赖具体解析器类。
- 不为简单格式引入重量级依赖。
- 相同输入和选项应产生稳定、可测试的标准化结果。

## 7. Feature 拆分

| Feature | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Feature 001 | `docs/feature/v0_4/feature_v0_4_001_parser_registry.md` | 完善格式识别和解析器注册 | 待创建 |
| Feature 002 | `docs/feature/v0_4/feature_v0_4_002_markdown_parser.md` | 接入 Markdown 标准化解析 | 待创建 |
| Feature 003 | `docs/feature/v0_4/feature_v0_4_003_text_parser.md` | 接入 TXT 和编码校验 | 待创建 |
| Feature 004 | `docs/feature/v0_4/feature_v0_4_004_multiformat_workflow.md` | 打通 Web、任务、入库与回归验证 | 待创建 |

## 8. 关键设计

```text
Uploaded file
  -> format detection
  -> parser registry
  -> selected DocumentParser
  -> ParseResult
  -> existing artifact and indexing workflows
```

格式识别应以受控扩展名和必要的内容校验为基础，不仅依赖用户提交的 MIME 类型。

## 9. 验收标准

- 用户可上传 Markdown 和 TXT 文件并创建异步解析任务。
- 两种格式均通过统一 `DocumentParser` 接口返回 `ParseResult`。
- 现有 API、Worker、产物和入库流程无需按格式复制。
- 不支持的扩展名或编码返回明确错误。
- Web 可正确展示支持格式、任务状态和标准化结果。
- DOCX 现有能力无回归，跨格式契约测试通过。

## 10. 风险与限制

- TXT 编码检测存在误判可能，需要限定支持范围。
- Markdown 方言差异可能影响结构化结果。
- 原始 Markdown 中的本地图片和链接需要明确安全与可访问性策略。

## 11. 后续建议

进入 v0.5，逐类接入需要版面解析、媒体提取或 OCR 的复杂格式。
