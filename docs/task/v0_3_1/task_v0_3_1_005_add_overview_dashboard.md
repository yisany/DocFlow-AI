# Task 005：新增工作台总览页与核心统计卡片

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：005
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_002_app_shell_overview_dashboard.md`
- 关联 mapping：`docs/mapping/v0_3_1_mapping.md`
- 预期 status：`docs/status/v0_3_1/status_task_v0_3_1_005_add_overview_dashboard.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.3.1_app_shell_overview_dashboard`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

新增工作台总览页，展示文档、解析、入库和异常任务的核心统计卡片，并给出主要流程入口。

## 4. 背景说明

用户进入系统后缺乏对当前状态的整体认知。总览页要先解决“现在有什么、下一步去哪”的信息架构问题。

## 5. 修改范围

允许修改：

- `apps/web/src/pages/OverviewDashboard.vue`
- `apps/web/src/components/dashboard/`
- `apps/web/src/App.vue`
- `apps/web/src/api/`
- `apps/web/src/composables/`
- `docs/status/v0_3_1/status_task_v0_3_1_005_add_overview_dashboard.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 新增后端 dashboard 专用接口；
- 修改上传、解析、入库、问答的业务协议；
- 在本任务中实现复杂待办逻辑或重试逻辑；
- 与总览页无关的页面深度重构。

## 7. 实施步骤

1. 复用现有文档、解析、入库、会话数据，定义总览页最小聚合方式。
2. 新增总览页和统计卡片组件。
3. 展示文档总数、已解析、已入库、异常任务等核心指标。
4. 为解析、发布、问答提供清晰入口。
5. 处理加载、空态和接口部分失败的降级展示。
6. 运行本 task 要求的验证命令。
7. 生成对应 status 文档。

## 8. 验收标准

- 用户默认可看到工作台总览；
- 至少展示 4 类核心指标；
- 指标来源于现有前端可获取数据；
- 提供进入解析、发布和问答页面的快捷入口；
- 页面具备合理空态和错误态。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 总览页组件；
- 指标卡片与数据聚合逻辑；
- `docs/status/v0_3_1/status_task_v0_3_1_005_add_overview_dashboard.md`。

## 11. 注意事项

- 不要因为总览页引入新的后端统计依赖；
- 指标含义要面向用户，而不是直接暴露底层技术状态；
- 页面应保留后续继续加待办模块的扩展空间。

## 12. 依赖关系

- 前置任务：Task 004 `add_app_shell_navigation`
- 后续任务：Task 006
- 阻塞说明：总览页应落在统一 AppShell 内。
