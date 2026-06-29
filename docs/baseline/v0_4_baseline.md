# v0.4 Baseline：文档分类与多策略解析架构

## 1. 文档信息

- 版本：v0.4
- 状态：draft
- 创建时间：2026-06-15
- 最后更新：2026-06-29
- 关联 mapping：`docs/mapping/v0_4_mapping.md`

## 2. 版本目标

在继续扩展文件格式前，建立“物理格式识别、文档类型分类、解析路由、格式解析、
Profile Processor、标准产物生成”分层架构，解决同一种文件格式需要根据文档用途采用
不同处理策略的问题。

本版本以现有 DOCX 作业指导书解析能力为迁移样例，并接入 Markdown、TXT 两种轻量格式，
验证以下能力：

- 一个物理格式可以对应多个解析能力或 Profile。
- Parser 负责格式相关的内容提取，Profile Processor 负责业务语义重组。
- 文档分类结果只提供受控的文档类型和能力需求，最终路由由确定性规则完成。
- 所有处理路径继续输出统一产物，并复用现有上传、任务、存储、入库和问答流程。

## 3. 背景与问题

当前 Worker 注册表采用“文件扩展名到唯一 Parser”的一对一映射，DOCX 文件会直接选择
`DocxParser`。但现有 DOCX 流水线实际针对作业指导书设计，默认使用 `job-guide` Profile，
并按作业流程、作业要领、检查要领、安全提示、重要提示和参考规范等固定语义重组内容。

继续接入合同、会议纪要、技术报告等 DOCX 时，仅按扩展名选择 Parser 会把非作业指导书
错误地套入现有结构。反过来，仅依赖 LLM 直接返回 Parser ID，也会带来结果不可控、难以复现、
外部服务失败和错误选择不存在 Parser 等问题。

因此，v0.4 不只增加 Markdown 和 TXT Parser，还必须先补齐文档预检、分类、路由、
格式提取与业务处理之间的边界，为 v0.5 的 PDF、PPTX、XLSX 和 OCR 能力提供稳定入口。

## 4. 术语与职责

### 4.1. Format Detector

识别文件的物理格式并执行基础合法性校验。判断依据包括受控扩展名、MIME 类型和必要的
内容签名，不信任单一客户端字段。

### 4.2. Preflight Probe

在正式解析前执行有资源上限的轻量提取，生成分类所需的标题、少量正文、标题层级、
表格和图片数量等特征。Probe 不生成正式产物，不默认持久化完整正文。

Probe 按以下优先级采样，`N` 由受控配置和格式能力确定：

1. 文档元数据。
2. 标题样式和多级编号。
3. 目录或前 N 个标题。
4. 前 N 个段落。
5. 表格总数和前 N 个表格的表头。
6. 图片总数及可低成本获得的引用位置。

Probe 不执行全文解析、不抽取全部图片、不执行 OCR、不生成最终 Markdown，也不写入正式解析
产物目录。Probe 使用隔离的临时资源；失败后清理临时数据，并按路由回退规则继续或明确失败，
不得污染后续 Parser 的输入和输出。

### 4.3. Document Classifier

根据预检特征输出受控文档类型、置信度、分类来源和证据。默认使用本地确定性规则；
规则无法可靠判断时，可在显式启用和配置完整的情况下调用 LLM 分类适配器。

Classifier 不直接实例化 Parser，也不得返回注册表之外的任意实现名称。

### 4.4. Parser Router

结合物理格式、文档类型、所需能力、用户显式配置和已注册能力，确定 Parser 与 Profile。
路由结果必须可验证、可持久化、可复现。

### 4.5. Parser

负责物理格式相关的读取和提取，例如 DOCX 段落、表格和图片，或 TXT 编码解码。
Parser 不包含合同、作业指导书等特定业务结构判断。

### 4.6. Profile Processor

消费格式无关的标准化提取结果，按文档用途执行章节组织、字段提取、清洗、知识库分块和
语义增强。`job-guide` 是本版本首个正式 Profile。

Processor 决定内容如何组织，不决定任意输出文件格式。Markdown、JSON、图片清单和 ZIP
等产物仍由统一产物契约和 Writer 生成。

### 4.7. Profile Registry

