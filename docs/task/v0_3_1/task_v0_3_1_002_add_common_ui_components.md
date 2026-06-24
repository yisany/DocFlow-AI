# Task 002：新增通用 UI 基础组件

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：002
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_001_naive_ui_design_system.md`
- 关联 mapping：`docs/mapping/v0_3_1_mapping.md`
- 预期 status：`docs/status/v0_3_1/status_task_v0_3_1_002_add_common_ui_components.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.3.1_naive_ui_design_system`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

新增可复用的 `StatusBadge`、`EmptyState`、`ErrorNotice`、`LoadingBlock` 等基础组件，为后续工作台、发布中心和问答页改造提供统一状态表达。

## 4. 背景说明

仅完成 Provider 接入还不足以形成设计系统。后续多个 feature 都需要一致的状态标签、空态、错误态和加载态，否则页面会继续各自实现一套表现形式。

## 5. 修改范围

允许修改：

- `apps/web/src/components/common/`
- `apps/web/src/App.vue`
- `apps/web/src/styles.css`
- `apps/web/src/api/`
- `docs/status/v0_3_1/status_task_v0_3_1_002_add_common_ui_components.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 后端状态枚举定义；
- 文档上传、解析、入库、问答的接口协议；
- 与本 task 无关的页面导航结构；
- 大范围删除现有页面内容。

## 7. 实施步骤

1. 复查现有前端对文档、解析、入库、问答状态的展示方式。
2. 设计最小可复用组件 API，优先覆盖状态、空态、错误态和加载态。
3. 新增通用组件并在现有页面选取少量位置接入验证。
4. 保证状态映射对现有接口字段兼容。
5. 运行本 task 要求的验证命令。
6. 生成对应 status 文档。

## 8. 验收标准

- 至少新增 `StatusBadge`、`EmptyState`、`ErrorNotice`、`LoadingBlock`；
- 组件 API 足够通用，可被多个页面复用；
- 至少在一个现有界面中完成接入验证；
- 页面状态文案和视觉表达比原始文本更统一；
- 不影响原有业务交互。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 通用组件实现；
- 必要的状态映射和样式补充；
- `docs/status/v0_3_1/status_task_v0_3_1_002_add_common_ui_components.md`。

## 11. 注意事项

- 不要把过多业务判断塞入通用组件；
- 组件命名和 props 应保持面向展示层，而不是绑定单一业务对象；
- 如需调整状态文案，应保持与现有流程语义一致。

## 12. 依赖关系

- 前置任务：Task 001 `install_naive_ui_provider`
- 后续任务：Task 004 至 Task 015
- 阻塞说明：后续页面重构默认依赖这些基础组件。
