# Status：Task 006 add_dashboard_todo_panel

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：006
- 状态：done
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_002_app_shell_overview_dashboard.md`
- 关联 task：`docs/task/v0_3_1/task_v0_3_1_006_add_dashboard_todo_panel.md`
- 执行分支：`feature/v0.3.1_app_shell_overview_dashboard`
- 生成时间：2026-06-24

## 2. 执行摘要

已新增 `RecentDocuments` 和 `TodoPanel`，在总览页中展示最近文档、待办动作和异常任务，并支持跳转到对应工作区继续处理。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/web/src/components/dashboard/RecentDocuments.vue` | 最近文档列表 |
| 新增 | `apps/web/src/components/dashboard/TodoPanel.vue` | 待办与异常任务面板 |
| 修改 | `apps/web/src/pages/OverviewDashboard.vue` | 接入最近文档与待办区 |
| 修改 | `apps/web/src/App.vue` | 基于现有文档状态生成待办动作和跳转 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `npm --prefix apps/web test` | 通过 | `Verified 44 web workspace workflow checks.` |
| `npm --prefix apps/web run build` | 通过 | `vue-tsc -b && vite build` 成功 |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 总览页能展示最近文档和异常任务 | 是 | 已新增两个面板 |
| 用户可从面板触发下一步动作 | 是 | 支持跳转文档、发布、问答视图 |
| 覆盖常见状态 | 是 | 待解析、可发布、失败、可问答均已覆盖 |
| 空态和错误态展示明确 | 是 | 总览区继续复用空态组件 |
| 不改动现有业务协议 | 是 | 仅聚合现有前端数据 |

## 6. 遗留问题

- 当前待办动作仍以视图跳转为主，后续 Feature 003/004 完成后可进一步收敛到更细粒度的业务操作入口。

## 7. 风险与影响

最近文档和待办动作均依赖前端当前拿到的数据，不应在没有更丰富接口前承载过重业务逻辑。

## 8. 后续建议

下一步进入 Feature 003，将文档解析工作台本身从当前条件页面继续拆分为更清晰的上传、列表、详情和预览区域。

## 9. 分支状态

- 当前分支：`feature/v0.3.1_app_shell_overview_dashboard`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