集中注册 Profile Processor 及其能力声明，描述其支持的文档类型、依赖的提取能力、输出语义、
兼容格式和版本。Profile Registry 与 Parser Registry 同为一等扩展点，Router 必须同时校验
Parser 的输出能力和 Profile Processor 的输入要求，不能只按 Profile 名称完成选择。

### 4.8. 机器标识命名规范

跨 API、数据库、配置、注册表、Worker 和 Web 使用的机器标识必须采用统一命名，不得混用
snake_case、kebab-case、camelCase 或无分隔符写法：

- `document_type` 使用 snake_case，例如 `job_guide`、`meeting_minutes`。
- `profile` 使用 kebab-case，例如 `job-guide`、`meeting-minutes`、`kb-article`。
- `parser_id` 使用 kebab-case，例如 `docx`、`pdf-ocr`、`xlsx-table`。

建议校验模式如下，最终由 Feature 固化为共享校验逻辑：

```text
document_type: ^[a-z][a-z0-9]*(?:_[a-z0-9]+)*$
profile:       ^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$
parser_id:     ^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$
```

机器标识不承载中文名称、展示文案或版本号；展示名称作为独立字段维护，版本通过
`parser_version`、`processor_version` 等字段表达。系统边界对非法标识返回明确错误，不执行
静默大小写转换或分隔符转换，避免不同组件产生不一致映射。

### 4.9. 用户覆盖模式

用户覆盖分为三种受控模式，不能统一解释为“指定 Profile”：

1. `document_type`：用户只覆盖分类结果，Router 继续自动选择兼容的 Parser 和 Profile。
2. `profile`：用户覆盖语义处理策略，系统保留自动分类结果用于审计，并自动选择能力匹配的
   Parser。
3. `parser_profile`：用户同时指定 `parser_id` 和 `profile`，形成强制路由候选；Router 仍必须
   完成格式、能力和兼容性校验。

只提供 `parser_id` 不构成完整路由请求，应返回 4xx。如果请求同时提供 `document_type` 与
Profile，则该 Profile 必须声明支持该文档类型。非法组合不创建 ParseJob。

分类来源与路由覆盖来源分开记录：

- 只覆盖 `document_type` 时，生成 `ClassificationResult.source=user`；Router 仍自动选择，
  `RoutingDecision.source=router`、`override_mode=document_type`。
- 覆盖 `profile` 或 `parser_profile` 时，保留规则或 LLM 的自动分类结果；用户行为只记录在
  `RoutingDecision.source=user_override` 和对应 `override_mode` 中。
- 同时覆盖 `document_type` 与 Profile 时，分类结果记录 `source=user`，路由决策记录
  `source=user_override`，并校验二者兼容性。

### 4.10. Generic Profile

`generic` 是有明确最小语义的安全处理策略，不是“不做处理”，也不得演变为隐式业务 Profile。
它至少必须：

1. 保留原始阅读顺序。
2. 保留可识别的标题层级。
3. 保留表格和媒体在原文中的相对位置。
4. 不生成特定业务章节或空章节占位。
5. 不根据少量关键词强制重写文档结构。
6. 可以生成基础知识库分块提示，但不得添加原文不存在的标题或事实。

Parser 缺少可选结构能力时，Generic Processor 保留其能够获得的信息并写入质量警告，不能伪造
标题、表格、媒体或来源位置。

### 4.11. Parse Quality Checker

在 Profile Processor 之后执行轻量、确定性的质量检查，生成 `ParseQualityReport`。质量报告用于
表达“路由成功但结果是否可用”，覆盖空输出、结构缺失、悬空资源引用、来源定位缺失、疑似乱码
和降级提取等问题，并向 Web 和任务详情提供可审计摘要。

`warning` 和 `degraded` 可以继续生成产物；`failed` 表示结果不可用并使任务失败。
Quality Checker 自身异常使用 `quality_check_failed`，不得与“检查成功但质量为 failed”混淆。
只要 Quality Checker 成功执行，即使 `quality_level=failed`，也必须先将质量报告写入 ParseJob；
是否继续生成标准产物由任务状态和 Artifact Writer 策略决定。

### 4.12. 受控 Capability

