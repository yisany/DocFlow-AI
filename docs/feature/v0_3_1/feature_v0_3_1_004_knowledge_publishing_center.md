# Feature 004：知识库发布中心优化

## 1. 文档信息

- 版本：v0.3.1
- Feature 编号：004
- 状态：ready
- 关联 baseline：docs/baseline/v0_3_1_baseline.md
- 关联 mapping：docs/mapping/v0_3_1_mapping.md
- 推荐分支：feature/v0.3.1_knowledge_publishing_center

## 2. 功能目标

优化 Markdown 产物提交 RAGFlow 入库的页面体验，将入库流程设计为清晰的“知识库发布中心”，让用户能理解哪些文档可以发布、哪些正在入库、哪些已完成、哪些失败需要重试。

## 3. 背景与问题

v0.3 已完成 RAGFlow 入库相关能力，但从用户视角看，入库过程仍可能存在理解成本：

- 文档解析完成和入库发布之间的关系不够直观；
- 入库状态和 RAGFlow 外部状态需要统一表达；
- 入库失败后的错误原因、重试和同步入口需要更明确；
- 用户需要知道哪些文档已经可以进入问答。

因此，需要将入库流程独立为知识库发布中心。

## 4. 功能范围

- 展示可发布的 Markdown 产物列表；
- 展示已提交入库的记录和状态；
- 展示 RAGFlow dataset、document、external status 等关键信息摘要；
- 支持提交入库；
- 支持入库状态轮询展示；
- 支持同步外部状态；
- 支持失败重试；
- 支持入库完成后跳转问答；
- 优化入库相关空态、错误态和加载态。

## 5. 非目标范围

- 不修改 RAGFlow API 调用协议；
- 不新增多知识库复杂管理；
- 不新增 RAGFlow dataset 创建向导；
- 不新增权限控制；
- 不实现批量入库；
- 不改变后端入库状态模型。

## 6. 设计方案

### 6.1 页面结构

建议页面包含以下区域：

1. 发布概览
   - 可发布文档数；
   - 入库中任务数；
   - 已完成入库数；
   - 失败任务数。

2. 可发布列表
   - 文档名称；
   - Markdown 产物状态；
   - 最近解析时间；
   - 发布按钮。

3. 入库任务列表
   - 文档名称；
   - 入库状态；
   - RAGFlow 外部状态；
   - 更新时间；
   - 同步 / 重试 / 进入问答。

4. 任务详情抽屉
   - 入库记录 ID；
   - 外部文档 ID；
   - 错误信息；
   - 状态更新时间；
   - 操作记录。

### 6.2 状态映射

建议将入库状态统一展示为：

- 待发布；
- 发布中；
- RAGFlow 处理中；
- 已发布；
- 发布失败；
- 状态未知，需要同步。

### 6.3 操作策略

- 对提交入库操作增加确认或明确提示，避免重复提交；
- 对失败任务提供重试入口；
- 对状态不一致任务提供同步入口；
- 对已发布任务提供进入问答入口；
- 对不可操作状态禁用按钮并展示原因。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| src/pages/PublishingCenter.vue | 新增 / 修改 | 知识库发布中心页面 |
| src/components/publishing/PublishableDocumentList.vue | 新增 | 可发布文档列表 |
| src/components/publishing/IndexingRecordList.vue | 新增 | 入库记录列表 |
| src/components/publishing/IndexingStatusCard.vue | 新增 | 入库状态卡片 |
| src/components/publishing/IndexingDetailDrawer.vue | 新增 | 入库详情抽屉 |
| src/components/common/StatusBadge.vue | 修改 | 增加入库状态映射 |
| src/api 或 src/services | 修改 | 复用现有入库 API，不改变协议 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 010 | docs/task/v0_3_1/task_v0_3_1_010_add_publishing_center_layout.md | 新增发布中心页面和状态概览 | ready |
| Task 011 | docs/task/v0_3_1/task_v0_3_1_011_optimize_indexing_record_list.md | 优化入库记录列表、同步和重试操作 | ready |
| Task 012 | docs/task/v0_3_1/task_v0_3_1_012_add_indexing_detail_drawer.md | 新增入库详情抽屉和错误展示 | ready |

## 9. 验收标准

- 用户可以看到哪些文档已经解析完成并可入库；
- 用户可以提交文档入库；
- 入库中、已完成、失败、未知状态展示清晰；
- 失败任务可以看到错误信息并触发重试；
- 可同步 RAGFlow 外部状态；
- 入库完成后可以进入问答；
- 原有入库 API 调用和轮询机制不被破坏。

## 10. 风险与限制

- RAGFlow 外部状态可能存在延迟，需要用“处理中 / 等待同步”等文案降低误解；
- 重试操作需要避免重复提交产生多条外部文档；
- 如果后端错误信息不完整，前端只能做有限提示。

## 11. 后续建议

后续版本可在发布中心基础上增加批量入库、多知识库选择、入库历史对比和召回测试入口。
