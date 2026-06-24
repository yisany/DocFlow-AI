# Task 007：优化上传区与文档列表

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：007
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_003_document_parsing_workbench.md`
- 关联 mapping：`docs/mapping/v0_3_1_mapping.md`
- 预期 status：`docs/status/v0_3_1/status_task_v0_3_1_007_refactor_document_upload_list.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.3.1_document_parsing_workbench`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

使用 Naive UI 重构 DOCX 上传区和文档列表，让用户更容易理解文档状态、上传反馈和后续操作入口。

## 4. 背景说明

文档解析工作台的入口是上传和文档选择。如果这两部分仍然停留在工程化表单和原始列表层面，后续详情、时间线和预览优化价值会被削弱。

## 5. 修改范围

允许修改：

- `apps/web/src/pages/DocumentWorkbench.vue`
- `apps/web/src/components/document/UploadPanel.vue`
- `apps/web/src/components/document/DocumentList.vue`
- `apps/web/src/components/common/`
- `apps/web/src/App.vue`
- `docs/status/v0_3_1/status_task_v0_3_1_007_refactor_document_upload_list.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 上传接口协议；
- 解析任务创建、轮询和重试的后端行为；
- Markdown 产物格式；
- 与解析工作台无关的全局导航逻辑。

## 7. 实施步骤

1. 梳理当前上传入口、拖拽上传和文档列表交互。
2. 用 Naive UI 组件重构上传区并保留现有 DOCX 校验与反馈。
3. 重构文档列表，加入状态标签、更新时间和关键操作入口。
4. 处理空列表、上传中、上传失败等状态。
5. 运行本 task 要求的验证命令。
6. 生成对应 status 文档。

## 8. 验收标准

- 上传区更突出，仍支持 DOCX 上传；
- 文档列表能清晰展示名称、状态和更新时间；
- 上传成功、失败、空态反馈明确；
- 原有上传和选择文档流程可用；
- 不破坏已有解析入口。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 优化后的上传区和文档列表；
- 必要的状态展示与样式补充；
- `docs/status/v0_3_1/status_task_v0_3_1_007_refactor_document_upload_list.md`。

## 11. 注意事项

- 上传区改造不能丢失当前拖拽或文件选择能力；
- 文档列表筛选应保持轻量，避免在本任务引入复杂搜索系统；
- 状态标签优先复用通用组件。

## 12. 依赖关系

- 前置任务：Task 001、Task 002、Task 003
- 后续任务：Task 008、Task 009
- 阻塞说明：上传区和列表是文档工作台其余改造的前提。