`extraction_capabilities` 和 `required_extraction_capabilities` 必须使用共享、版本化的受控枚举，
Parser 和 Profile 不得自由声明字符串。v0.4 首批能力至少区分：

```text
headings
paragraphs
lists
tables_basic
tables_structured
media_ref
media_extract
source_location
source_span
metadata
```

能力声明必须反映真实语义，例如表格仅被转换为纯文本时不能声明 `tables_structured`，只能声明
`tables_basic`；只保留图片引用位置时不能声明 `media_extract`。能力之间不存在隐式包含关系，
除非共享能力契约明确规定并经过版本化测试。

Capability 表达 Parser 是否具备某类提取能力，不表达当前文档是否一定包含对应内容。支持
`media_extract` 的 Parser 遇到无图片文档，或支持 `tables_structured` 的 Parser 遇到无表格文档，
均不构成能力校验失败；实际内容是否异常由 Parse Quality Checker 结合格式和 Profile 判断。

### 4.13. 统一阶段错误

错误至少按以下阶段代码归类：

```text
format_validation_failed
preflight_failed
classification_failed
routing_failed
parser_failed
processor_failed
artifact_write_failed
quality_check_failed
```

统一错误模型包含 `stage`、`code`、`message`、`retryable` 和 `user_action`。`user_action` 使用
受控 `UserAction` 枚举，至少支持 `none`、`reupload_file`、`change_profile`、
`reduce_file_size`、`check_file_encoding`、`contact_admin` 和 `retry_later`，不得依赖自由文本判断
交互行为。错误消息必须
经过脱敏，不包含凭据、绝对存储路径或完整文档正文。可安全回退的阶段异常作为受控 warning
继续执行；没有安全回退时才形成终止错误。API、Worker、数据库和 Web 使用同一错误分类。

## 5. 版本范围

- 定义格式无关的预检结果、分类结果、路由请求、路由决策、Parser/Profile 能力声明和
  标准化提取结果。
- 标准化提取结果必须保留跨文本、标题、表格和媒体的阅读顺序、来源定位及可选来源跨度。
- 将 Parser 注册表从“每个扩展名一个实例”演进为“每个格式可注册多个候选能力”。
- 建立 Profile Registry，支持注册多个 Processor，并校验文档类型、所需提取能力、兼容格式和版本。
- 建立共享机器标识校验规则，统一约束 `document_type`、`profile` 和 `parser_id`。
- 实现确定性的路由优先级、冲突处理、无匹配错误和安全回退行为。
- 为 DOCX、Markdown 和 TXT 实现有资源上限的 Preflight Probe。
- 实现本地规则分类器，至少识别 `job_guide` 和 `generic`；允许后续扩展受控文档类型枚举。
- 提供可选 LLM 分类适配器，只在规则低置信度且功能显式启用时调用。
- 将现有 DOCX 作业指导书专属结构重组迁移为 `job-guide` Profile Processor。
- 提供 `generic` Profile Processor，保留原始语义结构，不强制套用作业指导书章节。
- 增加确定性的 Parse Quality Checker，并在任务详情和 Web 中暴露质量等级、指标和警告。
- 建立受控 Capability 枚举和统一阶段错误模型，供注册表、Router、Worker 与 Web 复用。
- 实现 Markdown Parser 和 TXT Parser，并通过标准化提取结果接入 Processor 与产物流程；两种
  格式默认使用 `generic` 文档类型和 Profile，高置信度规则命中时允许提出受控分类建议。
- 在 ParseJob 中持久化包含规则、注册表、适配器和配置版本的分类与路由快照，保证重试默认
  复用同一决策。
- 扩展 API 和 Web，使用户可查看自动识别结果，并分别执行文档类型覆盖、Profile 覆盖或
  Parser/Profile 成对覆盖。
- 增加分类、路由、Processor、跨格式契约和端到端回归测试。

## 6. 非目标范围

- PDF、PPTX、XLSX、图片、扫描件和 OCR；这些能力保留到 v0.5。
- 在 v0.4 首版支持合同、会议纪要等更多专属 Processor。
- 训练或微调文档分类模型。
- 允许 LLM 生成任意 Parser ID、动态代码、文件路径或执行参数。
- 仅凭文件名或 MIME 类型判断文档用途。
- 对任意未知 TXT 编码进行无损自动判断。
- 为每种格式复制上传、任务、存储、入库或问答流程。
- 允许 Profile 改变公共产物命名和数据契约。

