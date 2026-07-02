# Task 001：Extractor 与 Parser 契约

## 1. 文档信息

- 版本：v0.5
- Task 编号：001
- 状态：done
- 关联 baseline：`docs/baseline/v0_5_baseline.md`
- 关联 feature：`docs/feature/v0_5/feature_v0_5_001_doctype_parser_routing.md`
- 关联 mapping：`docs/mapping/v0_5_mapping.md`
- 预期 status：`docs/status/v0_5/status_task_v0_5_001_extractor_parser_contract.md`

## 2. 分支要求

在 `feature/v0.5_doctype_parser_routing` 执行，不自动合并。

## 3. 任务目标

用 DocType、Extractor、业务 Parser 替换旧 document_type、物理 Parser、Profile 契约，并建立基础能力矩阵。

## 4. 修改范围

- `packages/document_parser/`
- Parser/Extractor 注册实现
- 对应契约与注册表测试

## 5. 不允许修改范围

- 不实现复杂格式。
- 不修改 API 或 Web。

## 6. 实施步骤

1. 定义 DocType、ExtractorCapability、ParserCapability 和机器标识校验。
2. 将物理解析协议及注册项改为 Extractor 语义。
3. 将 generic/job-guide 处理器改为 Parser 语义。
4. 增加能力矩阵和非法组合测试。

## 7. 验收标准

- `txt/text/generic`、`md/markdown/generic`、`docx/docx/generic|job-guide` 可表达并校验。
- 新公共契约不再包含 Profile。

## 8. 测试要求

- `python -m pytest tests/test_v04_document_contracts.py tests/test_parser_registry.py`
- `python -m ruff check packages/document_parser apps/worker/src/docflow_worker/parsers tests/test_v04_document_contracts.py tests/test_parser_registry.py`
