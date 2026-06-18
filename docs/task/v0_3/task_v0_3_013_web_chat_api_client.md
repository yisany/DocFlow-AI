# Task 013：Web 问答 API 客户端

## 1. 文档信息

- 版本：v0.3
- Task 编号：013
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_005_chat_workspace.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 预期 status：`docs/status/v0_3/status_task_v0_3_013_web_chat_api_client.md`

## 2. 分支要求

创建或切换到 `feature/v0.3_chat_workspace`，完成后停留在该分支；不自动合并、发布或删除分支。

## 3. 任务目标

增加前端会话、消息和流式问答 API 客户端，为 Web 工作台接入后端问答能力提供类型安全封装。

## 4. 背景说明

Web 只能访问 DocFlow API，不能接触 RAGFlow、LLM 或数据库凭据。SSE 或 fetch 流解析需要集中封装，避免散落在组件中。

## 5. 修改范围

- `apps/web/src/api/client.ts`
- `apps/web/src/api/types.ts`
- `apps/web/src/composables/`（如需封装流式读取）
- `apps/web` 测试文件或脚本

## 6. 不允许修改范围

- 不实现完整 UI。
- 不在前端添加外部服务密钥输入或存储。
- 不直接访问 RAGFlow 或 LLM。
- 不大范围重构现有上传和入库 UI。

## 7. 实施步骤

1. 确认 Task 003 和 Task 011 已完成。
2. 阅读现有 Web API client 和类型风格。
3. 增加会话、消息、引用和 SSE 事件类型。
4. 实现创建会话、查询会话、加载历史和发送问题的客户端方法。
5. 增加必要测试或构建校验。
6. 生成对应 status 文档。

## 8. 验收标准

- 前端 API 类型覆盖会话、消息、引用和事件。
- 流式读取方法可被组件消费。
- API 调用统一使用 `/api` 前缀。
- 前端代码不包含外部服务凭据。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web run build`

如新增前端测试，必须同时运行对应测试命令。

## 10. 交付物

- Web 问答 API client 和类型。
- 构建或测试结果。
- `docs/status/v0_3/status_task_v0_3_013_web_chat_api_client.md`。

## 11. 注意事项

- 浏览器原生 EventSource 不支持 POST 时，应采用与后端契约一致的 fetch 流方案或先创建消息再订阅。
- 不要在 localStorage 保存敏感信息。