## 7. 设计原则

- 格式识别先于文档分类；文档分类不替代文件合法性校验。
- Parser 处理物理格式差异，Profile Processor 处理业务语义差异。
- 同一个 Parser 可以支持多个 Profile；只有底层提取能力明显不同才新增 Parser。
- Parser Registry 和 Profile Registry 共同构成路由能力目录，二者不得通过实现类硬编码耦合。
- 机器标识使用规范化值贯穿 API、持久化和任务执行，展示名称不得参与路由判断。
- 分类器只输出受控事实和建议，Parser Router 拥有最终选择权。
- 路由优先使用用户显式配置和确定性规则，LLM 仅作为可选补充。
- 低置信度、LLM 不可用或分类失败时必须有明确回退，不得让任务无限等待。
- 路由决策和版本必须持久化；相同输入、配置和规则版本应产生相同选择。
- 分类事实、用户覆盖和最终路由来源分开记录，不能使用单一 `source` 字段混合表达。
- 标准产物契约对格式和 Profile 保持稳定，上层流程不依赖具体实现类。
- `ExtractedDocument` 使用有序 Block 流表达原文结构，Processor 不得依赖并列集合的遍历顺序
  推断标题、表格或媒体上下文。
- 预检和分类设置文本采样、文件大小、处理时间和内存边界。
- 运行时质量检查使用确定性规则并输出结构化报告，部分成功和降级结果不得伪装为完整成功。
- 错误按阶段使用共享代码，是否可重试和是否需要用户操作必须显式表达。
- 测试不得依赖真实 LLM、Redis、RAGFlow 或其他网络服务。

## 8. 关键数据契约

具体字段由 Feature 和 task 评审后确定，但至少需要表达以下语义：

```text
PreflightResult
  format
  content_features
  sampled_text
  warnings

ClassificationResult
  document_type
  confidence
  source                # user / rule / llm / fallback
  evidence
  classifier_version

ParserCapability
  parser_id
  supported_formats
  extraction_capabilities  # controlled ExtractionCapability enum
  supported_options
  parser_version

ProfileCapability
  profile
  supported_document_types
  required_extraction_capabilities  # controlled ExtractionCapability enum
  optional_extraction_capabilities  # controlled ExtractionCapability enum
  output_semantics
  compatible_formats
  is_fallback
  processor_version

RoutingDecision
  parser_id
  profile
  source                  # router / user_override / default / fallback
  reason
  override_mode
  validated_by
  validation_errors
  router_version

RoutingSnapshot
  classification_result
  routing_decision
  selected_parser_version
  selected_processor_version
  parser_registry_version
  profile_registry_version
  capability_schema_version
  classifier_version
  classification_rule_version
  llm_adapter_version
  llm_prompt_version
  router_version
  config_version
  created_at

ExtractedDocument
  blocks
    - block_id
    - type                  # paragraph / heading / table / image / list / note
    - text
    - level
    - order_index
    - source_location
    - source_span
    - resource_ref
    - metadata
  tables
  media
  source_metadata
  warnings

ParseQualityReport
  quality_level           # ok / warning / degraded / failed
  metrics
    - text_block_count
    - heading_count
    - table_count
    - media_count
    - empty_output
    - dangling_resource_ref_count
    - missing_source_location_count
  warnings
  failed_checks
  checker_version

PipelineError
  stage
  code
  message
  retryable
  user_action              # controlled UserAction enum
```

`blocks` 是文档阅读顺序的唯一主轴。`order_index` 在单个文档内必须唯一且严格递增，
`block_id` 在一次提取结果内稳定。表格和媒体必须在 `blocks` 中占有对应位置，并通过
`resource_ref` 引用 `tables` 或 `media` 中的明细，避免将资源顺序与资源内容重复存储。

