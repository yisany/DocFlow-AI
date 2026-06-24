# Task 008：新增文档详情面板与解析流程展示

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：008
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_003_document_parsing_workbench.md`
- 关联 mapping：`docs/mapping/v0_3_1_mapping.md`
- 预期 status：`docs/status/v0_3_1/status_task_v0_3_1_008_add_document_detail_parse_timeline.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.3.1_document_parsing_workbench`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

为当前选中文档新增详情面板、解析状态摘要和步骤条/时间线展示，让用户明确看到文档所处阶段和下一步动作。

## 4. 背景说明

上传后到 Markdown 预览前，用户需要一个稳定的“处理中枢”。文档详情面板和解析流程展示负责承接这一层信息。

## 5. 修改范围

允许修改：

- `apps/web/src/pages/DocumentWorkbench.vue`
- `apps/web/src/components/document/DocumentDetailPanel.vue`
- `apps/web/src/components/document/ParseJobTimeline.vue`
- `apps/web/src/components/common/`
- `apps/web/src/composables/`
- `docs/status/v0_3_1/status_task_v0_3_1_008_add_document_detail_parse_timeline.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 解析任务轮询协议；
- 后端任务状态和字段命名；
- Markdown 渲染实现；
- 与本 task 无关的发布中心和问答页逻辑。

## 7. 实施步骤

1. 复查现有文档详情、解析状态和轮询逻辑。
2. 新增详情面板，展示文档元信息、当前状态和关键操作。
3. 用步骤条或时间线表达未解析、解析中、解析完成、解析失败等阶段。
4. 补充失败原因、重试解析和进入发布中心等动作提示。
5. 运行本 task 要求的验证命令。
6. 生成对应 status 文档。

## 8. 验收标准

- 用户选择文档后可看到详情面板；
- 解析流程展示清晰区分不同阶段；
- 失败状态有明确错误提示和重试入口；
- 解析完成后可看到预览或后续动作入口；
- 现有轮询逻辑保持可用。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 文档详情面板；
- 解析时间线或步骤组件；
- `docs/status/v0_3_1/status_task_v0_3_1_008_add_document_detail_parse_timeline.md`。

## 11. 注意事项

- 时间线表达应基于现有真实状态，不新增后端不存在的流程节点；
- 重试入口必须复用现有解析重试能力；
- 页面动作顺序要与 baseline 的主流程一致。

## 12. 依赖关系

- 前置任务：Task 007 `refactor_document_upload_list`
- 后续任务：Task 009
- 阻塞说明：详情和流程展示依赖已稳定的列表与选中文档交互。
