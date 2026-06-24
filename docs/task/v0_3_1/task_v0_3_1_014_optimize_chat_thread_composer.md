# Task 014：优化消息流、输入区与 SSE 状态

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：014
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_005_chat_citation_workspace.md`
- 关联 mapping：`docs/mapping/v0_3_1_mapping.md`
- 预期 status：`docs/status/v0_3_1/status_task_v0_3_1_014_optimize_chat_thread_composer.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.3.1_chat_citation_workspace`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

优化消息流、输入区和 SSE 流式回答状态，让用户能清楚感知回答生成中、完成和失败的状态变化。

## 4. 背景说明

布局稳定后，问答工作台的核心体验落在消息流和输入交互上。当前重点是提升流式回答的可理解性，而不是改动后端协议。

## 5. 修改范围

允许修改：

- `apps/web/src/components/chat/ChatThread.vue`
- `apps/web/src/components/chat/ChatMessageItem.vue`
- `apps/web/src/components/chat/ChatComposer.vue`
- `apps/web/src/pages/ChatWorkspace.vue`
- `apps/web/src/composables/`
- `docs/status/v0_3_1/status_task_v0_3_1_014_optimize_chat_thread_composer.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- SSE 协议和后端事件格式；
- 新增反馈训练、会话总结等功能；
- 引用字段结构；
- 与本任务无关的发布中心逻辑。

## 7. 实施步骤

1. 检查当前消息流、发送按钮、输入框和 SSE 状态处理。
2. 重构消息项与输入区组件，区分用户消息、助手回答、生成中和失败状态。
3. 处理输入为空、重复发送、切换会话和 SSE 失败等边界情况。
4. 保留现有问答发送与流式消费逻辑。
5. 运行本 task 要求的验证命令。
6. 生成对应 status 文档。

## 8. 验收标准

- 用户可稳定发送问题并看到流式回答；
- 生成中、完成、失败状态有明确反馈；
- 输入为空或重复点击时有合理限制；
- 会话切换与消息流展示兼容现有逻辑；
- 不改变 SSE 协议。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 优化后的消息流和输入区组件；
- SSE 状态展示与错误提示；
- `docs/status/v0_3_1/status_task_v0_3_1_014_optimize_chat_thread_composer.md`。

## 11. 注意事项

- 避免组件频繁整体重渲染破坏流式体验；
- 错误提示应清晰但不要遮蔽已有消息上下文；
- 输入区交互要优先保证稳定，而不是追求复杂富文本能力。

## 12. 依赖关系

- 前置任务：Task 013 `refactor_chat_layout`
- 后续任务：Task 015
- 阻塞说明：引用高亮交互默认依赖稳定的消息展示结构。
