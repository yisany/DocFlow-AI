# Task 009：优化 Markdown 预览与产物操作

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：009
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_003_document_parsing_workbench.md`
- 关联 mapping：`docs/mapping/v0_3_1_mapping.md`
- 预期 status：`docs/status/v0_3_1/status_task_v0_3_1_009_optimize_markdown_preview.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.3.1_document_parsing_workbench`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

优化 Markdown 预览区域的阅读体验、空态/错误态和下载等产物操作，让解析结果从“原始文本块”提升为可阅读的工作区。

## 4. 背景说明

Markdown 预览是解析工作台最重要的产出展示。当前若仅以简单文本或工程化容器展示，用户很难判断解析质量和后续是否可入库。

## 5. 修改范围

允许修改：

- `apps/web/src/components/document/MarkdownPreview.vue`
- `apps/web/src/pages/DocumentWorkbench.vue`
- `apps/web/src/styles.css`
- `apps/web/src/components/common/`
- `docs/status/v0_3_1/status_task_v0_3_1_009_optimize_markdown_preview.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- Markdown 生成内容和后端产物结构；
- 使用不安全的 `v-html` 直接渲染策略；
- 上传、解析和轮询协议；
- 与本任务无关的发布中心逻辑。

## 7. 实施步骤

1. 检查当前 Markdown 预览容器、下载能力和错误处理。
2. 优化预览区布局、滚动、阅读宽度和基础排版样式。
3. 增加无产物、加载中、加载失败等空态与错误态。
4. 保留下载和进入发布中心等后续操作入口。
5. 验证不引入 `v-html`。
6. 运行本 task 要求的验证命令。
7. 生成对应 status 文档。

## 8. 验收标准

- Markdown 预览具备更好的阅读宽度和滚动体验；
- 无产物、加载中、错误态提示明确；
- 下载能力继续可用；
- 可从解析完成状态自然衔接到入库动作；
- 预览实现不使用 `v-html`。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 优化后的 Markdown 预览组件；
- 阅读样式和状态反馈；
- `docs/status/v0_3_1/status_task_v0_3_1_009_optimize_markdown_preview.md`。

## 11. 注意事项

- 重点优化阅读体验，不实现在线编辑器；
- 长文滚动不应干扰页面主操作区；
- 相关动作入口应保持与已有业务流程兼容。

## 12. 依赖关系

- 前置任务：Task 008 `add_document_detail_parse_timeline`
- 后续任务：Task 010
- 阻塞说明：发布中心默认承接解析完成后的产物入口。
