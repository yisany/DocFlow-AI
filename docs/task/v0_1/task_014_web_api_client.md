# Task 014：Web API 客户端

## 1. 文档信息

- 版本：v0.1
- Task 编号：014
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_004_web_document_workspace.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置依赖：Feature 003 已完成
- 预期 status：`docs/status/v0_1/status_task_014_web_api_client.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.1_web_document_workspace`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

建立类型安全的 Web API 客户端和统一错误转换，所有请求使用 `/api` 前缀并匹配 Feature 003 的公开 HTTP 契约。

## 4. 背景说明

当前 Web 是静态原型，页面没有统一 API 边界。后续上传、列表、轮询、预览和下载都应通过同一个客户端访问 DocFlow API，避免组件散落 URL 拼接和错误解析。

## 5. 修改范围

允许修改：

- `apps/web/src/api/`
- `apps/web/src/**/*.test.ts`
- `apps/web/package.json`（仅在测试依赖确实缺失时）
- `docs/status/v0_1/status_task_014_web_api_client.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 后端 API、Worker 或数据库模型；
- Web 主页面交互和视觉布局；
- 外部服务密钥、构建变量或浏览器存储；
- 引入大型 UI 框架或重构设计系统。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Feature 003 status 和本 task。
2. 检查现有 Vite、TypeScript 和测试配置。
3. 新增 API 类型定义，覆盖文档、版本、任务、产物、分页和错误 envelope。
4. 新增 API client，封装上传、文档查询、解析任务、产物列表和下载 URL。
5. 统一解析 `detail.error.code/message`，转换为前端可展示错误。
6. 增加客户端测试，使用 `fetch` 替身覆盖成功和错误响应。
7. 运行本 task 要求的验证命令。
8. 生成对应 status 文档。

## 8. 验收标准

- 所有 API 调用使用 `/api` 前缀。
- TypeScript 类型与 Feature 003 公开响应一致。
- 错误响应统一转换为稳定前端错误对象。
- 上传 API 支持进度回调或记录不支持原因。
- 测试不依赖真实后端、Redis、Worker 或外部网络。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web run build`
- 如项目已有前端测试命令，运行对应 API client 测试。

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- Web API 类型定义。
- Web API client。
- 错误转换逻辑和测试。
- `docs/status/v0_1/status_task_014_web_api_client.md`。

## 11. 注意事项

- 不在本 task 中改造页面 UI。
- 不把 RAGFlow、LLM、数据库或 Redis 凭据写入前端。
- 不绕过 `/api` 前缀。
