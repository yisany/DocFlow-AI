# Task 010：新增发布中心页面与状态概览

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：010
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_004_knowledge_publishing_center.md`
- 关联 mapping：`docs/mapping/v0_3_1_mapping.md`
- 预期 status：`docs/status/v0_3_1/status_task_v0_3_1_010_add_publishing_center_layout.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.3.1_knowledge_publishing_center`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

新增知识库发布中心页面骨架和状态概览，让用户能区分可发布文档、发布中任务、已完成任务和失败任务。

## 4. 背景说明

文档解析完成后需要有独立的发布中枢。发布中心的第一步是先把页面入口、信息分区和概览卡片稳定下来。

## 5. 修改范围

允许修改：

- `apps/web/src/pages/PublishingCenter.vue`
- `apps/web/src/components/publishing/`
- `apps/web/src/App.vue`
- `apps/web/src/api/`
- `apps/web/src/composables/`
- `docs/status/v0_3_1/status_task_v0_3_1_010_add_publishing_center_layout.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- RAGFlow API 协议；
- 后端入库状态模型；
- 批量入库或多知识库高级能力；
- 与发布中心无关的问答页逻辑。

## 7. 实施步骤

1. 梳理当前可入库文档和入库记录的数据来源。
2. 新增发布中心页面结构和概览卡片。
3. 展示可发布、发布中、已发布、失败等概要状态。
4. 为后续列表和详情抽屉预留页面区域。
5. 运行本 task 要求的验证命令。
6. 生成对应 status 文档。

## 8. 验收标准

- 用户可进入独立的发布中心页面；
- 页面能区分可发布文档和已提交入库记录；
- 至少展示 4 类状态概览；
- 保持现有入库入口和数据兼容；
- 页面具备基础空态和错误态。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 发布中心页面骨架；
- 状态概览组件；
- `docs/status/v0_3_1/status_task_v0_3_1_010_add_publishing_center_layout.md`。

## 11. 注意事项

- 发布中心先做信息结构，不在本任务里完成全部入库交互细节；
- 概览文案要表达业务含义，而非直接暴露底层状态字段；
- 页面需要承接从解析工作台跳转进入的场景。

## 12. 依赖关系

- 前置任务：Task 004、Task 009
- 后续任务：Task 011、Task 012
- 阻塞说明：发布中心入口应建立在 AppShell 和解析工作台之后。
