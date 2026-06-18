# Task 014：Web 问答工作台

## 1. 文档信息

- 版本：v0.3
- Task 编号：014
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_005_chat_workspace.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 预期 status：`docs/status/v0_3/status_task_v0_3_014_web_chat_workspace.md`

## 2. 分支要求

创建或切换到 `feature/v0.3_chat_workspace`，完成后停留在该分支；不自动合并、发布或删除分支。

## 3. 任务目标

在现有 Vue 工作台中实现会话列表、历史消息、问题输入、流式回答和引用展示。

## 4. 背景说明

v0.3 需要面向用户提供问答入口，但不应重写整个前端设计系统。

## 5. 修改范围

- `apps/web/src/App.vue`
- `apps/web/src/styles.css`
- `apps/web/src/composables/`（如需状态管理）
- `apps/web/src/api/`（仅配合 UI 的小调整）

## 6. 不允许修改范围

- 不移除现有文档上传、解析和入库入口。
- 不加入外部服务密钥配置。
- 不做大范围 UI 重构。
- 不改变后端 API 契约。

## 7. 实施步骤

1. 确认 Task 013 已完成。
2. 梳理现有 App 布局和状态管理方式。
3. 增加会话列表、当前消息区、输入框和发送状态。
4. 消费流式事件，实时追加助手回答。
5. 展示引用来源、错误状态和空状态。
6. 运行前端构建并生成对应 status 文档。

## 8. 验收标准

- 用户可创建或选择会话。
- 用户可发送问题并看到增量回答。
- 回答完成后展示引用来源。
- 错误或中断时 UI 有明确状态。
- 页面刷新后可加载历史消息。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web run build`

如项目存在前端测试命令，应运行最相关测试并记录。

## 10. 交付物

- Web 问答工作台界面。
- 前端构建或测试结果。
- `docs/status/v0_3/status_task_v0_3_014_web_chat_workspace.md`。

## 11. 注意事项

- 保持现有视觉风格和组件密度。
- 移动端和桌面端文本不得重叠或溢出。
