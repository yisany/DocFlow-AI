# Task 014：Markdown Probe 与 Parser

## 1. 文档信息
- 版本：v0.4
- Task 编号：014
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_004_markdown_text_parsers.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_014_markdown_preflight_parser.md`

## 2. 分支要求
使用 `feature/v0.4_markdown_text_parsers`。

## 3. 任务目标
新增 Markdown Probe/Parser，提取标题、段落、列表、基础表格和本地资源引用。

## 4. 修改范围
- 新增 `packages/markdown_parser/`
- Worker Parser 注册
- Markdown fixtures 与测试

## 5. 不允许修改范围
- 不下载远程 URL，不读取受控根目录外的本地资源。
- Probe 不做全文解析或最终产物写入。

## 6. 实施步骤
1. 校验 `.md`/`.markdown` 与受控文本编码。
2. 实现轻量采样和完整 Block 提取。
3. 处理标题、列表、表格和资源引用顺序。
4. 声明真实 Capability 并注册 Parser。
5. 通过 generic 生成标准产物。

## 7. 验收标准
- Markdown 返回合法 ExtractedDocument/ParseResult。
- 默认走 generic，高置信度分类仍经过能力校验。
- 不安全资源引用被明确警告或拒绝。

## 8. 测试要求
- 新增 Markdown Parser 测试
- `python -m pytest tests/test_parser_registry.py`
- `python -m ruff check packages/markdown_parser packages/document_parser/src apps/worker/src tests`

## 9. 交付物
Markdown 包、注册、fixtures、测试和 status。
