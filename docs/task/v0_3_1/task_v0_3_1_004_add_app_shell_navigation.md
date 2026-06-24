# Task 004：新增 AppShell、导航与页面头部

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：004
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_002_app_shell_overview_dashboard.md`
- 关联 mapping：`docs/mapping/v0_3_1_mapping.md`
- 预期 status：`docs/status/v0_3_1/status_task_v0_3_1_004_add_app_shell_navigation.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.3.1_app_shell_overview_dashboard`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

将应用改造成具备左侧导航、顶部栏和统一页面头部的 AppShell，减少 `App.vue` 直接堆叠所有功能区的现状。

## 4. 背景说明

Feature 002 先要解决页面骨架问题。只有把导航和内容区拆出来，后续总览页、解析页、发布页和问答页才能在统一工作台结构下演进。

## 5. 修改范围

允许修改：

- `apps/web/src/App.vue`
- `apps/web/src/components/layout/`
- `apps/web/src/styles.css`
- `apps/web/src/composables/`
- `docs/status/v0_3_1/status_task_v0_3_1_004_add_app_shell_navigation.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 后端统计接口；
- 文档解析、入库、问答的业务协议；
- 与 AppShell 无关的页面细节优化；
- 大范围替换所有业务组件逻辑。

## 7. 实施步骤

1. 识别当前 `App.vue` 中可抽离的导航、标题和全局状态区块。
2. 新增 `AppShell`、`SideNav`、`TopBar`、`PageHeader` 等布局组件。
3. 选择现有页面切换机制或最小路由/视图切换方案接入 AppShell。
4. 保证现有功能入口仍然可达。
5. 运行本 task 要求的验证命令。
6. 生成对应 status 文档。

## 8. 验收标准

- 应用具备统一左侧导航和顶部栏；
- 页面标题和主操作区从业务内容中抽离；
- `App.vue` 复杂度明显下降；
- 用户能在统一框架内切换总览、解析、发布和问答入口；
- 原有核心功能未中断。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- AppShell 相关布局组件；
- 顶层结构重组；
- `docs/status/v0_3_1/status_task_v0_3_1_004_add_app_shell_navigation.md`。

## 11. 注意事项

- 若当前项目未使用正式路由，优先使用最小改动实现页面切换；
- 避免为了布局任务引入额外复杂状态层；
- 全局导航命名需与 baseline 中的信息架构一致。

## 12. 依赖关系

- 前置任务：Task 001、Task 002、Task 003
- 后续任务：Task 005、Task 006
- 阻塞说明：未完成 AppShell 前，总览页不应独立落地。
