# v0.2 Baseline：RAGFlow 知识库入库

## 1. 文档信息

- 版本：v0.2
- 状态：draft
- 创建时间：2026-06-15
- 最后更新：2026-06-17
- 关联 mapping：`docs/mapping/v0_2_mapping.md`

## 2. 版本目标

在文档解析闭环稳定后，对接 RAGFlow，将已解析文档提交到指定知识库，并在 DocFlow 中持续跟踪外部文档、解析和索引状态。

## 3. 背景与问题

当前 `packages/ragflow_client` 仅包含配置边界，没有真实请求。解析产物尚不能进入知识库，也没有外部 ID 映射、重新入库和版本替换机制。

## 4. 版本范围

- 在 `packages/ragflow_client` 中封装鉴权、请求、响应和错误转换。
- 管理 RAGFlow 知识库配置，不向 Web 暴露外部服务密钥。
- 建立本地文档版本与 RAGFlow 数据集、文档等外部 ID 的映射。
- 提交解析产物并触发 RAGFlow 解析和向量化。
- 查询和同步入库、解析及索引状态。
- 支持失败重试、重新入库和文档版本替换。
- 提供 DocFlow API 与 Web 入库操作和状态展示。
- 编写 `README.ragflow.md` 配置与联调说明。

## 5. 非目标范围

- 自建向量数据库或替换 RAGFlow 内部索引流程。
- 知识库问答和大模型回答生成。
- 依赖尚未稳定的增强 `chunks.json` 作为首版强制输入。
- 在浏览器中存储 RAGFlow Token 或其他凭据。
- 单元测试访问真实 RAGFlow 服务。

## 6. 设计原则

- 所有 RAGFlow API 细节封装在适配层中。
- DocFlow 领域状态与外部服务状态分开建模并显式转换。
- 外部调用具备超时、错误分类、幂等和可重试策略。
- 首版优先使用 RAGFlow 自身切片能力。
- 自动化测试使用 mock 或假客户端，不依赖真实网络。

## 7. Feature 拆分

| Feature | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Feature 001 | `docs/feature/v0_2/feature_v0_2_001_ragflow_client.md` | 实现 RAGFlow 客户端和错误边界 | draft |
| Feature 002 | `docs/feature/v0_2/feature_v0_2_002_kb_configuration_mapping.md` | 管理知识库配置和外部 ID 映射 | draft |
| Feature 003 | `docs/feature/v0_2/feature_v0_2_003_document_indexing_workflow.md` | 提交文档并同步索引状态 | draft |
| Feature 004 | `docs/feature/v0_2/feature_v0_2_004_reindex_and_version_replace.md` | 支持重试、重新入库和版本替换 | draft |
| Feature 005 | `docs/feature/v0_2/feature_v0_2_005_indexing_workspace.md` | 提供入库 API、Web 操作和联调文档 | draft |

## 8. 关键设计

```text
Parsed document version
  -> DocFlow indexing request
  -> RAGFlow client adapter
  -> external document and indexing job
  -> status synchronization
  -> local mapping and user-visible state
```

外部状态不能直接作为 DocFlow 内部状态枚举使用，避免 RAGFlow 版本变化扩散到 API、数据库和 Web。

## 9. 验收标准

- 已解析文档可提交到配置的 RAGFlow 知识库。
- DocFlow 可保存并查询本地记录与外部 ID 的映射。
- 用户可查看入库、解析、索引成功或失败状态。
- 超时、鉴权失败、远端错误和无效响应具有明确错误结构。
- 失败任务可受控重试，文档新版本可替换旧版本。
- Web 和日志中不出现外部服务密钥。
- 自动化测试不依赖真实 RAGFlow 网络服务。

## 10. 风险与限制

- RAGFlow API 契约和状态模型可能随版本变化。
- 文档替换涉及新旧索引的可见性与一致性窗口。
- 外部服务限流、超时和长时间索引会影响状态同步。
- 首版切片质量主要由 RAGFlow 配置决定。

## 11. 后续建议

进入 v0.3，基于已稳定入库的知识库实现会话、检索、流式回答和引用展示。
