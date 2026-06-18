# Task 004：RAGFlow 检索客户端

## 1. 文档信息

- 版本：v0.3
- Task 编号：004
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_002_retrieval_adapter.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 预期 status：`docs/status/v0_3/status_task_v0_3_004_ragflow_retrieval_client.md`

## 2. 分支要求

创建或切换到 `feature/v0.3_retrieval_adapter`，完成后停留在该分支；不自动合并、发布或删除分支。

## 3. 任务目标

扩展 `packages/ragflow_client`，增加知识库检索请求、响应模型和客户端协议方法。

## 4. 背景说明

问答生成需要从已入库知识库检索上下文，但外部 API 细节必须继续封装在 RAGFlow 适配层之后。

## 5. 修改范围

- `packages/ragflow_client/src/ragflow_client/`
- `tests/test_ragflow_client_*.py` 或新增检索客户端测试

## 6. 不允许修改范围

- 不实现回答生成。
- 不实现 API 路由或 Web。
- 不访问真实 RAGFlow 服务。
- 不把 RAGFlow 原始响应直接暴露给上层。

## 7. 实施步骤

1. 阅读现有 RAGFlow client、transport、models 和 tests。
2. 定义检索请求、命中结果和响应模型。
3. 扩展客户端协议和 HTTP client 方法。
4. 复用现有鉴权、超时、错误转换和假传输层测试方式。
5. 记录基于的 RAGFlow 检索接口假设。
6. 生成对应 status 文档。

## 8. 验收标准

- 客户端提供明确的检索方法。
- 请求构造、鉴权、超时和响应解析复用既有边界。
- 测试覆盖成功、远端错误和无效响应。
- 上层不需要拼接 RAGFlow URL 或 Header。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_ragflow_client_mock.py tests/test_ragflow_client_errors.py`

## 10. 交付物

- RAGFlow 检索客户端能力。
- 客户端测试。
- `docs/status/v0_3/status_task_v0_3_004_ragflow_retrieval_client.md`。

## 11. 注意事项

- 只增加问答检索需要的最小方法，不封装全部 RAGFlow API。
- 日志和错误信息不得输出 token。
