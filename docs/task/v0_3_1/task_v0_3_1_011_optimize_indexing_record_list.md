# Task 011：优化入库记录列表、同步与重试操作

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：011
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_004_knowledge_publishing_center.md`
- 关联 mapping：`docs/mapping/v0_3_1_mapping.md`
- 预期 status：`docs/status/v0_3_1/status_task_v0_3_1_011_optimize_indexing_record_list.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.3.1_knowledge_publishing_center`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

优化可发布文档列表和入库记录列表，明确提交入库、同步外部状态、失败重试和进入问答等操作路径。

## 4. 背景说明

发布中心真正的日常使用价值来自列表层。用户需要在这里判断哪些文档可以发布、哪些任务失败、哪些已完成并可继续问答。

## 5. 修改范围

允许修改：

- `apps/web/src/components/publishing/PublishableDocumentList.vue`
- `apps/web/src/components/publishing/IndexingRecordList.vue`
- `apps/web/src/components/publishing/IndexingStatusCard.vue`
- `apps/web/src/components/common/StatusBadge.vue`
- `apps/web/src/pages/PublishingCenter.vue`
- `docs/status/v0_3_1/status_task_v0_3_1_011_optimize_indexing_record_list.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 后端入库和重试接口协议；
- RAGFlow 数据模型；
- 批量入库、批量重试等新功能；
- 问答页面内部实现。

## 7. 实施步骤

1. 梳理现有入库相关状态和用户动作。
2. 重构可发布文档列表与入库记录列表。
3. 补充状态标签、同步按钮、重试按钮和进入问答入口。
4. 处理按钮禁用、重复提交和状态未知等边界场景。
5. 运行本 task 要求的验证命令。
6. 生成对应 status 文档。

## 8. 验收标准

- 用户能看到哪些文档可发布；
- 已提交入库记录能展示发布中、已完成、失败、未知等状态；
- 同步状态和失败重试入口明确；
- 已发布任务可进入问答；
- 原有入库 API 和轮询逻辑保持兼容。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 可发布文档列表和入库记录列表；
- 入库相关操作入口与状态映射；
- `docs/status/v0_3_1/status_task_v0_3_1_011_optimize_indexing_record_list.md`。

## 11. 注意事项

- 重试和同步操作要避免误触造成重复提交；
- 列表层只承载摘要与操作，不承载过多技术细节；
- 入库状态文案应尽量降低用户对外部系统延迟的误解。

## 12. 依赖关系

- 前置任务：Task 010 `add_publishing_center_layout`
- 后续任务：Task 012
- 阻塞说明：详情抽屉应基于列表中的记录项进入。
