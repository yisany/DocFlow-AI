# Feature 004：Web 文档工作台

## 1. 文档信息

- 版本：v0.1
- Feature 编号：004
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 推荐分支：`feature/v0.1_web_document_workspace`

## 2. 功能目标

将现有 Vue 静态工作台接入真实 DocFlow API，使用户无需命令行即可上传 DOCX、查看文档和任务状态、预览 Markdown、下载产物并对失败任务发起重试。

## 3. 背景与问题

当前 `apps/web` 只有静态界面，没有 API 客户端、页面状态模型或业务交互。用户无法操作后端能力，也无法看到上传校验、异步进度和失败原因。

## 4. 功能范围

- 建立类型安全的 `/api` 客户端和统一错误转换。
- 实现文件选择、拖拽上传、客户端格式提示和上传进度。
- 实现文档列表、选中态和详情展示。
- 实现解析任务创建、状态轮询和轮询终止清理。
- 实现 Markdown 结果预览、ZIP 与单项产物下载。
- 实现空状态、加载状态、错误状态、失败原因和重试操作。
- 保持现有视觉风格，并满足基本键盘操作和响应式布局。
- 增加组件或页面测试，并通过 TypeScript 检查和 Vite 构建。

## 5. 非目标范围

- 重构完整设计系统或引入大型 UI 框架。
- 用户登录、权限、国际化和主题系统。
- 浏览器直连数据库、Redis、RAGFlow 或模型服务。
- 浏览器保存外部服务密钥。
- 实时 WebSocket；首版使用有边界的状态轮询。

## 6. 设计方案

Web 通过单一 API 模块访问 `/api`，页面组件不自行拼装 URL 或解释后端内部状态。共享 TypeScript 类型应与公开 HTTP 契约一致，但不直接复制数据库模型。

```text
file selection
  -> upload request and progress
  -> refresh document list
  -> create parse job
  -> bounded polling
  -> preview or error state
  -> artifact download or retry
```

轮询在任务完成、失败、页面卸载、切换文档或达到超时上限时停止，避免重复定时器和后台请求泄漏。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| `apps/web/src/App.vue` | 修改 | 从静态原型接入业务状态或拆分入口 |
| `apps/web/src/api/` | 新增 | 类型安全 API 客户端 |
| `apps/web/src/components/` | 新增 | 上传、列表、状态、预览和产物组件 |
| `apps/web/src/composables/` | 新增 | 任务轮询和页面状态复用逻辑 |
| `apps/web/src/styles.css` | 修改 | 补充业务状态样式，保持现有视觉 |
| `apps/web/src/**/*.test.ts` | 新增 | 关键交互和状态测试 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 014 | `docs/task/v0_1/task_014_web_api_client.md` | 建立 API 类型、客户端和错误处理 | done |
| Task 015 | `docs/task/v0_1/task_015_web_upload_and_documents.md` | 接入上传、列表和详情 | done |
| Task 016 | `docs/task/v0_1/task_016_web_parse_job_polling.md` | 接入任务创建、轮询和重试 | done |
| Task 017 | `docs/task/v0_1/task_017_web_artifact_preview.md` | 实现 Markdown 预览和产物下载 | done |
| Task 018 | `docs/task/v0_1/task_018_web_state_and_accessibility.md` | 完善状态反馈、测试和基础可访问性 | done |

## 9. 依赖关系

- 前置 Feature：Feature 003；真实任务轮询依赖 Feature 002。
- 后续 Feature：Feature 005。
- 可并行范围：API 契约确定后，可使用 Mock Service Worker 或测试替身开发页面，不依赖真实后端进程。

## 10. 验收标准

- 用户可选择或拖拽合法 DOCX 并看到上传进度与结果。
- 文档列表和详情来自真实 DocFlow API，而非静态演示数据。
- 用户可创建解析任务并看到任务状态变化，轮询能正确停止和清理。
- 失败任务展示后端提供的安全错误信息并允许显式重试。
- 解析成功后可预览 Markdown，并下载 ZIP 或单项产物。
- 所有请求使用 `/api` 前缀，前端不包含外部服务凭据。
- 前端关键状态测试通过，`npm --prefix apps/web run build` 通过。

## 11. 风险与限制

- 浏览器上传进度依赖所选 HTTP 客户端和运行环境支持。
- Markdown 预览必须防止不受信任 HTML 或脚本执行。
- 轮询间隔过短会增加 API 压力，过长会降低状态反馈速度。

## 12. 后续建议

完成后由 Feature 005 在真实服务组合下验证首个用户闭环，并基于结果修正文档和操作提示。
