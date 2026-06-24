# Task 013：重构问答页三栏布局与会话列表

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：013
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_005_chat_citation_workspace.md`
- 关联 mapping：`docs/mapping/v0_3_1_mapping.md`
- 预期 status：`docs/status/v0_3_1/status_task_v0_3_1_013_refactor_chat_layout.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.3.1_chat_citation_workspace`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

重构知识库问答页整体布局，形成会话列表、消息区、引用面板的三栏工作台基础，并优化会话列表展示。

## 4. 背景说明

问答体验首先取决于信息层级。若会话列表、消息流和引用区仍混在一起，后续 SSE 状态和引用高亮很难做好。

## 5. 修改范围

允许修改：

- `apps/web/src/pages/ChatWorkspace.vue`
- `apps/web/src/components/chat/ConversationList.vue`
- `apps/web/src/components/chat/ChatThread.vue`
- `apps/web/src/App.vue`
- `apps/web/src/styles.css`
- `docs/status/v0_3_1/status_task_v0_3_1_013_refactor_chat_layout.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 会话创建和问答接口协议；
- SSE 数据流协议；
- 入库和文档解析逻辑；
- 引用字段定义。

## 7. 实施步骤

1. 梳理当前会话列表、消息区和引用展示结构。
2. 设计三栏工作台布局，并为窄屏预留降级方案。
3. 优化会话列表项展示、空态和切换交互。
4. 确保问答入口和现有会话数据兼容。
5. 运行本 task 要求的验证命令。
6. 生成对应 status 文档。

## 8. 验收标准

- 问答页形成明确的三栏或可降级三栏结构；
- 会话列表更清晰，支持创建与切换；
- 消息区和引用区从布局上完成解耦；
- 空会话和无消息状态提示明确；
- 不破坏原有会话与问答入口。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 问答页布局重构；
- 会话列表组件优化；
- `docs/status/v0_3_1/status_task_v0_3_1_013_refactor_chat_layout.md`。

## 11. 注意事项

- 若桌面布局使用三栏，需考虑常见窄宽度下的可降级方案；
- 不在本任务中深度改造消息流细节和引用交互；
- 会话列表信息应优先展示标题、状态和最后更新时间。

## 12. 依赖关系

- 前置任务：Task 004、Task 011
- 后续任务：Task 014、Task 015
- 阻塞说明：消息流和引用面板优化默认基于本布局开展。
