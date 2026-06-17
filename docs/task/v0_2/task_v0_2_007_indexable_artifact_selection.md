# Task 007：解析产物入库选择

## 1. 文档信息

- 版本：v0.2
- Task 编号：007
- 状态：ready
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_003_document_indexing_workflow.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 预期 status：`docs/status/v0_2/status_task_v0_2_007_indexable_artifact_selection.md`

## 2. 分支要求

在 `feature/v0.2_document_indexing_workflow` 分支执行，完成后不自动合并回 `dev`。

## 3. 任务目标

定义已解析文档版本的可入库产物选择规则，首版选择最新已解析任务中的 Markdown 产物。

## 4. 修改范围

- `apps/api/src/docflow_api/services/indexing_workflow.py`
- `tests/test_indexing_workflow.py`

## 5. 不允许修改范围

- 不实现 HTTP 路由、Web 页面、真实网络联调。
- 不引入增强 `chunks.json` 作为强制输入。

## 6. 验收标准

- 文档版本不存在、未解析、无 Markdown 产物时有明确错误。
- 已解析版本可返回 Markdown 入库产物。

## 7. 测试要求

- `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_workflow.py -q`
- `.\.venv\Scripts\python.exe -m ruff check apps/api/src/docflow_api/services/indexing_workflow.py tests/test_indexing_workflow.py`
