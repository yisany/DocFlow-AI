# Status：Task 018 v0.2 验收收口

## 1. 文档信息

- 版本：v0.2
- Task 编号：018
- 状态：done
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_005_indexing_workspace.md`
- 关联 task：`docs/task/v0_2/task_v0_2_018_v0_2_acceptance.md`
- 执行分支：`feature/v0.2_indexing_workspace`
- 生成时间：2026-06-17

## 2. 执行摘要

完成 v0.2 RAGFlow 入库闭环收口，Feature 005、Task 015-018、baseline 和 mapping 均已标记完成。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `docs/baseline/v0_2_baseline.md` | v0.2 baseline 标记 done |
| 修改 | `docs/feature/v0_2/feature_v0_2_005_indexing_workspace.md` | Feature 005 标记 done |
| 修改 | `docs/mapping/v0_2_mapping.md` | Task/Feature/Status 统计更新为全部完成 |
| 新增 | `docs/status/v0_2/status_task_v0_2_015_indexing_api_contract.md` | Task 015 状态 |
| 新增 | `docs/status/v0_2/status_task_v0_2_016_web_indexing_status.md` | Task 016 状态 |
| 新增 | `docs/status/v0_2/status_task_v0_2_017_ragflow_readme.md` | Task 017 状态 |
| 新增 | `docs/status/v0_2/status_task_v0_2_018_v0_2_acceptance.md` | Task 018 状态 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_api.py tests/test_indexing_worker.py tests/test_indexing_retry_replace.py -q` | 通过 | 21 passed, 1 warning |
| `$env:LLM_ENABLE='False'; .\.venv\Scripts\python.exe -m pytest -q` | 通过 | 222 passed, 1 warning |
| `.\.venv\Scripts\python.exe -m ruff check .` | 通过 | All checks passed |
| `fnm use 22; npm --prefix apps/web test` | 通过 | Verified 26 checks |
| `fnm use 22; npm --prefix apps/web run build` | 通过 | vue-tsc 与 Vite build 通过 |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| Task 015-018 均生成 status | 是 | 四个 status 已新增 |
| Feature 005 标记为 done | 是 | Feature 文档已更新 |
| v0.2 mapping 统计更新为全部完成 | 是 | Feature 5/5，Task 18/18，Status 18/18 |
| 后端、前端和 ruff 结果真实记录 | 是 | 见测试结果 |

## 6. 遗留问题

未执行真实 RAGFlow 服务联调；自动化测试均使用依赖覆盖或假客户端隔离外部服务。

## 7. 风险与影响

v0.2 已具备 API/Web 入库闭环，但生产使用前仍需配置真实 dataset、token、Redis、Worker 和迁移。

## 8. 后续建议

由用户确认是否将 `feature/v0.2_indexing_workspace` 合并回 `dev`，以及是否进入 release 分支流程。

## 9. 分支状态

- 当前分支：`feature/v0.2_indexing_workspace`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