`source_location` 表达 Block 在原文件中的可追溯位置，例如页码、段落索引、表格索引、
工作表与单元格区域、幻灯片编号等；`source_span` 表达可获得时的字符或节点范围。两者均应
使用受控、格式无关的定位契约，并允许在 metadata 中保存必要的格式扩展，不得保存不受控的
本地绝对路径。无法获得精确页码时可以保留段落或节点级定位，但不得伪造位置。

Profile Processor 必须基于 Block 顺序和来源定位完成标题归属、图片上下文绑定、表格前后文
绑定、章节切分和知识库 chunk 边界判断，不能只依赖纯文本拼接结果。

例如 `job-guide` Profile 至少需要表达：

```text
profile: job-guide
supported_document_types: [job_guide]
required_extraction_capabilities: [headings, paragraphs, tables_structured, media_ref, media_extract, source_location]
output_semantics: [procedure_steps, quality_standards, safety_notes, references]
compatible_formats: [docx]
is_fallback: false
```

`generic` Profile 的最低能力声明为：

```text
profile: generic
supported_document_types: [generic]
required_extraction_capabilities: [paragraphs]
optional_extraction_capabilities: [headings, lists, tables_basic, media_ref, source_location, source_span, metadata]
output_semantics: [preserved_reading_order, basic_structure, basic_chunk_hints]
compatible_formats: [docx, markdown, txt]
is_fallback: true
```

`generic` 只强依赖 `paragraphs`。Parser 提供可选能力时，Generic Processor 按能力增强保留结构；
缺少可选能力时写入质量警告，不因此判定路由失败。`is_fallback=true` 允许 Router 在首选 Profile
不可用时选择 `generic`，同时保留原始 ClassificationResult，不把文档类型改写为 `generic`。

Router 只有在 Profile 的 `required_extraction_capabilities` 是 Parser
`extraction_capabilities` 的子集，且物理格式满足 `compatible_formats` 时，才能形成有效组合。
不依赖特定物理格式的 Profile 可以声明受控通配能力；具体表达方式由 Feature 评审确定，
不得通过空值的隐式含义判断兼容性。

`sampled_text` 只用于任务内分类，不默认写入数据库或日志。数据库保存分类标签、置信度、
来源、受控证据代码和最终路由快照，不保存 LLM 凭据或完整 Prompt 内容。

`override_mode` 使用 `none`、`document_type`、`profile` 或 `parser_profile`。`validated_by`
记录参与校验的规则或组件版本；有效 `RoutingDecision.validation_errors` 为空。非法覆盖的错误
通过 4xx 响应返回且不创建 ParseJob，如需审计应进入独立的受控审计记录。

`RoutingSnapshot` 保存影响决策复现的版本信息。未调用 LLM 时相关版本字段明确为空；
`config_version` 只保存不含敏感值的版本号或稳定指纹，不保存凭据和完整配置内容。

`ParseQualityReport` 在 Quality Checker 成功执行后写入 ParseJob 质量摘要，包括
`quality_level=failed` 的情况；在 Artifact Writer 被允许且写入成功时再生成标准 JSON 产物。
质量指标是跨格式最小集合，格式或 Profile 专属指标只能放入受控扩展字段。

## 9. 路由优先级与回退

最终路由按以下优先级执行：

1. 按 `override_mode` 解释并校验用户显式覆盖。
2. 本地规则分类达到配置的置信度要求。
3. 可选 LLM 分类达到配置的置信度要求。
4. 分类未启用、失败或低置信度时，使用通过能力校验的业务空间或系统默认 Profile。
5. 当前格式支持的 `generic` Profile。
6. 没有安全回退时返回明确的不支持错误。

置信度阈值必须通过受控样例评估确定，不在核心代码中散落魔法数字。LLM 超时、配置缺失、
返回非法结构或低置信度时，不影响本地规则路径。业务空间或系统默认 Profile 只作为分类无法
形成有效决策时的回退，不得覆盖达到置信度要求的规则或 LLM 分类结果；默认 Profile 不受当前
Parser 支持时，继续回退到 `generic` 或返回明确的不支持错误。

ParseJob 创建后应保存完整 `RoutingSnapshot`。普通重试复用原分类、Parser/Profile 组合和版本
快照；重新分类或更换 Profile 应作为显式的新操作处理，避免规则、注册表、Prompt 或配置升级后
同一任务静默改变结果。

