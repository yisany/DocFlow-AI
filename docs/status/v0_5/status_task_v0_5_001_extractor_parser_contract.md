# Status：Task 001 Extractor 与 Parser 契约

- 状态：done
- 执行分支：`feature/v0.5_doctype_parser_routing`
- 关联 task：`docs/task/v0_5/task_v0_5_001_extractor_parser_contract.md`
- 生成时间：2026-07-02

## 执行摘要

新增 ExtractorCapability、ParserCapability、ParserProcessor、ParserSelection 等契约；物理格式注册表改为 ExtractorRegistry，generic/job-guide 改为业务 Parser 能力。

## 测试结果

- 路由相关窄测试：49 passed。
- Ruff：通过。

## 遗留问题

DOCX 转换流水线内部仍保留 `profile` 参数名作为实现细节，不再进入公共 API、共享路由契约或快照。
