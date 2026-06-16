# Task 016：Web 解析任务轮询

## 1. 文档信息

- 版本：v0.1
- Task 编号：016
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_004_web_document_workspace.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置依赖：Task 015 Web 上传与文档列表
- 预期 status：`docs/status/v0_1/status_task_016_web_parse_job_polling.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认 Task 015 已完成并生成对应 status；
2. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
3. 切换到 `feature/v0.1_web_document_workspace`；
4. 在该 feature 分支上完成本 task；
5. 完成后停留在该 feature 分支；
6. 不自动合并回 `dev`；
7. 不删除任何分支。

## 3. 任务目标

接入解析任务创建、状态轮询、失败展示和显式重试，使 Web 能展示异步解析状态并正确清理轮询。

## 4. 背景说明

Feature 002/003 已提供解析任务服务和 HTTP 契约。Web 首版使用有边界轮询，不引入 WebSocket。

## 5. 修改范围

允许修改：

- `apps/web/src/App.vue`
- `apps/web/src/components/`
- `apps/web/src/composables/`
- `apps/web/src/api/`
- `apps/web/src/styles.css`
- `apps/web/src/**/*.test.ts`
- `docs/status/v0_1/status_task_016_web_parse_job_polling.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 后端 API、Worker 或数据库模型；
- 产物预览和下载 UI；
- 外部服务密钥或浏览器持久化凭据；
- WebSocket 或后台无限轮询。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Task 015 status 和本 task。
2. 新增解析任务创建操作，基于当前选中文档调用 API。
3. 新增轮询 composable，支持开始、停止、完成、失败、切换文档和组件卸载清理。
4. 展示任务状态、进度、失败原因和重试按钮。
5. 对重复点击、任务活动中和不可重试状态做明确 UI 反馈。
6. 增加轮询清理和状态转换测试或验证记录。
7. 运行本 task 要求的验证命令。
8. 生成对应 status 文档。

## 8. 验收标准

- 用户可创建解析任务且请求不阻塞。
- 页面能轮询任务状态并在 `parsed` / `failed` 后停止。
- 切换文档或卸载时清理旧轮询。
- 失败状态展示后端安全错误信息并允许重试。
- 不使用实时 WebSocket 或无限后台轮询。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web run build`
- 如项目已有前端测试命令，运行轮询和重试相关测试。

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 解析任务创建、轮询和重试 UI。
- 轮询 composable。
- 状态测试或验证记录。
- `docs/status/v0_1/status_task_016_web_parse_job_polling.md`。

## 11. 注意事项

- 不实现产物预览和下载。
- 不引入 WebSocket。
- 不让轮询在后台无限运行。
