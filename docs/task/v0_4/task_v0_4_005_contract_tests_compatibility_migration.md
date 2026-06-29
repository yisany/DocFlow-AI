# Task 005：契约测试与兼容迁移

## 1. 文档信息
- 版本：v0.4
- Task 编号：005
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_001_classification_routing_contract.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_005_contract_tests_compatibility_migration.md`

## 2. 分支要求
使用 `feature/v0.4_classification_routing_contract`。

## 3. 任务目标
建立共享契约测试并为现有 DocumentParser、ParseOptions、ParseResult 提供兼容迁移边界。

## 4. 修改范围
- `packages/document_parser/`
- `packages/docx_parser/src/docx_parser/parser.py`（仅兼容适配）
- `apps/worker/src/docflow_worker/parsers/`
- `tests/test_document_parser.py`、`tests/test_parser_registry.py`

## 5. 不允许修改范围
- 不拆分现有 DOCX 业务流水线；留给 Feature 002。
- 不改变现有产物命名或内容。

## 6. 实施步骤
1. 建立 Parser/Processor/Registry 共享契约测试工具。
2. 让现有 DocxParser 继续通过旧调用与新能力契约。
3. 验证 parser_id=docx 和 ParseResult 外部字段稳定。
4. 运行现有解析器与 Worker 回归测试。
5. 记录后续迁移缺口。

## 7. 验收标准
- 现有调用方无需一次性改写。
- 新旧契约测试同时通过。
- 未引入真实 Redis、LLM 或外部服务依赖。

## 8. 测试要求
- `python -m pytest tests/test_document_parser.py tests/test_parser_registry.py tests/test_parse_job_worker.py`
- `python -m ruff check packages/document_parser/src packages/docx_parser/src apps/worker/src tests`

## 9. 交付物
兼容层、共享契约测试和 status。
