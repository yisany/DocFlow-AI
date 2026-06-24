# Status：Task 007 refactor_document_upload_list

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：007
- 状态：done
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_003_document_parsing_workbench.md`
- 关联 task：`docs/task/v0_3_1/task_v0_3_1_007_refactor_document_upload_list.md`
- 执行分支：`feature/v0.3.1_document_parsing_workbench`
- 生成时间：2026-06-24

## 2. 执行摘要

已将文档上传区和文档列表拆分为 `UploadPanel`、`DocumentList` 组件，并由 `DocumentWorkbench` 页面统一组织，保留现有上传接口、DOCX 校验和文档选择交互。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/web/src/components/document/UploadPanel.vue` | 上传区组件 |
| 新增 | `apps/web/src/components/document/DocumentList.vue` | 文档列表组件 |
| 新增 | `apps/web/src/pages/DocumentWorkbench.vue` | 文档工作台页面 |
| 修改 | `apps/web/src/App.vue` | 文档工作台切换为页面组件承接 |
| 修改 | `apps/web/scripts/verify-workspace.mjs` | 校验脚本适配新组件结构 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `npm --prefix apps/web test` | 通过 | `Verified 49 web workspace workflow checks.` |
| `npm --prefix apps/web run build` | 通过 | `vue-tsc -b && vite build` 成功 |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 上传区更突出，仍支持 DOCX 上传 | 是 | 上传区组件化并保留 `accept=".docx"` |
| 文档列表清晰展示名称、状态和更新时间语义 | 是 | 列表复用状态标签组件 |
| 上传成功、失败、空态反馈明确 | 是 | 继续复用错误、空态和状态反馈组件 |
| 原有上传和选择文档流程可用 | 是 | 测试与构建通过 |
| 不破坏已有解析入口 | 是 | 解析入口继续由父层状态驱动 |

## 6. 遗留问题

- 当前上传入口仍通过父层触发输入框点击，后续若引入更正式路由或全局 action，可再抽象统一上传命令。

## 7. 风险与影响

校验脚本已从单文件实现改为检查页面与组件组合，后续继续拆分文档页、发布页、问答页时需要同步维护该脚本。

## 8. 后续建议

继续执行 Task 008 和 Task 009，补齐文档详情、解析流程和 Markdown 预览组件，进一步压缩 `App.vue` 的展示职责。

## 9. 分支状态

- 当前分支：`feature/v0.3.1_document_parsing_workbench`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
