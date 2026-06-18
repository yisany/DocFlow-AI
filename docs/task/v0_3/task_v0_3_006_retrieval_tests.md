# Task 006：检索适配测试收口

## 1. 文档信息

- 版本：v0.3
- Task 编号：006
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_002_retrieval_adapter.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 预期 status：`docs/status/v0_3/status_task_v0_3_006_retrieval_tests.md`

## 2. 分支要求

创建或切换到 `feature/v0.3_retrieval_adapter`，完成后停留在该分支；不自动合并、发布或删除分支。

## 3. 任务目标

补齐检索客户端与归一化服务的组合测试，确认成功、空结果、远端错误和无效响应行为稳定。

## 4. 背景说明

Feature 002 是后续回答生成的边界，必须用替身验证上层不依赖真实 RAGFlow 服务。

## 5. 修改范围

- `tests/test_ragflow_retrieval.py`
- `tests/test_retrieval_service.py`
- 必要的测试 fixture 或假客户端

## 6. 不允许修改范围

- 不改业务实现，除非测试暴露当前 feature 范围内的缺陷。
- 不访问真实网络服务。
- 不增加 Web 或 SSE 测试。

## 7. 实施步骤

1. 确认 Task 004 和 Task 005 已完成。
2. 梳理检索成功、空结果、远端错误、超时、无效响应和缺失字段场景。
3. 增加假客户端或假传输层测试。
4. 修复本 feature 内暴露的小问题。
5. 运行检索相关测试。
6. 生成对应 status 文档。

## 8. 验收标准

- 检索适配测试不依赖真实 RAGFlow。
- 成功结果可形成上下文和引用。
- 空结果和错误结果有稳定行为。
- 所有测试结果写入 status。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_ragflow_retrieval.py tests/test_retrieval_service.py`

## 10. 交付物

- 检索适配测试。
- 必要的小范围修复。
- `docs/status/v0_3/status_task_v0_3_006_retrieval_tests.md`。

## 11. 注意事项

- 如测试命令因文件名差异调整，必须在 status 中说明。
- 不得为通过测试而弱化错误处理。
