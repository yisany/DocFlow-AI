# Task 005：检索结果归一化

## 1. 文档信息

- 版本：v0.3
- Task 编号：005
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_002_retrieval_adapter.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 预期 status：`docs/status/v0_3/status_task_v0_3_005_retrieval_normalization.md`

## 2. 分支要求

创建或切换到 `feature/v0.3_retrieval_adapter`，完成后停留在该分支；不自动合并、发布或删除分支。

## 3. 任务目标

实现检索服务，将 RAGFlow 检索命中转换为回答上下文和可持久化引用。

## 4. 背景说明

回答编排和 Web 引用展示需要稳定内部结构，不能依赖 RAGFlow 原始字段。

## 5. 修改范围

- `apps/api/src/docflow_api/services/`
- `apps/api/src/docflow_api/schemas/` 或 `packages/shared/`（仅在需要共享类型时）
- `tests/` 中检索归一化测试

## 6. 不允许修改范围

- 不实现 LLM 调用。
- 不实现 SSE 或 Web。
- 不保存引用到数据库，除非复用 Feature 001 服务测试需要。
- 不新增真实网络依赖。

## 7. 实施步骤

1. 确认 Task 004 已完成。
2. 定义内部检索上下文和引用字段。
3. 实现检索服务，封装知识库 ID、问题和检索参数。
4. 处理缺失字段、空结果和错误转换。
5. 增加单元测试。
6. 生成对应 status 文档。

## 8. 验收标准

- 检索命中可转换为排序稳定的上下文片段。
- 引用包含文档、章节、片段、外部 ID、score 等可用字段。
- 空结果不导致未捕获异常。
- 错误语义可被回答编排识别。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_retrieval_service.py`

## 10. 交付物

- 检索归一化服务。
- 服务测试。
- `docs/status/v0_3/status_task_v0_3_005_retrieval_normalization.md`。

## 11. 注意事项

- 引用片段可截断但不得改变原文含义。
- 不要将外部服务原始大响应长期持久化。
