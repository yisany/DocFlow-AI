# Task 005：v0.5 路由重构验收

## 1. 文档信息

- 版本：v0.5
- Task 编号：005
- 状态：done
- 关联 baseline：`docs/baseline/v0_5_baseline.md`
- 关联 feature：`docs/feature/v0_5/feature_v0_5_001_doctype_parser_routing.md`
- 关联 mapping：`docs/mapping/v0_5_mapping.md`
- 预期 status：`docs/status/v0_5/status_task_v0_5_005_routing_acceptance.md`

## 2. 分支要求

在 `feature/v0.5_doctype_parser_routing` 执行，不自动合并。

## 3. 任务目标

完成跨格式回归、文档同步、状态回写和 Feature 001 验收。

## 4. 修改范围

- 回归测试
- README、架构、baseline、feature、mapping、status

## 5. 验收标准

- Feature 001 的验收项全部有测试或检查证据。
- 后端测试、Ruff、前端测试和构建通过。
- 所有 task/status/mapping 状态真实一致。

## 6. 测试要求

- `python -m pytest`
- `python -m ruff check .`
- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`
