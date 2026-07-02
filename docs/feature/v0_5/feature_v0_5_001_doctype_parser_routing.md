# Feature 001：DocType + Parser 路由重构

## 1. 文档信息

- 版本：v0.5
- Feature 编号：001
- 状态：done
- 创建时间：2026-07-02
- 最后更新：2026-07-02
- 关联 baseline：`docs/baseline/v0_5_baseline.md`
- 关联 mapping：`docs/mapping/v0_5_mapping.md`（待创建）
- 推荐分支：`feature/v0.5_doctype_parser_routing`

## 2. 功能目标

将现有“物理 Parser + Profile”路由模型重构为“Extractor + 业务 Parser”两层模型，使文件格式、
物理提取和业务解析具有唯一且稳定的职责，并将用户入口收敛为自动识别和指定 Parser 两种模式。

该 Feature 是 v0.5 复杂格式扩展的前置条件。后续 PDF、PPTX、XLSX 和 OCR 必须复用本 Feature
建立的 DocType、Extractor、Parser 和路由快照契约。

## 3. 背景与问题

当前系统存在四种用户路由方式：自动识别、覆盖文档类型、覆盖 Profile、指定 Parser + Profile。
其中 `document_type` 表示业务分类，`parser_id` 表示物理格式解析器，Profile 表示业务处理方式。
这些概念在 API 和 Web 中同时暴露，用户难以区分文件格式、物理解析器与业务解析策略。

本 Feature 将 DocType 固定为物理文件格式，将现有物理 Parser 重命名为 Extractor，并将
`generic`、`job-guide` 升级为业务 Parser，从契约层消除 Profile。

## 4. 功能范围

- 定义 `doc_type`、`extractor_id`、`parser_id` 的职责和机器标识规则。
- 将 DocType 限定为服务端根据文件扩展名确定的物理格式。
- 将现有 `text`、`markdown`、`docx` 物理解析实现纳入 Extractor 注册表。
- 将现有 `generic`、`job-guide` 业务处理实现纳入 Parser 注册表。
- 建立 DocType、Extractor、Parser 的能力矩阵与确定性兼容校验。
- 将自动分类的输出改为业务 Parser 推荐结果。
- 将用户覆盖方式收敛为自动识别和指定 Parser。
- 替换解析任务创建 API、Worker 路由、重试和路由快照契约。
- 更新 Web 路由控制和路由详情展示。
- 增加共享契约、Router、API、Worker 和 Web 测试。

## 5. 非目标范围

- 在本 Feature 中实现 PDF、PPTX、XLSX 或 OCR Extractor。
- 允许用户手动覆盖 DocType 或 Extractor。
- 保留旧 document_type/Profile/Parser 组合覆盖入口。
- 兼容或迁移 v1 路由快照和旧请求字段。
- 重构与解析路由无关的上传、入库、问答或页面布局。

## 6. 领域模型

### 6.1 DocType

DocType 只描述文件的物理格式：

| DocType | 文件扩展名 |
| --- | --- |
| `txt` | `.txt` |
| `md` | `.md`、`.markdown` |
| `docx` | `.docx` |

DocType 由服务端根据上传版本的原始文件名确定。请求体和 Web 表单不得提供 DocType 覆盖能力。

### 6.2 Extractor

Extractor 负责将特定物理格式转换为格式无关的提取结果，不负责业务语义组织：

| Extractor | 支持 DocType | 职责 |
| --- | --- | --- |
| `text` | `txt` | 文本编码校验和内容提取 |
| `markdown` | `md` | Markdown 内容和结构提取 |
| `docx` | `docx` | DOCX 文本、结构、表格和媒体提取 |

Extractor 通过 `extractor_id` 标识，并声明支持的 DocType、提取能力和组件版本。

### 6.3 Parser

Parser 负责在 Extractor 输出之上进行业务语义处理：

| Parser | 支持 DocType | 行为 |
| --- | --- | --- |
| `generic` | `txt`、`md`、`docx` | 保留通用内容结构，不施加特定业务模板 |
| `job-guide` | `docx` | 按作业指导书语义组织章节和产物 |

Parser 通过 `parser_id` 标识，并声明支持的 DocType、所需提取能力、输出语义和组件版本。
新模型不再包含 Profile。

## 7. 路由模式与数据流

### 7.1 自动识别

```text
original filename
  -> derive doc_type
  -> select extractor
  -> classify recommended parser
  -> fallback to generic when confidence is insufficient
  -> validate capability matrix
  -> extract and parse
```

TXT 和 Markdown 始终选择 `generic`。DOCX 可以根据分类结果选择 `generic` 或 `job-guide`。

### 7.2 指定 Parser

```text
original filename + parser_id
  -> derive doc_type
  -> select extractor
  -> validate requested parser
  -> extract and parse
```

