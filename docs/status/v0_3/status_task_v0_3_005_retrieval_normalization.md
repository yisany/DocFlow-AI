# Status：Task 005 retrieval_normalization

## 1. 文档信息

- 版本：v0.3
- Task 编号：005
- 状态：done
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_002_retrieval_adapter.md`
- 关联 task：`docs/task/v0_3/task_v0_3_005_retrieval_normalization.md`
- 执行分支：`feature/v0.3_retrieval_adapter`
- 生成时间：2026-06-18

## 2. 执行摘要

新增检索归一化服务，将 RAGFlow 检索命中转换为回答编排可消费的上下文片段和 Feature 001 可持久化的 `CitationInput`。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/api/src/docflow_api/services/retrieval.py` | 新增检索调用、上下文归一化、引用快照裁剪和错误转换 |
| 新增 | `tests/test_retrieval_service.py` | 覆盖成功、空结果、缺失内容、非法请求和客户端错误 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\.venv\Scripts\python -m pytest tests/test_retrieval_service.py` | 通过 | 5 passed |
| `.\.venv\Scripts\python -m pytest tests/test_ragflow_client_mock.py tests/test_ragflow_client_errors.py tests/test_retrieval_service.py tests/test_ragflow_retrieval.py` | 通过 | 44 passed |
| `.\.venv\Scripts\python -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 检索命中可转换为排序稳定的上下文片段 | 是 | 按 rank 和 score 归一排序 |
| 引用包含文档、章节、片段、外部 ID、score 等可用字段 | 是 | `CitationInput` 保存展示字段，外部 ID 与 score 保存在 `source_snapshot` |
| 空结果不导致未捕获异常 | 是 | 返回空 `contexts` 和 `total=0` |
| 错误语义可被回答编排识别 | 是 | RAGFlow 客户端错误统一转换为 `RetrievalServiceError` |

## 6. 遗留问题

- 暂无已知遗留问题。

## 7. 风险与影响

服务层不保存引用到数据库，不调用 LLM，不暴露 RAGFlow 原始大响应；只保留必要外部定位字段和 score。

## 8. 后续建议

后续 Feature 003 可直接消费 `RetrievalResult.contexts` 作为 prompt 上下文，并用 `context.citation` 持久化引用。

## 9. 分支状态

- 当前分支：`feature/v0.3_retrieval_adapter`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
