# Feature 001：复杂格式提取公共契约

## 1. 文档信息

- 版本：v0.6
- Feature 编号：001
- 状态：ready
- 关联 baseline：`docs/baseline/v0_6_baseline.md`
- 关联 mapping：`docs/mapping/v0_6_mapping.md`
- 推荐分支：`feature/v0.6_complex_extraction_contract`

## 2. 功能目标

在不绑定 PDF、PPTX、XLSX 或 OCR 实现的前提下，固化复杂格式 Extractor 接入时共同使用的
能力声明、来源定位、warning、降级和资源限制语义。

## 3. 功能范围

- 盘点并复用现有 `ExtractedDocument`、block、table、media 和 `SourceLocation`。
- 补齐复杂格式真正需要且已有消费者的 `ExtractionCapability` 值。
- 定义稳定、机器可判断的提取 warning 结构或受控代码，保留可读说明。
- 定义成功、部分成功和失败的边界；失败继续使用受控 pipeline error。
- 定义 Extractor 可声明的资源限制字段及其校验规则，不在本 Feature 选择格式专属默认值。
- 为公共契约增加序列化、非法输入和兼容性测试。

## 4. 非目标范围

- 实现任何具体复杂格式 Extractor。
- 引入外部二进制、OCR 服务或网络调用。
- 修改上传 API、Web 页面或数据库结构。
- 为未知未来需求建立插件框架或通用工作流引擎。

## 5. 设计约束

- 格式专属信息优先放入已有 JSON-safe metadata，不新增 PDF/PPTX/XLSX 专属核心模型。
- `SourceLocationKind.PAGE`、`SLIDE`、`WORKSHEET_RANGE` 已能承载主要来源定位，不重复建模。
- warning 必须稳定可测试；不得要求调用方解析自由文本判断业务分支。
- 资源限制配置必须显式校验正数和边界关系，密钥不得进入模型、快照或日志。
- v0.5 的 DocType、Extractor、Parser 和 v2 路由快照语义保持不变。

## 6. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 001 | `docs/task/v0_6/task_v0_6_001_complex_extraction_contract.md` | 实现并测试最小公共契约 | ready |

## 7. 验收标准

- 公共模型足以表达页面、幻灯片、工作表区域、表格、媒体和受控 warning。
- 能力与限制字段具有明确类型、校验、序列化行为和单元测试。
- 不引入具体格式依赖、网络依赖、数据库迁移或未使用的抽象层。
- DOCX、Markdown、TXT 现有契约测试无回归。

## 8. 风险与限制

- 具体格式开发可能发现新增 metadata 需求；只有跨格式稳定需求才能提升为核心字段。
- 资源阈值由各具体格式 Feature 决定，本 Feature 只定义公共表达和校验方式。