## 10. 关键流程

```text
Uploaded file
  -> format detection and validation
  -> bounded preflight probe
  -> rule classifier
  -> optional LLM classifier when needed
  -> parser router matches Parser capabilities with Profile requirements
  -> format-specific Parser produces ExtractedDocument
  -> Profile Processor produces normalized semantic content
  -> Parse Quality Checker produces ParseQualityReport
  -> standard artifact writers produce ParseResult
  -> existing artifact, indexing and question-answering workflows
```

作业指导书 DOCX 的目标路径：

```text
DOCX
  -> Docx preflight
  -> document_type=job_guide
  -> parser_id=docx, profile=job-guide
  -> DOCX format extraction
  -> JobGuideProcessor
  -> Markdown + JSON + images + ZIP
```

无法确认用途的 DOCX 不得强制进入 `job-guide`：

```text
DOCX
  -> classification confidence insufficient
  -> parser_id=docx, profile=generic
  -> preserve source structure without job-guide section coercion
```

Markdown 和 TXT 在 v0.4 中必须经过统一分类与路由流程，但首版默认
`document_type=generic, profile=generic`。规则可以在高置信度时识别 `job_guide`；只有存在通过
能力和格式兼容校验的 Profile 时才采用专属 Processor，否则保留分类结果并回退 `generic`。
本版本不要求为 Markdown 或 TXT 实现其他复杂专属 Profile。

## 11. 兼容与迁移要求

- 保持现有 `DocumentParser`、`ParseOptions` 和 `ParseResult` 的外部调用边界，协议演进采用兼容迁移。
- 现有 `parser_id=docx` 保持稳定；作业指导书语义通过 `profile=job-guide` 明确表达。
- 现有 DOCX 作业指导书 fixtures 的正文、图片、知识库和 RAGFlow 产物不得无说明回归。
- 当前硬编码的作业指导书章节规则和 Prompt 应迁入 `JobGuideProcessor` 边界。
- `profile` 必须真正选择 Processor，不得继续只作为元数据标签传递。
- Markdown 和 TXT 接入后，不修改既有上传和任务 URL，除非 Feature 明确评审公共契约变化。
- Markdown 和 TXT 无高置信度分类结果时稳定进入 `generic`，不得因是否启用 LLM 改变默认行为。
- 未识别为作业指导书的 DOCX 默认使用 `generic`，不得输出虚构的作业指导书章节占位内容。

## 12. Feature 拆分

| Feature | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Feature 001 | `docs/feature/v0_4/feature_v0_4_001_classification_routing_contract.md` | 定义预检、分类、能力声明、有序 Block 和路由契约 | draft |
| Feature 002 | `docs/feature/v0_4/feature_v0_4_002_docx_job_guide_profile.md` | 拆分 DOCX 格式提取与 `job-guide`/`generic` Processor，并保留来源顺序与定位 | draft |
| Feature 003 | `docs/feature/v0_4/feature_v0_4_003_classifier_router.md` | 实现规则分类、可选 LLM 分类、双注册表和确定性路由 | draft |
| Feature 004 | `docs/feature/v0_4/feature_v0_4_004_markdown_text_parsers.md` | 接入 Markdown、TXT Parser 和轻量预检 | draft |
| Feature 005 | `docs/feature/v0_4/feature_v0_4_005_routing_persistence_api_web.md` | 持久化路由快照并打通 API、Worker 和 Web | draft |
| Feature 006 | `docs/feature/v0_4/feature_v0_4_006_parse_quality_control.md` | 实现质量检查、质量报告和阶段错误展示 | draft |
| Feature 007 | `docs/feature/v0_4/feature_v0_4_007_multiformat_acceptance.md` | 完成分类质量、跨格式契约和全流程回归 | draft |

### 12.1. Feature 001 Task 拆分约束

Feature 001 后续不得由单个 Task 一次实现。按照 v0.4 版本内从 `001` 重新计数的规则，至少拆为：

1. Task 001：机器标识与受控 Capability 枚举。
2. Task 002：Preflight、Classification、Routing 和统一错误数据模型。
3. Task 003：`ExtractedDocument` 有序 Block、来源定位与资源引用契约。
4. Task 004：Parser/Profile Registry 与能力匹配契约。
5. Task 005：共享契约测试与现有 `DocumentParser` 兼容迁移。

