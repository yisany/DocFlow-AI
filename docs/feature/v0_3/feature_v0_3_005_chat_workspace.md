# Feature 005：问答工作台

## 1. 文档信息

- 版本：v0.3
- Feature 编号：005
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 推荐分支：`feature/v0.3_chat_workspace`

## 2. 功能目标

在 Vue 工作台中提供会话列表、历史消息、问题输入、流式回答展示和引用来源展示，使用户可以基于已入库知识库完成可追溯问答。

## 3. 背景与问题

当前 Web 页面仍以文档上传、解析和入库状态为主，缺少面向用户的问答入口。v0.3 需要让用户能创建会话、发送问题、查看流式回答，并在回答完成后查看引用来源。

## 4. 功能范围

- 增加前端会话和聊天 API 客户端。
- 展示会话列表、当前会话历史消息和消息状态。
- 支持发送问题并消费 SSE 增量回答。
- 展示引用文档、章节和片段摘要。
- 处理加载、空状态、失败状态和重试入口。
- 补充前端构建验证、关键 API 客户端测试或组件行为测试。
- 编写 v0.3 问答配置与验收说明。

## 5. 非目标范围

- 不在浏览器保存 RAGFlow、LLM 或数据库凭据。
- 不实现复杂权限、分享链接或多租户空间。
- 不实现富文本编辑器、语音输入或文件拖拽问答。
- 不对回答正确率做绝对承诺。
- 不改造整个前端设计系统。

## 6. 设计方案

前端只访问 DocFlow API。会话列表、消息历史和 SSE 发送问题均走 `/api` 前缀。UI 延续现有工作台风格，优先提供密集但清晰的操作界面，不新增外部服务密钥输入框。

建议最小交互：

```text
select/create conversation
  -> load messages
  -> submit question
  -> append streaming assistant message
  -> render citations and terminal status
```

引用展示应可定位到文档名、章节或片段；缺失字段时显示可用的来源信息。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| `apps/web/src/api/` | 修改 | 增加会话、消息和 SSE 客户端 |
| `apps/web/src/App.vue` | 修改 | 增加问答工作台界面或入口 |
| `apps/web/src/styles.css` | 修改 | 增加问答区域样式 |
| `apps/web/src/composables/` | 新增或修改 | 如需封装 SSE 状态管理 |
| `docs/` | 新增或修改 | 增加 v0.3 配置、验收或状态说明 |
| `tests/` 或 `apps/web` 测试 | 新增或修改 | 覆盖 API 客户端或组件状态 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 013 | `docs/task/v0_3/task_v0_3_013_web_chat_api_client.md` | 增加 Web 会话、消息和 SSE API 客户端 | ready |
| Task 014 | `docs/task/v0_3/task_v0_3_014_web_chat_workspace.md` | 实现会话列表、历史消息、流式回答和引用展示 | ready |
| Task 015 | `docs/task/v0_3/task_v0_3_015_web_chat_states_tests.md` | 覆盖前端状态、错误处理和构建验证 | ready |
| Task 016 | `docs/task/v0_3/task_v0_3_016_v0_3_acceptance.md` | 完成 v0.3 文档、测试和验收收口 | ready |

## 9. 依赖关系

- 前置 Feature：Feature 001、Feature 004。
- 后续 Feature：v0.4 或后续评测、权限和多格式扩展。
- 阻塞条件：SSE API 契约未稳定前，不应固化前端事件字段。

## 10. 验收标准

- 用户可在 Web 创建或选择会话并发送问题。
- Web 能展示流式增量回答、完成状态和失败状态。
- 回答完成后可展示引用来源。
- 页面刷新后可重新加载会话和历史消息。
- 前端不接触任何外部服务密钥。
- `npm --prefix apps/web run build` 可通过，或在 status 中记录失败原因。

## 11. 风险与限制

- 浏览器 EventSource 对 POST 支持有限，task 需要根据 API 契约选择 fetch 流或拆分请求。
- 长回答和大量引用可能影响布局，首版以基础可读性为主。
- SSE 断线重连不在首版范围内，但 UI 应显示失败或中断状态。

## 12. 后续建议

完成后执行 v0.3 收口，更新 mapping、status 和用户可运行的验证说明，再进入后续问答质量评测或多格式扩展版本。
