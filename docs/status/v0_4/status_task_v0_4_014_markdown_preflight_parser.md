# Status：Task 014 Markdown Probe 与 Parser

## 1. 文档信息

- 状态：done
- 关联 task：`docs/task/v0_4/task_v0_4_014_markdown_preflight_parser.md`
- 执行分支：`feature/v0.4_markdown_text_parsers`
- 生成时间：2026-06-29

## 2. 执行摘要

新增 UTF-8 Markdown Probe、Parser 和标准产物写入，提取标题、列表、基础表格及媒体引用，
并对远程、绝对路径和父目录资源给出警告且不读取资源。

## 3. 验收与测试

- Probe 受文件、行数和字符数限制，不生成产物。
- `.md`/`.markdown` 注册为规范 `markdown` 格式，默认使用 Generic。
- 轻量格式矩阵：39 passed；完整测试：346 passed，1 warning；Ruff 通过。

## 4. 分支状态

- 当前分支：`feature/v0.4_markdown_text_parsers`
- 是否已合并 dev：否，等待 Feature 004 提交后按授权合并。
