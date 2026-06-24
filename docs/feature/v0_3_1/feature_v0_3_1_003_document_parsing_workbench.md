# Feature 003：文档解析工作台优化

## 1. 文档信息

- 版本：v0.3.1
- Feature 编号：003
- 状态：ready
- 关联 baseline：docs/baseline/v0_3_1_baseline.md
- 关联 mapping：docs/mapping/v0_3_1_mapping.md
- 推荐分支：feature/v0.3.1_document_parsing_workbench

## 2. 功能目标

优化文档上传、解析任务、Markdown 产物预览和产物操作体验，让用户能清晰理解单个文档从上传到解析完成的完整过程。

该 feature 完成后，文档解析页应成为一个稳定的“文档处理工作台”，支持用户查看状态、触发解析、重试失败任务、预览 Markdown 和进入后续入库流程。

## 3. 背景与问题

当前文档解析能力已经具备，但页面表现仍偏基础：

- 上传区不够突出；
- 文档列表和文档详情的关系不够清晰；
- 解析状态、错误信息和下一步动作表达不统一；
- Markdown 预览区域阅读体验有限；
- 解析完成后的“下载 / 入库 / 继续问答”等动作需要更明确。

因此，需要围绕“文档解析”这个核心流程重组页面。

## 4. 功能范围

- 使用 Naive UI 优化 DOCX 上传区；
- 优化文档列表，支持状态标签和基础筛选；
- 优化文档详情面板，展示文档元信息、解析状态和下一步动作；
- 使用步骤条或时间线展示解析流程；
- 优化 Markdown 预览区，包括空态、加载态、错误态和长文滚动；
- 保留 Markdown 下载能力；
- 保留重新解析或重试解析能力；
- 支持从解析完成状态进入知识库发布中心。

## 5. 非目标范围

- 不修改 DOCX 解析算法；
- 不修改 Markdown 生成格式；
- 不新增多版本产物对比；
- 不实现复杂全文编辑器；
- 不实现在线 Markdown 修改和保存；
- 不改变上传接口和解析任务接口协议。

## 6. 设计方案

### 6.1 页面布局

建议采用三栏或左右分栏布局：

- 左侧：文档列表、状态筛选、上传入口；
- 中间：当前文档详情、解析流程、操作按钮；
- 右侧或下方：Markdown 产物预览。

如果页面宽度不足，可将 Markdown 预览通过 Tab 或 Drawer 展示。

### 6.2 文档列表

文档列表建议展示：

- 文档名称；
- 上传时间或更新时间；
- 当前业务状态；
- 是否已有 Markdown 产物；
- 是否可提交入库；
- 下一步操作入口。

### 6.3 解析状态

解析状态建议统一映射为：

- 未解析；
- 解析中；
- 解析完成；
- 解析失败；
- 产物缺失；
- 可入库。

### 6.4 Markdown 预览

Markdown 预览应重点解决可读性：

- 使用固定阅读宽度；
- 长文滚动不影响页面主操作；
- 对标题、列表、表格、代码、引用等基础 Markdown 样式进行优化；
- 继续避免不安全的 HTML 注入策略；
- 当没有产物时展示明确空态。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| src/pages/DocumentWorkbench.vue | 新增 / 修改 | 文档解析工作台页面 |
| src/components/document/UploadPanel.vue | 新增 / 修改 | DOCX 上传区 |
| src/components/document/DocumentList.vue | 新增 / 修改 | 文档列表 |
| src/components/document/DocumentDetailPanel.vue | 新增 | 文档详情和操作区 |
| src/components/document/ParseJobTimeline.vue | 新增 | 解析任务流程展示 |
| src/components/document/MarkdownPreview.vue | 新增 / 修改 | Markdown 预览组件 |
| src/api 或 src/services | 修改 | 如有需要，仅做类型和调用复用，不改协议 |
| src/styles.css | 修改 | Markdown 阅读样式和页面布局补充 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 007 | docs/task/v0_3_1/task_v0_3_1_007_refactor_document_upload_list.md | 优化上传区和文档列表 | ready |
| Task 008 | docs/task/v0_3_1/task_v0_3_1_008_add_document_detail_parse_timeline.md | 新增文档详情和解析流程展示 | ready |
| Task 009 | docs/task/v0_3_1/task_v0_3_1_009_optimize_markdown_preview.md | 优化 Markdown 预览、空态和错误态 | ready |

## 9. 验收标准

- 用户可以上传 DOCX 并看到明确上传反馈；
- 文档列表可以展示不同文档状态；
- 用户选择文档后可以看到详情和解析流程；
- 解析中、解析完成、解析失败状态展示清晰；
- 解析失败时可以重试，并有明确错误提示；
- Markdown 预览阅读体验优于当前页面；
- 原有 Markdown 下载能力可用；
- 原有解析 API 调用和轮询逻辑不被破坏。

## 10. 风险与限制

- Markdown 预览长文渲染可能影响页面性能，需要控制滚动区域；
- 解析任务轮询状态如果和组件生命周期处理不当，可能导致重复请求；
- 不应为了样式改造改变解析产物格式。

## 11. 后续建议

完成本 feature 后，可以进入知识库发布中心优化，将解析完成后的产物自然衔接到 RAGFlow 入库流程。
