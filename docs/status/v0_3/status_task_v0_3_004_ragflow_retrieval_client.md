# Status：Task 004 ragflow_retrieval_client

## 1. 文档信息

- 版本：v0.3
- Task 编号：004
- 状态：done
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_002_retrieval_adapter.md`
- 关联 task：`docs/task/v0_3/task_v0_3_004_ragflow_retrieval_client.md`
- 执行分支：`feature/v0.3_retrieval_adapter`
- 生成时间：2026-06-18

## 2. 执行摘要

扩展 RAGFlow 客户端，新增检索请求、命中和响应模型，并提供 `retrieve()` 方法封装检索 API 调用与响应解析。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `packages/ragflow_client/src/ragflow_client/models.py` | 新增 `RetrievalRequest`、`RetrievalHit`、`RetrievalResponse` |
| 修改 | `packages/ragflow_client/src/ragflow_client/client.py` | 新增 `retrieve()` 方法和检索响应解析 |
| 修改 | `packages/ragflow_client/src/ragflow_client/protocol.py` | 扩展客户端协议 |
| 修改 | `packages/ragflow_client/src/ragflow_client/__init__.py` | 导出检索模型 |
| 修改 | `tests/test_ragflow_client_mock.py` | 覆盖检索请求构造、成功响应和无效响应 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\.venv\Scripts\python -m pytest tests/test_ragflow_client_mock.py tests/test_ragflow_client_errors.py` | 通过 | 35 passed |
| `.\.venv\Scripts\python -m pytest tests/test_ragflow_client_mock.py tests/test_ragflow_client_errors.py tests/test_retrieval_service.py tests/test_ragflow_retrieval.py` | 通过 | 44 passed |
| `.\.venv\Scripts\python -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 客户端提供明确的检索方法 | 是 | `HttpxRagflowClient.retrieve()` 接收 `RetrievalRequest` |
| 请求构造、鉴权、超时和响应解析复用既有边界 | 是 | 继续复用 `HttpTransport` 和 `_handle_object_response()` |
| 测试覆盖成功、远端错误和无效响应 | 是 | mock/error/retrieval 测试覆盖成功、5xx、无效 hits |
| 上层不需要拼接 RAGFlow URL 或 Header | 是 | URL 与 payload 均封装在客户端方法内 |

## 6. 遗留问题

- RAGFlow 检索接口假设为 `POST /api/v1/retrieval`，请求字段包括 `question`、`dataset_ids`、可选 `document_ids`、`top_k`、`similarity_threshold`、`vector_similarity_weight`；响应 `data` 中接受 `chunks` 或 `hits` 列表。

## 7. 风险与影响

新增方法不改变现有入库、文档和解析客户端方法。若 RAGFlow 后续检索字段变化，只需调整 `ragflow_client` 适配层。

## 8. 后续建议

继续使用 Task 005 的检索服务将外部命中转换为 DocFlow 内部上下文和引用。

## 9. 分支状态

- 当前分支：`feature/v0.3_retrieval_adapter`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
