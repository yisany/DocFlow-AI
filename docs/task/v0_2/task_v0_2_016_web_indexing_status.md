# Task 016：Web 入库状态与操作

## 1. 文档信息

- 版本：v0.2
- Task 编号：016
- 状态：ready
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_005_indexing_workspace.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 前置任务：Task 015
- 预期 status：`docs/status/v0_2/status_task_v0_2_016_web_indexing_status.md`

## 2. 任务目标

在现有文档工作台中展示入库状态、失败摘要、知识库目标和操作入口，并提供入库状态轮询。

## 3. 修改范围

- `apps/web/src/api/client.ts`
- `apps/web/src/api/types.ts`
- `apps/web/src/App.vue`
- `apps/web/src/styles.css`
- `apps/web/scripts/verify-workspace.mjs`
- 必要的 status / mapping 回写

## 4. 不允许修改范围

- 不在前端接收、保存或展示 RAGFlow token。
- 不引入新的 UI 框架或状态管理库。
- 不重构与入库无关的上传、解析和产物预览流程。

## 5. 验收标准

- Web 可显示未入库、入库中、索引成功和失败状态。
- 用户可从已选择文档版本发起入库。
- 失败记录可在允许场景触发重试。
- 轮询有上限且能在切换文档时停止。

## 6. 测试要求

- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`
