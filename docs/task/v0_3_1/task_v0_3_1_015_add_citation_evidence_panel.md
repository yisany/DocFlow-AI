# Task 015：新增引用证据面板与高亮交互

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：015
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_005_chat_citation_workspace.md`
- 关联 mapping：`docs/mapping/v0_3_1_mapping.md`
- 预期 status：`docs/status/v0_3_1/status_task_v0_3_1_015_add_citation_evidence_panel.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.3.1_chat_citation_workspace`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

新增右侧引用证据面板，展示 citations 的文档、章节、片段等信息，并支持回答与证据列表之间的高亮联动。

## 4. 背景说明

Feature 005 的核心价值是“回答可追溯”。只有把 citations 从附属信息提升为独立证据面板，用户才能判断回答依据是否可靠。

## 5. 修改范围

允许修改：

- `apps/web/src/components/chat/CitationPanel.vue`
- `apps/web/src/components/chat/CitationCard.vue`
- `apps/web/src/components/chat/ChatMessageItem.vue`
- `apps/web/src/pages/ChatWorkspace.vue`
- `apps/web/src/api/`
- `docs/status/v0_3_1/status_task_v0_3_1_015_add_citation_evidence_panel.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 后端 citations 返回结构；
- SSE 协议；
- 新增全文查看或复杂原文对照功能；
- 与本任务无关的全局样式大改。

## 7. 实施步骤

1. 复查现有 citations 字段及页面展示位置。
2. 新增证据面板和单条引用卡片组件。
3. 展示引用序号、文档名、章节、片段、score 或 rank 等可用信息。
4. 支持从回答或引用列表触发高亮联动。
5. 处理 citations 为空、字段缺失和窄屏降级场景。
6. 运行本 task 要求的验证命令。
7. 生成对应 status 文档。

## 8. 验收标准

- 回答完成后可在独立证据面板查看 citations；
- 面板至少展示文档、章节或片段等关键信息；
- citations 为空或字段缺失时页面不报错；
- 回答内容与证据卡片之间存在高亮或定位联动；
- 不修改后端协议。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 引用证据面板与引用卡片组件；
- 回答与引用的联动交互；
- `docs/status/v0_3_1/status_task_v0_3_1_015_add_citation_evidence_panel.md`。

## 11. 注意事项

- 引用展示必须容忍字段不完整；
- 高亮交互应轻量，避免反向影响消息流渲染稳定性；
- 窄屏场景可降级为 Drawer，但不在本任务中展开复杂响应式改造。

## 12. 依赖关系

- 前置任务：Task 014 `optimize_chat_thread_composer`
- 后续任务：无
- 阻塞说明：需在消息流和三栏布局稳定后实现。
