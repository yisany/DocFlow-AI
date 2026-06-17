# Feature 003：文档入库与索引状态同步

## 1. 文档信息

- 版本：v0.2
- Feature 编号：003
- 状态：done
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 推荐分支：`feature/v0.2_document_indexing_workflow`

## 2. 功能目标

基于已解析的文档版本和 RAGFlow 客户端，将标准化解析产物提交到指定知识库，触发 RAGFlow 解析和向量化，并持续同步入库、解析和索引状态。

## 3. 背景与问题

v0.1 已能生成 Markdown、JSON、图片和 ZIP 产物，但这些产物尚不能进入知识库。用户也无法知道某个文档版本是否已经提交、远端是否解析完成、索引是否成功或失败。

## 4. 功能范围

- 定义可入库文档版本的前置条件，例如解析成功且存在可提交产物。
- 在 Worker 或服务层实现入库任务，调用 RAGFlow 客户端上传解析产物。
- 触发 RAGFlow 解析、切片或向量化流程，首版优先使用 RAGFlow 自身切片能力。
- 同步外部文档状态并转换为 DocFlow 内部入库状态。
- 保存外部 ID、状态快照、错误摘要和更新时间。
- 补充入库流程的单元测试和服务层测试，使用假客户端隔离真实网络。

## 5. 非目标范围

- 不实现 Web 页面和用户操作入口。
- 不实现重新入库、失败重试和版本替换完整策略。
- 不要求增强 `chunks.json` 作为首版强制输入。
- 不实现知识库问答、检索或聊天会话。
- 不依赖真实 RAGFlow 服务运行自动化测试。

## 6. 设计方案

入库流程应作为异步任务或可调度服务执行，API 只负责任务编排和状态查询。Worker 读取本地文档版本与解析产物，调用 `packages/ragflow_client`，并通过 Feature 002 的映射模型持久化状态。

建议流程：

```text
parsed document version
  -> validate indexable artifacts
  -> create indexing record
  -> upload to RAGFlow dataset
  -> trigger parse / indexing
  -> poll or sync external status
  -> update local indexing status
```

解析产物提交格式由 task 结合当前 RAGFlow API 确认，首版优先提交 Markdown 或 RAGFlow 支持的文档文件，不将增强切片作为阻塞条件。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| `apps/worker/` | 修改或新增 | 入库任务、状态同步任务和失败记录 |
| `apps/api/src/docflow_api/` | 修改 | 如需提供编排服务或依赖注入边界 |
| `packages/ragflow_client/` | 修改 | 补充上传、触发解析和状态查询方法 |
| `packages/shared/` | 修改或新增 | 入库任务状态、错误摘要和类型 |
| `tests/` | 修改或新增 | 假客户端驱动的入库流程测试 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 007 | `docs/task/v0_2/task_v0_2_007_indexable_artifact_selection.md` | 定义解析产物入库选择和前置校验 | done |
| Task 008 | `docs/task/v0_2/task_v0_2_008_indexing_worker_task.md` | 实现文档提交、外部 ID 保存和入库任务状态流转 | done |
| Task 009 | `docs/task/v0_2/task_v0_2_009_indexing_status_sync.md` | 实现远端状态查询、转换和本地同步 | done |
| Task 010 | `docs/task/v0_2/task_v0_2_010_indexing_workflow_tests.md` | 补充假 RAGFlow 客户端驱动的流程测试 | done |

## 9. 依赖关系

- 前置 Feature：Feature 001、Feature 002。
- 后续 Feature：Feature 004、Feature 005。
- 阻塞条件：客户端、配置和映射模型未完成前，不应实现真实入库任务。

## 10. 验收标准

- 已解析成功的文档版本可创建入库记录并提交到配置的数据集。
- 成功提交后本地保存 RAGFlow 外部文档 ID。
- 远端解析、索引成功或失败状态可同步为内部状态。
- 失败摘要不包含 token、密钥或完整敏感响应。
- 自动化测试通过假客户端覆盖成功、远端失败、超时和无效状态。

## 11. 风险与限制

- RAGFlow 长时间索引可能导致轮询频率和任务超时策略需要调整。
- 外部状态语义可能无法一一映射到内部状态，需要保留原始状态快照。
- 提交 Markdown 还是原 DOCX 需要结合 RAGFlow 实际 API 和切片效果确认。

## 12. 后续建议

完成后执行 Feature 004，为已存在的失败记录、重复提交和新版本替换补充受控操作。
