# Status：Task 015 TXT Probe、编码与 Parser

## 1. 文档信息

- 状态：done
- 关联 task：`docs/task/v0_4/task_v0_4_015_text_preflight_parser.md`
- 执行分支：`feature/v0.4_markdown_text_parsers`
- 生成时间：2026-06-29

## 2. 执行摘要

新增 TXT Probe/Parser，明确支持 UTF-8、UTF-8 BOM 和带 BOM 的 UTF-16 LE/BE；段落保留
阅读顺序、段落定位和字符跨度。

## 3. 验收与测试

- 空文件合法；非法字节和疑似 NUL 乱码返回 `check_file_encoding` 动作。
- 标准 Markdown、Extracted JSON 和可选 ZIP 产物使用共享 Writer。
- 轻量格式矩阵：39 passed；完整测试：346 passed，1 warning；Ruff 通过。

## 4. 分支状态

- 当前分支：`feature/v0.4_markdown_text_parsers`
- 是否已合并 dev：否，等待 Feature 004 提交后按授权合并。
