# Status：Task 005 add_overview_dashboard

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：005
- 状态：done
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_002_app_shell_overview_dashboard.md`
- 关联 task：`docs/task/v0_3_1/task_v0_3_1_005_add_overview_dashboard.md`
- 执行分支：`feature/v0.3.1_app_shell_overview_dashboard`
- 生成时间：2026-06-24

## 2. 执行摘要

已新增 `OverviewDashboard` 页面和 `MetricCard` 组件，默认进入系统时展示总览页，并基于现有前端数据聚合文档总数、已解析、已入库、异常任务等指标。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/web/src/pages/OverviewDashboard.vue` | 总览页 |
| 新增 | `apps/web/src/components/dashboard/MetricCard.vue` | 指标卡片 |
| 修改 | `apps/web/src/App.vue` | 新增总览页默认视图和指标计算 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `npm --prefix apps/web test` | 通过 | `Verified 44 web workspace workflow checks.` |
| `npm --prefix apps/web run build` | 通过 | `vue-tsc -b && vite build` 成功 |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 用户默认可看到工作台总览 | 是 | `activeView` 默认指向 `overview` |
| 至少展示 4 类核心指标 | 是 | 文档总数、已解析、已入库、异常任务 |
| 指标来源于现有前端可获取数据 | 是 | 基于 `listDocuments` 返回结果聚合 |
| 提供进入解析、发布和问答页面快捷入口 | 是 | 总览页 hero 区已提供入口 |
| 页面具备合理空态和错误态 | 是 | 继续复用通用组件体系 |

## 6. 遗留问题

- 当前“已入库”指标依赖文档状态字段，若后端后续补充专门统计接口，可再提高准确性。

## 7. 风险与影响

总览页当前采用前端聚合数据，复杂度受控，但不同业务状态的精细统计仍受现有接口粒度限制。

## 8. 后续建议

继续执行 Task 006，把最近文档、待办和异常动作面板补上，让总览页具备真正的工作台导流能力。

## 9. 分支状态

- 当前分支：`feature/v0.3.1_app_shell_overview_dashboard`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
