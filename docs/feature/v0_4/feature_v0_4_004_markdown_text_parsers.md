# Feature 004：Markdown 与 TXT Parser

## 1. 文档信息

- 版本：v0.4
- Feature 编号：004
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 推荐分支：`feature/v0.4_markdown_text_parsers`

## 2. 功能目标

接入 Markdown 和 TXT 的 Probe、Parser 与统一路由流程，用轻量格式验证架构扩展性。

## 3. 功能范围

- Markdown 标题、列表、表格和本地资源引用提取。
- TXT 受控编码解码、段落顺序与乱码检测输入。
- 两种格式默认 `generic`，高置信度时允许提出 `job_guide` 分类建议。
- 输出统一 ExtractedDocument 和 ParseResult。

## 4. 非目标范围

- 不支持任意 Markdown 方言和任意未知编码。
- 不下载远程图片或链接。
- 不新增复杂业务 Profile。

## 5. 设计方案

两类 Parser 声明真实细粒度 Capability。Probe 只读取受控样本；Parser 执行完整提取；Generic Processor 负责保留结构和基础分块提示。

## 6. 涉及模块

- 新增轻量格式 Parser 包或现有 packages 下等价适配层
- `packages/document_parser/`
- Worker 默认注册表
- `tests/`

## 7. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| 014 | `docs/task/v0_4/task_v0_4_014_markdown_preflight_parser.md` | Markdown Probe/Parser | draft |
| 015 | `docs/task/v0_4/task_v0_4_015_text_preflight_parser.md` | TXT Probe/Parser | draft |
| 016 | `docs/task/v0_4/task_v0_4_016_lightweight_format_contract_tests.md` | 跨格式契约测试 | draft |

## 8. 依赖关系

- 前置：Feature 001、002 的 Generic Processor、Feature 003 Router。
- 后续：Feature 005–007。

## 9. 验收标准

- Markdown/TXT 走统一分类和路由，不复制任务流程。
- 未高置信度识别时稳定进入 generic。
- 编码、损坏输入和本地资源策略具有明确错误。

## 10. 风险

- Markdown 方言和 TXT 编码误判需要明确支持矩阵和 fixtures。
