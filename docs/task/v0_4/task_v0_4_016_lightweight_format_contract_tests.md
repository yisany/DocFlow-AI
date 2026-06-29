# Task 016：轻量格式契约测试

## 1. 文档信息
- 版本：v0.4
- Task 编号：016
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_004_markdown_text_parsers.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_016_lightweight_format_contract_tests.md`

## 2. 分支要求
使用 `feature/v0.4_markdown_text_parsers`。

## 3. 任务目标
验证 Markdown/TXT 与 DOCX 共享协议、generic 行为、分类路由和标准产物边界。

## 4. 修改范围
- Markdown/TXT 共享契约测试
- 格式 fixtures
- Parser Registry 测试

## 5. 不允许修改范围
- 不调用外部服务。
- 不为通过测试复制上传或 Worker 业务分支。

## 6. 实施步骤
1. 复用 Parser/Processor 契约测试套件。
2. 验证 Probe 边界与临时资源清理。
3. 验证 generic 默认和 job_guide 建议回退。
4. 验证 Block 顺序、定位和资源引用。
5. 验证不支持格式与编码错误。

## 7. 验收标准
- 三种格式遵循同一公共契约。
- Markdown/TXT 不要求复杂专属 Profile。
- 错误与警告均使用共享模型。

## 8. 测试要求
- 运行 Markdown/TXT Parser 测试
- `python -m pytest tests/test_document_parser.py tests/test_parser_registry.py`
- `python -m ruff check .` 的相关后端范围

## 9. 交付物
跨格式契约测试、fixtures 和 status。
