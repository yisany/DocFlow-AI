# Task 006：新增最近文档与待办异常面板

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：006
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_002_app_shell_overview_dashboard.md`
- 关联 mapping：`docs/mapping/v0_3_1_mapping.md`
- 预期 status：`docs/status/v0_3_1/status_task_v0_3_1_006_add_dashboard_todo_panel.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.3.1_app_shell_overview_dashboard`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

在工作台总览页中补充最近文档、待办动作和异常任务面板，让用户可以从总览页直接进入下一步处理。

## 4. 背景说明

仅有统计数字不足以支撑工作台价值。用户更关心“哪些文档要处理、哪些任务失败、现在点哪里”，因此需要补充可操作的最近项和待办区块。

## 5. 修改范围

允许修改：

- `apps/web/src/pages/OverviewDashboard.vue`
- `apps/web/src/components/dashboard/`
- `apps/web/src/api/`
- `apps/web/src/composables/`
- `docs/status/v0_3_1/status_task_v0_3_1_006_add_dashboard_todo_panel.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 后端任务状态模型；
- 新增复杂批处理逻辑；
- 与总览页无关的具体业务页面重构；
- 问答或发布中心的深度交互实现。

## 7. 实施步骤

1. 在总览页上设计最近文档、待办动作和异常任务的最小展示结构。
2. 复用现有状态字段生成“继续解析 / 提交入库 / 重试失败 / 进入问答”等动作。
3. 处理无文档、无异常、数据加载中和部分失败场景。
4. 确保动作跳转与现有页面入口一致。
5. 运行本 task 要求的验证命令。
6. 生成对应 status 文档。

## 8. 验收标准

- 总览页能展示最近文档和异常任务；
- 用户可从面板触发下一步动作；
- 至少覆盖解析失败、入库失败、可入库、可问答等常见状态；
- 空态和错误态展示明确；
- 不改动现有业务协议。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 最近文档、待办和异常面板；
- 总览页动作衔接；
- `docs/status/v0_3_1/status_task_v0_3_1_006_add_dashboard_todo_panel.md`。

## 11. 注意事项

- 不要把完整业务页逻辑复制到总览页；
- 面板仅承载摘要与跳转，不承载复杂详情编辑；
- 动作文案要直接表达用户下一步。

## 12. 依赖关系

- 前置任务：Task 005 `add_overview_dashboard`
- 后续任务：无
- 阻塞说明：需在总览页基础结构完成后执行。
