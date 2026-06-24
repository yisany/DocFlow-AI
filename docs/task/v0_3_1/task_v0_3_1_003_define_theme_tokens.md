# Task 003：定义主题变量与基础视觉规范

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：003
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_001_naive_ui_design_system.md`
- 关联 mapping：`docs/mapping/v0_3_1_mapping.md`
- 预期 status：`docs/status/v0_3_1/status_task_v0_3_1_003_define_theme_tokens.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.3.1_naive_ui_design_system`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

建立前端页面可复用的主题变量、颜色语义、间距和卡片风格约定，让后续页面改造不再依赖零散硬编码样式。

## 4. 背景说明

Feature 001 的目标不只是引入组件库，还要降低后续维护成本。若仍在各页面散落颜色、圆角、阴影和间距定义，后续 4 个 feature 会继续积累样式债务。

## 5. 修改范围

允许修改：

- `apps/web/src/styles.css`
- `apps/web/src/styles/`
- `apps/web/src/App.vue`
- `apps/web/src/components/`
- `docs/status/v0_3_1/status_task_v0_3_1_003_define_theme_tokens.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 与主题无关的业务逻辑；
- 后端 API 和共享数据结构；
- 大范围改造所有业务页面布局；
- 引入第二套 UI 框架或重型样式方案。

## 7. 实施步骤

1. 盘点现有 `styles.css` 中已经存在的全局样式与重复视觉常量。
2. 抽取颜色、背景、边框、阴影、圆角、间距和排版变量。
3. 将变量对接到 Naive UI 主题或全局 CSS token。
4. 在少量卡片、按钮或容器上验证变量生效。
5. 运行本 task 要求的验证命令。
6. 生成对应 status 文档。

## 8. 验收标准

- 存在集中维护的主题变量或 token；
- 颜色和状态语义可与解析、入库、问答等流程对应；
- 页面背景、卡片、滚动容器等基础样式趋于统一；
- 后续 feature 可在不重复定义视觉常量的情况下复用；
- 不破坏已有功能。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 主题 token 或样式变量；
- 必要的基础样式整理；
- `docs/status/v0_3_1/status_task_v0_3_1_003_define_theme_tokens.md`。

## 11. 注意事项

- 主题设计应以轻量定制为主，不追求一次性完整设计系统；
- 变量命名保持语义化，避免页面名或临时值命名；
- 不要为单一页面写死只适配该页面的 token。

## 12. 依赖关系

- 前置任务：Task 001 `install_naive_ui_provider`
- 后续任务：Task 004 至 Task 015
- 阻塞说明：后续页面应优先复用本任务沉淀的视觉变量。
