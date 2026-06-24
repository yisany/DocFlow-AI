# Status：Task 001 install_naive_ui_provider

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：001
- 状态：done
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_001_naive_ui_design_system.md`
- 关联 task：`docs/task/v0_3_1/task_v0_3_1_001_install_naive_ui_provider.md`
- 执行分支：`feature/v0.3.1_naive_ui_design_system`
- 生成时间：2026-06-24

## 2. 执行摘要

已安装 `naive-ui` 与 `katex`，新增全局 `AppProvider`，接入 `NConfigProvider`、`NMessageProvider`、`NDialogProvider`、`NNotificationProvider`，并配置中文 locale 与基础主题覆盖。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `apps/web/package.json` | 新增 Naive UI 和 Katex 依赖 |
| 修改 | `apps/web/package-lock.json` | 锁定新增依赖版本 |
| 新增 | `apps/web/src/components/providers/AppProvider.vue` | 封装全局 Provider 与主题配置 |
| 修改 | `apps/web/src/App.vue` | 接入 AppProvider 并在页面中使用 Naive UI 基础组件 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `npm --prefix apps/web test` | 通过 | `Verified 44 web workspace workflow checks.` |
| `npm --prefix apps/web run build` | 通过 | `vue-tsc -b && vite build` 成功，产出 `dist/` |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 前端依赖中已接入 Naive UI | 是 | 已安装 `naive-ui` |
| 应用顶层存在统一 Provider | 是 | 新增 `AppProvider.vue` 统一封装 |
| 中文语言包和基础反馈容器可用 | 是 | 已接入 `zhCN`、`dateZhCN` 与反馈 Provider |
| 原有页面能够正常渲染 | 是 | 前端测试和构建通过 |
| 未改动后端接口和业务协议 | 是 | 仅调整前端依赖和展示层 |

## 6. 遗留问题

- 暂无已知遗留问题。

## 7. 风险与影响

引入 Naive UI 后，前端包体积相较原始版本有所增加；后续 feature 需要继续完成组件拆分，才能充分释放 Provider 和主题配置价值。

## 8. 后续建议

继续执行 Task 002 和 Task 003，将通用状态组件和主题 token 沉淀完整，避免后续页面改造继续散落样式和状态文案。

## 9. 分支状态

- 当前分支：`feature/v0.3.1_naive_ui_design_system`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
