# Status：Task 015 web_upload_and_documents

## 1. 文档信息

- 版本：v0.1
- Task 编号：015
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_004_web_document_workspace.md`
- 关联 task：`docs/task/v0_1/task_015_web_upload_and_documents.md`
- 执行分支：`feature/v0.1_web_document_workspace`
- 生成时间：2026-06-16

## 2. 执行摘要

将 Web 工作台从静态原型改为读取真实文档 API，支持文件选择、拖拽上传、上传进度、文档列表刷新和详情展示。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `apps/web/src/App.vue` | 接入文档列表、上传、选中态和详情状态 |
| 修改 | `apps/web/src/styles.css` | 补充上传区、列表、详情和响应式布局样式 |
| 新增 | `apps/web/src/api/client.ts` | 提供上传、列表和详情 API 调用 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `fnm use 22; npm run build` | 通过 | `vue-tsc -b && vite build` 通过 |
| `npm test` | 未执行 | `apps/web/package.json` 未定义测试脚本 |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 文档列表来自真实 API | 是 | 页面调用 `listDocuments()` |
| 用户可选择或拖拽 DOCX 上传 | 是 | 文件输入和拖拽区均调用上传逻辑 |
| 上传成功后刷新并选中新文档 | 是 | 使用上传返回的 document id 刷新选中 |
| 上传失败显示安全错误 | 是 | 统一显示 `DocFlowApiError.message` |
| 保持响应式布局 | 是 | 样式覆盖桌面和窄屏布局 |

## 6. 遗留问题

- 当前仅做客户端扩展名提示；权威校验仍由后端上传 API 执行。

## 7. 风险与影响

浏览器上传进度依赖运行环境支持 `XMLHttpRequest.upload.onprogress`。

## 8. 后续建议

Feature 005 真实联调时应验证大文件上传和失败错误展示。

## 9. 分支状态

- 当前分支：`feature/v0.1_web_document_workspace`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是

