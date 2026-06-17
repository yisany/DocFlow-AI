# Task 018：v0.2 验收收口

## 1. 文档信息

- 版本：v0.2
- Task 编号：018
- 状态：ready
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_005_indexing_workspace.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 前置任务：Task 015、Task 016、Task 017
- 预期 status：`docs/status/v0_2/status_task_v0_2_018_v0_2_acceptance.md`

## 2. 任务目标

执行 v0.2 后端、前端和文档验收收口，确认 Feature 005 与 v0.2 baseline 的交付状态。

## 3. 修改范围

- `docs/baseline/v0_2_baseline.md`
- `docs/feature/v0_2/feature_v0_2_005_indexing_workspace.md`
- `docs/mapping/v0_2_mapping.md`
- `docs/status/v0_2/status_task_v0_2_018_v0_2_acceptance.md`

## 4. 不允许修改范围

- 不创建 release 分支。
- 不自动合并到 `dev`、`master` 或 `main`。
- 不删除任何分支。

## 5. 验收标准

- Task 015-018 均生成 status。
- Feature 005 标记为 done。
- v0.2 mapping 统计更新为全部完成。
- 后端测试、前端构建和 ruff 结果真实记录。

## 6. 测试要求

- `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_api.py tests/test_indexing_worker.py tests/test_indexing_retry_replace.py -q`
- `$env:LLM_ENABLE='False'; .\.venv\Scripts\python.exe -m pytest -q`
- `.\.venv\Scripts\python.exe -m ruff check .`
- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`
