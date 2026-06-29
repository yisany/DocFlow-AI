# Task 015：TXT Probe、编码与 Parser

## 1. 文档信息
- 版本：v0.4
- Task 编号：015
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_004_markdown_text_parsers.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_015_text_preflight_parser.md`

## 2. 分支要求
使用 `feature/v0.4_markdown_text_parsers`。

## 3. 任务目标
新增 TXT Probe/Parser，限定支持编码并保持段落顺序和来源跨度。

## 4. 修改范围
- 新增 `packages/text_parser/`
- Worker Parser 注册
- TXT 编码 fixtures 与测试

## 5. 不允许修改范围
- 不承诺任意未知编码无损识别。
- 不把疑似乱码静默当作正常结果。

## 6. 实施步骤
1. 定义 UTF-8 等明确支持编码和 BOM 行为。
2. Probe 读取有界样本并检测解码错误。
3. Parser 生成段落 Block、order_index 和 source_span。
4. 注册 paragraphs 等真实 Capability。
5. 覆盖空文件、非法字节和疑似乱码。

## 7. 验收标准
- 支持编码稳定生成 ExtractedDocument。
- 不支持或错误编码产生 check_file_encoding 动作。
- 默认进入 generic。

## 8. 测试要求
- 新增 TXT Parser 测试
- `python -m pytest tests/test_parser_registry.py`
- `python -m ruff check packages/text_parser packages/document_parser/src apps/worker/src tests`

## 9. 交付物
TXT 包、编码策略、fixtures、测试和 status。
