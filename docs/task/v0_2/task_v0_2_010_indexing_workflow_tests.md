# Task 010：入库流程测试补充

## 1. 文档信息

- 版本：v0.2
- Task 编号：010
- 状态：ready
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_003_document_indexing_workflow.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 前置任务：Task 007、Task 008、Task 009
- 预期 status：`docs/status/v0_2/status_task_v0_2_010_indexing_workflow_tests.md`

## 2. 任务目标

补充 Feature 003 的测试闭环，覆盖产物选择、提交成功、提交失败和状态同步。

## 3. 修改范围

- `tests/test_indexing_workflow.py`
- `tests/test_indexing_worker.py`
- 必要的 status / mapping 回写

## 4. 不允许修改范围

- 不访问真实 RAGFlow 网络服务。
- 不扩大到 API、Web、重试和版本替换。

## 5. 验收标准

- Feature 003 相关测试通过。
- 完整后端测试和 ruff 通过或真实记录失败原因。

## 6. 测试要求

- `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_workflow.py tests/test_indexing_worker.py -q`
- `$env:LLM_ENABLE='False'; .\.venv\Scripts\python.exe -m pytest -q`
- `.\.venv\Scripts\python.exe -m ruff check .`
