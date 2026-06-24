# Status：Task 008 add_document_detail_parse_timeline

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：008
- 状态：done
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_003_document_parsing_workbench.md`
- 关联 task：`docs/task/v0_3_1/task_v0_3_1_008_add_document_detail_parse_timeline.md`
- 执行分支：`feature/v0.3.1_document_parsing_workbench`
- 生成时间：2026-06-24

## 2. 执行摘要

已新增 `DocumentDetailPanel` 和 `ParseJobTimeline`，将选中文档的元信息、解析阶段、错误提示和“前往发布中心”动作从主页面中抽离出来。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/web/src/components/document/DocumentDetailPanel.vue` | 文档详情组件 |
| 新增 | `apps/web/src/components/document/ParseJobTimeline.vue` | 解析流程展示组件 |
| 修改 | `apps/web/src/pages/DocumentWorkbench.vue` | 接入文档详情和解析流程区域 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `npm --prefix apps/web test` | 通过 | `Verified 49 web workspace workflow checks.` |
| `npm --prefix apps/web run build` | 通过 | `vue-tsc -b && vite build` 成功 |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 用户选择文档后可看到详情面板 | 是 | 已由 `DocumentDetailPanel` 承接 |
| 解析流程展示清晰区分不同阶段 | 是 | `ParseJobTimeline` 提供阶段条和进度表现 |
| 失败状态有错误提示和重试入口 | 是 | 时间线组件保留失败提示与重试动作 |
| 解析完成后可看到后续动作入口 | 是 | 已增加“前往发布中心”动作 |
| 现有轮询逻辑保持可用 | 是 | 轮询逻辑仍保留在父层状态中 |

## 6. 遗留问题

- 当前阶段条仍是轻量时间线，不包含完整历史时间戳；如后续后端提供更多任务节点信息，可再增强。

## 7. 风险与影响

详情与流程组件仍依赖父层传入 helper 函数，后续如果进一步抽出 view model，可减少 props 复杂度。

## 8. 后续建议

继续执行 Task 009，把 Markdown 预览和下载列表完全抽离成组件，形成完整文档工作台页面。

## 9. 分支状态

- 当前分支：`feature/v0.3.1_document_parsing_workbench`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
