# v0.0 Baseline：DOCX 解析基础

## 1. 文档信息

- 版本：v0.0
- 状态：done
- 创建时间：2026-06-15
- 最后更新：2026-06-15
- 关联 mapping：`docs/mapping/v0_0_mapping.md`（待创建）

## 2. 版本目标

建立格式无关的文档解析协议，将现有 DOCX 转换能力接入 DocFlow AI，使调用方能够通过统一接口完成一次离线 DOCX 解析并获得标准化产物清单。

## 3. 背景与问题

项目初始化阶段需要先验证核心解析能力，避免后续 API、异步任务和知识库流程直接依赖历史 CLI、固定路径或特定运行环境。

## 4. 版本范围

- 定义 `DocumentParser`、`ParseOptions` 和 `ParseResult` 等格式无关协议与模型。
- 在 `packages/docx_parser` 中提供 `DocxParser.parse()` 适配实现。
- 生成 Markdown、JSON、图片和 ZIP 等本地产物。
- 隔离历史 CLI、固定路径和散落的环境变量依赖。
- 使用离线测试验证主要解析流水线和适配器行为。

## 5. 非目标范围

- 文件上传和文档管理 API。
- 数据库持久化和任务状态管理。
- Celery 业务任务。
- Web 端真实业务操作。
- RAGFlow 真实网络调用和知识库问答。

## 6. 设计原则

- 解析协议保持格式无关。
- 解析器不依赖 API 路由，也不直接写数据库。
- 产物通过统一模型返回，具体存储和业务编排交给上层。
- 测试不依赖外部网络服务。

## 7. Feature 拆分

| Feature | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Feature 001 | `docs/feature/v0_0/feature_v0_0_001_parser_contract.md` | 建立统一解析协议和结果模型 | 待补充 |
| Feature 002 | `docs/feature/v0_0/feature_v0_0_002_docx_parser_adapter.md` | 接入 DOCX 转换流水线 | 待补充 |
| Feature 003 | `docs/feature/v0_0/feature_v0_0_003_parser_regression_tests.md` | 覆盖主要离线解析行为 | 待补充 |

## 8. 关键设计

```text
Caller
  -> DocumentParser protocol
  -> DocxParser adapter
  -> local conversion pipeline
  -> ParseResult and artifact metadata
```

解析器只负责转换和返回产物信息，不承担上传、数据库记录、任务状态和外部知识库调用。

## 9. 验收标准

- 可通过统一解析器接口完成一次 DOCX 转换。
- 返回值符合统一 `ParseResult` 模型。
- 可生成 Markdown、JSON、图片和 ZIP 产物。
- 解析器核心测试可在无 PostgreSQL、Redis 和外部网络的环境运行。

## 10. 风险与限制

- 当前产物只保存在本地文件系统，尚无生命周期管理。
- 尚未通过异步任务隔离耗时解析过程。
- DOCX 解析质量仍受 LibreOffice、文档结构和可选 LLM 配置影响。

## 11. 后续建议

进入 v0.1，完成上传、持久化、异步解析、API 和 Web 工作台组成的用户闭环。
