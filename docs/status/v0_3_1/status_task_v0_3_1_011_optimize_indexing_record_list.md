# Status：Task 011 optimize_indexing_record_list

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：011
- 状态：done
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_004_knowledge_publishing_center.md`
- 关联 task：`docs/task/v0_3_1/task_v0_3_1_011_optimize_indexing_record_list.md`
- 执行分支：`feature/v0.3.1_knowledge_publishing_center`
- 生成时间：2026-06-24

## 2. 执行摘要

已新增 `PublishableDocumentList` 和 `IndexingRecordList`，使发布中心具备可发布文档列表、入库记录列表、同步状态、失败重试和进入问答入口。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/web/src/components/publishing/PublishableDocumentList.vue` | 可发布文档列表 |
| 新增 | `apps/web/src/components/publishing/IndexingRecordList.vue` | 入库记录列表与操作区 |
| 修改 | `apps/web/src/App.vue` | 连接文档选择、提交入库、重试和同步动作 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `npm --prefix apps/web test` | 通过 | `Verified 55 web workspace workflow checks.` |
| `npm --prefix apps/web run build` | 通过 | `vue-tsc -b && vite build` 成功 |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 用户能看到哪些文档可发布 | 是 | 发布中心显示可发布列表 |
| 记录列表展示发布中、完成、失败等状态 | 是 | 记录列表复用状态标签组件 |
| 同步状态和失败重试入口明确 | 是 | 列表提供“同步状态”“重试” |
| 已发布任务可进入问答 | 是 | `ready` 记录可进入问答 |
| 原有入库 API 和轮询逻辑兼容 | 是 | 继续复用原有 API 与轮询实现 |

## 6. 遗留问题

- 当前“同步状态”动作本质上是刷新现有记录列表，后续若后端提供专门同步接口，可替换为更明确的远端同步调用。

## 7. 风险与影响

跨文档直接“提交入库”时，需要先切换并加载目标文档详情，再复用现有提交逻辑，已在父层通过串行异步处理兜底。

## 8. 后续建议

继续执行 Task 012，为入库记录补上详情抽屉和更完整的错误排查信息。

## 9. 分支状态

- 当前分支：`feature/v0.3.1_knowledge_publishing_center`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