具体文件名、验收边界和后续 Task 编号在创建 mapping、feature 和 task 文档时确定，不在 baseline
中虚构尚未评审的实现路径。

## 13. 验收标准

- DOCX、Markdown 和 TXT 均先完成格式校验，再通过统一路由流程选择 Parser 与 Profile。
- Parser Registry 允许一个格式存在多个候选能力，Profile Registry 允许独立注册多个 Processor；
  两者均能拒绝重复或非法声明。
- API、数据库、配置、注册表、Worker 和 Web 对同一机器标识使用一致值；`document_type`、
  `profile` 和 `parser_id` 分别符合规定的 snake_case 或 kebab-case 规范。
- Capability 使用共享受控枚举；`tables_basic`/`tables_structured`、`media_ref`/`media_extract`
  等不同语义不会被错误视为等价能力。
- Router 只选择 Parser 输出能力满足 Profile 输入要求的组合，并对能力不足、格式不兼容和
  无匹配请求返回明确错误或执行规定的安全回退。
- 规则分类器可在受控样例中区分作业指导书和通用文档，并输出来源、置信度和证据。
- LLM 分类默认关闭；启用后可被替身测试，超时、非法响应和配置错误均有明确回退。
- 作业指导书 DOCX 使用 `docx + job-guide`，现有核心产物和质量行为无回归。
- 非作业指导书 DOCX 不再被强制重组为作业指导书六类章节。
- `generic` 保留阅读顺序、可识别标题层级、表格与媒体相对位置，不生成业务章节占位或虚构标题。
- Markdown 和 TXT 通过统一提取、分类、路由、Processor 和标准产物流程返回 `ParseResult`；
  无高置信度规则结果时均选择 `document_type=generic, profile=generic`。
- DOCX、Markdown 和 TXT 的 `ExtractedDocument.blocks` 均能稳定表达标题、正文、表格和媒体的
  阅读顺序；可定位内容包含受控 `source_location`，表格和媒体引用不存在悬空关系。
- 作业指导书迁移后，标题归属、图片上下文、表格前后文、章节切分和知识库 chunk 边界可由
  有序 Block 与来源定位重建，现有图片、知识库和 RAGFlow 核心产物无回归。
- ParseJob 可查询完整 `RoutingSnapshot`，普通重试复用同一分类结果、Parser/Profile 及版本信息。
- 三种用户覆盖模式均按各自语义执行和记录；`parser_id` 单独覆盖、能力不匹配或文档类型与
  Profile 不兼容时返回明确的 4xx 错误，不进入 Worker 执行。
- 文档类型覆盖、Profile 覆盖和强制路由能分别回答“谁确定文档类型”和“谁改变最终路由”；
  自动分类结果不会因 Profile 覆盖而丢失。
- 每个完成 Processor 的任务生成 `ParseQualityReport`；Web 可展示质量等级、核心指标和警告，
  `warning`/`degraded` 与 `failed` 具有明确不同的任务行为。
- 各阶段错误使用统一结构，前端能够区分格式、预检、分类、路由、Parser、Processor、产物写入
  和质量检查失败，并展示可重试性与所需用户操作。
- API、Worker、存储、入库和问答流程不按格式或 Profile 复制业务分支。
- 单元测试和集成测试不依赖真实外部服务，DOCX 既有测试和跨格式契约测试通过。
- 文档说明支持的格式、文档类型、Profile、分类回退和已知限制。

## 14. 测试与质量要求

- 每个 Probe 至少覆盖正常文件、损坏文件、空内容、采样数量边界和资源上限，并验证不执行
  全文解析、全部图片提取、OCR 或最终 Markdown 生成，失败后不残留正式产物。
- 分类器至少覆盖正确命中、低置信度、冲突证据、LLM 回退和非法响应。
- Router 至少覆盖显式覆盖、规则命中、LLM 命中、默认 Profile 回退、通用回退、候选冲突和
  无匹配错误，并验证默认 Profile 不覆盖达到置信度要求的分类结果。
