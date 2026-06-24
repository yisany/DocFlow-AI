# Task 012：新增入库详情抽屉与错误展示

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：012
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_004_knowledge_publishing_center.md`
- 关联 mapping：`docs/mapping/v0_3_1_mapping.md`
- 预期 status：`docs/status/v0_3_1/status_task_v0_3_1_012_add_indexing_detail_drawer.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.3.1_knowledge_publishing_center`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

为入库记录新增详情抽屉，展示记录 ID、外部状态、错误信息和操作上下文，提升失败排查和状态追踪能力。

## 4. 背景说明

列表适合展示摘要，但用户处理入库失败或状态不一致时，需要查看更多上下文。详情抽屉负责承接这一层信息。

## 5. 修改范围

允许修改：

- `apps/web/src/components/publishing/IndexingDetailDrawer.vue`
- `apps/web/src/pages/PublishingCenter.vue`
- `apps/web/src/components/publishing/IndexingRecordList.vue`
- `apps/web/src/components/common/ErrorNotice.vue`
- `docs/status/v0_3_1/status_task_v0_3_1_012_add_indexing_detail_drawer.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 新增后端详情接口，除非现有接口完全无法满足且用户另行确认；
- 入库协议和状态流；
- 问答页面的数据结构；
- 与本任务无关的页面级重构。

## 7. 实施步骤

1. 基于现有入库记录字段设计详情抽屉展示内容。
2. 新增详情抽屉组件并接入列表查看入口。
3. 展示记录 ID、外部文档 ID、状态更新时间、错误信息和可执行操作。
4. 处理字段缺失、错误为空和状态未知场景。
5. 运行本 task 要求的验证命令。
6. 生成对应 status 文档。

## 8. 验收标准

- 用户可查看单条入库记录详情；
- 错误信息和状态更新时间可见；
- 字段缺失时页面不报错并有降级提示；
- 详情抽屉与列表操作联动正常；
- 不改动后端协议。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 入库详情抽屉组件；
- 详情查看入口和错误展示优化；
- `docs/status/v0_3_1/status_task_v0_3_1_012_add_indexing_detail_drawer.md`。

## 11. 注意事项

- 详情抽屉以展示和排查为主，不在本任务中新增复杂编辑能力；
- 缺失字段要做降级展示，避免因为外部状态不完整导致前端报错；
- 错误文案展示需尽量保留可排查信息，但不要暴露敏感配置。

## 12. 依赖关系

- 前置任务：Task 011 `optimize_indexing_record_list`
- 后续任务：Task 013
- 阻塞说明：问答页可以承接已发布任务，但无需依赖本抽屉完成。
