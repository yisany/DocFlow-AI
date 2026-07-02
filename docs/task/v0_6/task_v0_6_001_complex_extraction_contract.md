# Task 001：复杂格式提取公共契约

## 1. 文档信息

- 版本：v0.6
- Task 编号：001
- 状态：ready
- 关联 baseline：`docs/baseline/v0_6_baseline.md`
- 关联 feature：`docs/feature/v0_6/feature_v0_6_001_complex_extraction_contract.md`
- 关联 mapping：`docs/mapping/v0_6_mapping.md`
- 预期 status：`docs/status/v0_6/status_task_v0_6_001_complex_extraction_contract.md`

## 2. 分支要求

从 `dev` 创建或切换到 `feature/v0.6_complex_extraction_contract`，完成后停留在该分支；
不自动合并、发布或删除分支。

## 3. 任务目标

基于现有格式无关模型，实现复杂格式 Extractor 接入所需的最小公共能力、受控 warning 和
资源限制契约，为后续 PDF、PPTX、XLSX 和 OCR Feature 提供稳定依赖。

## 4. 修改范围

- `packages/document_parser/` 中能力、提取结果和公共错误相关模型。
- 与上述公共契约直接相关的单元测试。
- 必要的导出和架构说明。

## 5. 不允许修改范围

- 不实现 PDF、PPTX、XLSX、图片或 OCR Extractor。
- 不新增外部依赖、网络调用、数据库迁移、API 字段或 Web 交互。
- 不重构 v0.5 Router、Worker 或现有 Extractor。
- 不为单一格式增加专属核心字段。

## 6. 实施步骤

1. 盘点现有 capability、`ExtractedDocument`、来源定位、quality 和 pipeline error 契约。
2. 仅补充 PDF/PPTX/XLSX/OCR 共同需要且可被后续路由或质量检查消费的能力值。
3. 将 warning 从调用方需解析的自由文本收敛为稳定代码加可选可读信息；保持 JSON-safe。
4. 定义通用资源限制值对象及正数、可选值和边界关系校验，不写入格式默认阈值。
5. 增加构造、非法值、序列化、兼容矩阵和现有格式回归测试。
6. 更新 Feature、mapping，并生成对应 status。

## 7. 验收标准

- 能表达文本、结构、分页、表格、媒体和 OCR 等实际提取能力。
- warning 有稳定机器代码，调用方无需解析自由文本；现有 warning 行为有明确兼容策略。
- 资源限制契约类型明确、不可变、可校验且不包含密钥或运行时状态。
- `ExtractedDocument` 继续保持格式无关，现有来源定位不重复建模。
- 未新增具体格式依赖，DOCX、Markdown、TXT 相关测试无回归。

## 8. 测试要求

- `python -m pytest tests/test_document_parser.py tests/test_v04_document_contracts.py tests/test_parse_quality.py`
- `python -m ruff check packages/document_parser tests/test_document_parser.py tests/test_v04_document_contracts.py tests/test_parse_quality.py`

若实际变更影响其他契约测试，必须补跑对应窄测试；完成前运行后端完整测试和 Ruff。

## 9. 交付物

- 公共契约与导出变更。
- 契约、序列化和回归测试。
- `docs/status/v0_6/status_task_v0_6_001_complex_extraction_contract.md`。