用户指定 Parser 时不再执行自动 Parser 选择，但仍执行完整能力校验。TXT 或 Markdown 指定
`job-guide` 必须返回受控的路由错误。

### 7.3 重试

普通重试复用原任务 v2 快照中的 DocType、Extractor 和 Parser 决策，不重新分类。若原组件已不可用，
任务必须返回明确错误，不得静默改用其他 Parser。

## 8. 公共接口

### 8.1 创建解析任务

自动识别请求：

```json
{}
```

指定 Parser 请求：

```json
{
  "parser_id": "job-guide"
}
```

请求模型只包含可选业务 `parser_id`。以下字段不再接受：

- `document_type`；
- `profile`；
- `doc_type`；
- `extractor_id`；
- 表示物理提取器的旧 `parser_id` 值，如 `docx`、`markdown`、`text`。

非法字段、未知 Parser 或不兼容组合返回 4xx，并使用稳定错误代码表达请求无效或能力不兼容。

### 8.2 路由快照 v2

新快照至少包含以下信息：

```json
{
  "schema_version": "2",
  "doc_type": "docx",
  "extractor": {
    "extractor_id": "docx",
    "version": "..."
  },
  "parser": {
    "parser_id": "job-guide",
    "version": "...",
    "source": "classifier",
    "confidence": 0.95,
    "evidence": []
  },
  "routing": {
    "router_version": "...",
    "validated_by": []
  }
}
```

`parser.source` 使用受控值区分自动分类、低置信度回退和用户指定。具体错误枚举、版本字符串和
`validated_by` 内容由后续 task 固化，但不得改变上述层次和字段职责。

## 9. Web 交互

`DocumentParseRecordsPanel.vue` 只提供两个模式：

1. 自动识别：不提交 `parser_id`。
2. 指定 Parser：只提交用户选择的业务 `parser_id`。

界面根据当前文档版本的文件扩展名只读展示 DocType，并按能力矩阵过滤 Parser：

- TXT：仅“通用”；
- Markdown：仅“通用”；
- DOCX：“通用”或“作业指导书”。

路由详情展示 DocType、Extractor、Parser、Parser 选择来源和组件版本，不再展示 Profile、旧业务
document_type 或 override_mode。

## 10. 兼容边界

- 旧 API 请求字段直接停止支持，不提供双写或过渡期映射。
- v1 路由快照不迁移，新代码不承担 v1 快照的展示和重试兼容。
- 历史解析任务需要由部署方清理或重新解析。
- 数据库 JSON 列可以继续承载 v2 快照；如后续 task 发现存在依赖旧字段的关系型列，再单独定义迁移。
- README、架构文档和 OpenAPI 必须随代码 task 同步更新，不能继续将 Profile 描述为公共路由概念。

## 11. 建议 Task 拆分

本 Feature 进入 ready 前，建议按以下最小闭环拆分 task：

1. 定义 DocType、Extractor、Parser 标识、协议和能力注册表。
2. 重构分类器、Router、Worker 和 v2 路由快照。
3. 替换解析任务 API 契约、校验和错误响应。
4. 重构 Web 双模式控制和路由详情展示。
5. 完成跨格式回归、文档同步和 Feature 验收。

task 编号必须在 `docs/task/v0_5/` 中从 `001` 开始，并同步创建 v0.5 mapping。

## 12. 验收标准

- DocType、Extractor、Parser 在共享契约、API、Worker、Web 和文档中具有一致语义。
- 系统不再使用 Profile 作为业务解析路由概念。
- DocType 只能由服务端根据文件格式确定，客户端不能覆盖。
- 自动识别和指定 Parser 均生成合法、可审计的 v2 路由快照。
- API 只接受可选业务 `parser_id`，拒绝旧字段、未知值和不兼容组合。
- TXT、Markdown 只能使用 `generic`，DOCX 可使用 `generic` 或 `job-guide`。
- 重试复用原任务路由决策，不因分类器变化产生漂移。
- Web 只展示两个路由模式，并按 DocType 过滤 Parser 选项。
- 共享契约、Router、API、Worker 和 Web 的相关测试全部通过。
- Feature 002–007 可以在不重新设计路由模型的前提下新增 DocType、Extractor 和 Parser 能力。

## 13. 风险与限制

- 这是破坏性公共契约变更，历史任务展示和重试会失效。
- `parser_id` 的语义从物理提取器改为业务 Parser，所有跨层使用点必须一次性迁移。
- 分类结果从业务 document_type 改为 Parser 推荐后，质量数据集和审计字段需要同步调整。
- Feature 未完成前不应并行实现新的复杂格式，以免形成两套路由模型。

## 14. 后续建议

设计确认后创建 v0.5 mapping 和五个 task，将 Feature 状态从 `draft` 更新为 `ready`，再从 `dev`
创建或切换到 `feature/v0.5_doctype_parser_routing` 执行。完成本 Feature 后再启动复杂格式契约与
具体格式 Extractor 的开发。
