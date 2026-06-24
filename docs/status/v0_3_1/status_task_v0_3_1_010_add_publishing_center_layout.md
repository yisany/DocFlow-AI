# Status：Task 010 add_publishing_center_layout

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：010
- 状态：done
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_004_knowledge_publishing_center.md`
- 关联 task：`docs/task/v0_3_1/task_v0_3_1_010_add_publishing_center_layout.md`
- 执行分支：`feature/v0.3.1_knowledge_publishing_center`
- 生成时间：2026-06-24

## 2. 执行摘要

已新增 `PublishingCenter` 页面和 `IndexingStatusCard` 概览组件，将发布中心从内联条件块升级为独立页面，并接入发布概览指标。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/web/src/pages/PublishingCenter.vue` | 发布中心页面 |
| 新增 | `apps/web/src/components/publishing/IndexingStatusCard.vue` | 发布概览状态卡片 |
| 修改 | `apps/web/src/App.vue` | 发布中心视图切换到页面组件并计算指标 |
| 修改 | `apps/web/scripts/verify-workspace.mjs` | 增加发布中心结构校验 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `npm --prefix apps/web test` | 通过 | `Verified 55 web workspace workflow checks.` |
| `npm --prefix apps/web run build` | 通过 | `vue-tsc -b && vite build` 成功 |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 用户可进入独立的发布中心页面 | 是 | 已由 `PublishingCenter` 承接 |
| 页面区分可发布文档和入库记录 | 是 | 页面左右两栏分别展示 |
| 至少展示 4 类状态概览 | 是 | 可发布、入库中、已发布、失败任务 |
| 保持现有入库入口和数据兼容 | 是 | 继续基于现有文档和记录接口 |
| 页面具备基础空态和错误态 | 是 | 继续复用通用空态和错误组件 |

## 6. 遗留问题

- “入库中”概览仍受当前接口粒度限制，主要反映当前选中文档的活跃入库状态。

## 7. 风险与影响

发布中心目前仍以前端聚合为主，后续如果后端提供跨文档入库统计接口，可以提升概览精度。

## 8. 后续建议

继续执行 Task 011 和 Task 012，把可发布列表、入库记录操作与详情抽屉补齐。

## 9. 分支状态

- 当前分支：`feature/v0.3.1_knowledge_publishing_center`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