- 用户覆盖测试分别覆盖 `document_type`、`profile`、`parser_profile`、单独 `parser_id` 和相互
  冲突的组合，并分别断言 Classification 与 Routing 的 `source`、`override_mode`、校验结果和
  4xx 行为。
- Parser/Profile 注册表至少覆盖重复注册、未知能力、Processor 版本和格式兼容性校验；Router
  必须覆盖 Parser 能力不足以满足 Profile 要求的拒绝路径。
- 标识校验至少覆盖合法单词、多单词、大小写、camelCase、混合分隔符、前后分隔符、空值和
  展示名称误用；API、配置加载和注册表必须复用同一组规则。
- 每个 Parser 和 Processor 通过共享契约测试，验证标准化结果和产物边界。
- Capability 契约测试拒绝未知自由字符串，并验证基础表格与结构化表格、媒体引用与媒体提取等
  细粒度能力不会误匹配，同时验证文档不含表格或媒体不会被误判为 Parser 能力不足。
- `ExtractedDocument` 契约测试至少验证 Block ID 唯一性、`order_index` 严格递增、来源定位合法性、
  表格和媒体引用完整性，以及缺少精确页码时的受控降级行为。
- Generic Processor 契约测试验证最小语义，并确认不会生成业务章节占位、虚构标题或事实。
- Quality Checker 测试覆盖空正文、标题缺失、表格或媒体丢失、悬空引用、来源定位缺失、疑似乱码、
  `ok`/`warning`/`degraded`/`failed` 分级、failed 报告持久化以及 Checker 自身失败。
- 统一错误测试覆盖每个阶段代码、脱敏、可重试性、用户操作提示和可回退错误不终止任务的行为。
- `UserAction` 测试拒绝自由字符串，并验证 API 与 Web 只根据受控动作枚举决定交互提示。
- 作业指导书使用固定脱敏 fixtures 建立回归样例，验证关键章节、参数、图片引用和知识库产物。
- 分类质量使用版本化样例集记录准确率和混淆情况；baseline 不规定未经评估的准确率数字。
- 路由快照测试验证规则、Parser/Profile 注册表、Classifier、LLM 适配器与 Prompt、Router 和
  配置版本字段，并验证普通重试不因当前版本变化而重新选择。
- Markdown/TXT 分类测试覆盖 `generic` 默认、高置信度 `job_guide` 建议、兼容 Profile 命中和
  无兼容 Profile 时回退 `generic`。
- 日志不得输出完整采样正文、LLM Prompt、凭据或真实文档内容。

## 15. 风险与限制

- 规则分类可能无法覆盖命名不规范或结构异常的作业指导书，需要保留用户覆盖和通用回退。
- LLM 分类存在成本、延迟、隐私和非确定性风险，因此不能成为默认唯一决策源。
- 抽离现有 DOCX 作业指导书逻辑可能引入产物回归，必须先建立固定样例再迁移。
- 标准化提取模型过度抽象可能丢失格式特有信息，应允许在受控 metadata 中保留必要扩展。
- TXT 编码检测存在误判，需要明确支持编码和失败行为。
- Markdown 方言、本地图片和链接需要明确安全与可访问性策略。
- v0.4 只验证轻量格式和作业指导书/通用 Profile，不代表复杂格式能力已经实现。

## 16. v0.5 前置条件

进入 v0.5 的复杂格式实现前，应至少满足：

- Parser/Profile 双注册表、能力声明和确定性路由契约稳定。
- 受控 Capability 枚举、统一阶段错误和 Parse Quality Report 契约稳定。
- 有序 Block、来源定位、来源跨度和资源引用契约稳定，能够表达页、段落、表格、工作表和
  幻灯片等复杂格式定位语义。
- `job-guide` 与 `generic` Processor 已从 DOCX 物理提取逻辑中分离。
- 分类和路由快照可持久化、查询和复用。
- 新增格式可通过实现 Probe、Parser 和能力声明接入，新增文档用途可通过实现 Profile Processor
  和能力声明接入，二者均无需修改已有业务流程。
- OCR、分页、版面和表格能力可以通过能力声明参与路由。

v0.5 在此基础上接入 PDF、PPTX、XLSX、图片和扫描件，不重新设计另一套格式选择流程。
