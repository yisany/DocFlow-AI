# Status：Task 007 解析产物入库选择

## 1. 文档信息

- 版本：v0.2
- Task 编号：007
- 状态：done
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_003_document_indexing_workflow.md`
- 关联 task：`docs/task/v0_2/task_v0_2_007_indexable_artifact_selection.md`
- 执行分支：`feature/v0.2_document_indexing_workflow`
- 生成时间：2026-06-17

## 2. 执行摘要

新增解析产物入库选择服务，首版从指定文档版本最新已解析任务中选择 Markdown 产物。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/api/src/docflow_api/services/indexing_workflow.py` | 选择可入库 Markdown 产物并返回本地文件路径 |
| 新增 | `tests/test_indexing_workflow.py` | 覆盖缺失版本、未解析、无 Markdown 和成功选择 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_workflow.py tests/test_indexing_worker.py -q` | 通过 | 13 passed |
| `$env:LLM_ENABLE='False'; .\.venv\Scripts\python.exe -m pytest -q` | 通过 | 210 passed, 1 warning |
| `.\.venv\Scripts\python.exe -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 文档版本不存在有明确错误 | 是 | 抛出 `IndexingWorkflowError` |
| 未解析版本有明确错误 | 是 | 抛出 `IndexingWorkflowError` |
| 无 Markdown 产物有明确错误 | 是 | 抛出 `IndexingWorkflowError` |
| 已解析版本可返回 Markdown 产物 | 是 | 返回本地 Markdown 文件路径 |

## 6. 遗留问题

暂无已知遗留问题。

## 7. 风险与影响

首版只选择 Markdown，不强制使用增强 `chunks.json`。

## 8. 后续建议

后续可在切片质量稳定后补充增强产物选择策略。

## 9. 分支状态

- 当前分支：`feature/v0.2_document_indexing_workflow`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
