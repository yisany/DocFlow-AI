# Feature 005：入库 API、Web 工作台与联调文档

## 1. 文档信息

- 版本：v0.2
- Feature 编号：005
- 状态：done
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 推荐分支：`feature/v0.2_indexing_workspace`

## 2. 功能目标

为用户提供 DocFlow API 和 Web 工作台中的入库操作、状态查看、失败提示和重试入口，并补充 `README.ragflow.md` 配置与联调说明，完成 v0.2 RAGFlow 入库闭环。

## 3. 背景与问题

即使后端具备入库能力，如果缺少 API 和 Web 操作入口，用户仍无法从文档工作台提交知识库、查看远端状态或处理失败。RAGFlow 配置和联调流程也需要独立说明，避免误用密钥或把真实服务纳入单元测试。

## 4. 功能范围

- 提供文档版本入库、状态查询、重试或重新入库 API。
- 在 Web 文档工作台展示入库状态、外部知识库目标、失败摘要和操作按钮。
- 为长时间索引提供轮询、加载状态和明确的失败反馈。
- 确保 Web 不接收、不保存、不展示 RAGFlow token。
- 编写 `README.ragflow.md`，说明配置变量、本地联调步骤、测试边界和常见故障。
- 完成后端 API 测试、前端构建或关键组件测试，以及必要的文档验收。

## 5. 非目标范围

- 不实现知识库问答、聊天会话或引用展示。
- 不在 Web 提供 RAGFlow token 输入框或密钥管理。
- 不实现复杂知识库管理后台。
- 不要求自动化测试访问真实 RAGFlow。
- 不创建 release 分支或合并到 `dev`。

## 6. 设计方案

API 继续遵守边界：HTTP 层只做校验、权限预留和任务编排，不直接执行文档解析或外部索引细节。Web 只调用 DocFlow API，通过内部状态展示用户可理解的入库进度。

建议 API 方向：

```text
POST /api/document-versions/{id}/indexing
GET  /api/document-versions/{id}/indexing
POST /api/indexing-records/{id}/retry
```

具体路由命名和响应模型由 task 结合现有 API 风格确认。Web 应复用现有工作台布局，新增状态区域和操作控件，不引入无关设计系统重构。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| `apps/api/src/docflow_api/` | 修改 | 入库创建、查询、重试 API 和响应模型 |
| `apps/web/src/` | 修改 | 入库状态展示、操作按钮、轮询和错误提示 |
| `docs/README.ragflow.md` 或 `README.ragflow.md` | 新增 | RAGFlow 配置与联调说明，路径由 task 确认 |
| `tests/` | 修改或新增 | 后端 API 测试和前端关键流程测试 |
| `apps/web/` | 修改 | API 客户端类型和构建验证 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 015 | `docs/task/v0_2/task_v0_2_015_indexing_api_contract.md` | 定义并实现入库创建、查询和重试 API | done |
| Task 016 | `docs/task/v0_2/task_v0_2_016_web_indexing_status.md` | 在 Web 展示入库状态、失败摘要和操作入口 | done |
| Task 017 | `docs/task/v0_2/task_v0_2_017_ragflow_readme.md` | 编写 RAGFlow 配置、联调和测试边界说明 | done |
| Task 018 | `docs/task/v0_2/task_v0_2_018_v0_2_acceptance.md` | 执行 v0.2 后端、前端和文档验收收口 | done |

## 9. 依赖关系

- 前置 Feature：Feature 001、Feature 002、Feature 003；重试入口依赖 Feature 004。
- 后续 Feature：v0.3 知识库会话、检索和问答。
- 阻塞条件：后端入库流程未稳定前，不应让 Web 暴露虚假的成功状态。

## 10. 验收标准

- 用户可通过 DocFlow API 对已解析文档版本发起入库。
- Web 可展示未入库、入库中、索引成功和失败状态。
- 失败状态有可理解摘要，并能在允许场景触发重试或重新入库。
- Web、构建产物和日志不包含 RAGFlow token。
- `README.ragflow.md` 说明配置变量、联调步骤、测试边界和常见故障。
- 自动化测试不依赖真实 RAGFlow 服务。

## 11. 风险与限制

- 长时间索引需要避免前端过度轮询。
- 若真实 RAGFlow 联调不可用，只能完成 mock 验收并在文档中记录限制。
- API 路由和响应模型需要与现有文档工作台契约保持一致。

## 12. 后续建议

v0.2 收口后进入 v0.3，基于成功入库的知识库实现会话创建、检索、流式回答和引用展示。
