# Task 001：接入 Naive UI 全局 Provider

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：001
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_001_naive_ui_design_system.md`
- 关联 mapping：`docs/mapping/v0_3_1_mapping.md`
- 预期 status：`docs/status/v0_3_1/status_task_v0_3_1_001_install_naive_ui_provider.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.3.1_naive_ui_design_system`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

为前端工程安装并接入 Naive UI，完成应用顶层 Provider、中文语言包和基础反馈容器初始化，保证现有页面在新 UI 基座下仍可运行。

## 4. 背景说明

Feature 001 的首要前提是先建立统一 UI 基座。没有全局 Provider，后续页面改造无法稳定复用消息提示、对话框、通知和主题配置。

## 5. 修改范围

允许修改：

- `apps/web/package.json`
- `apps/web/package-lock.json`
- `apps/web/src/main.ts`
- `apps/web/src/App.vue`
- `apps/web/src/components/`
- `apps/web/src/styles.css`
- `docs/status/v0_3_1/status_task_v0_3_1_001_install_naive_ui_provider.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 后端 API 协议与接口返回格式；
- 文档解析、入库、问答的业务流程定义；
- 与本 task 无关的大范围页面重构；
- RAGFlow、Redis、数据库或环境变量命名；
- 真实用户数据和 `storage/` 内容。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping 和本 task。
2. 检查 `apps/web` 当前依赖、入口文件和顶层组件结构。
3. 安装 Naive UI 并在应用入口接入 `NConfigProvider`、`NMessageProvider`、`NDialogProvider`、`NNotificationProvider`。
4. 配置中文 locale、date locale 和最小主题占位。
5. 确认现有页面仍可挂载，不破坏既有功能入口。
6. 运行本 task 要求的验证命令。
7. 生成对应 status 文档。

## 8. 验收标准

- 前端依赖中已接入 Naive UI；
- 应用顶层存在统一 Provider；
- 中文语言包和基础反馈容器可用；
- 原有页面能够正常渲染；
- 未改动后端接口和业务协议。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- Naive UI 依赖接入；
- 顶层 Provider 配置；
- 必要的入口和样式调整；
- `docs/status/v0_3_1/status_task_v0_3_1_001_install_naive_ui_provider.md`。

## 11. 注意事项

- 不要求在本任务完成所有页面视觉改造；
- 不在本任务中新增复杂状态管理；
- 新 Provider 结构应尽量薄，避免把业务逻辑堆在入口层。

## 12. 依赖关系

- 前置任务：无
- 后续任务：Task 002、Task 003
- 阻塞说明：未完成本任务前，不应开始大规模 Naive UI 组件替换。
