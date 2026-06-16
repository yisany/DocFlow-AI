# Feature 003：文档管理 API

## 1. 文档信息

- 版本：v0.1
- Feature 编号：003
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 推荐分支：`feature/v0.1_document_management_api`

## 2. 功能目标

提供稳定、可测试的文档上传、查询、解析任务和产物下载 HTTP 契约，使 Web 能够完全通过 `/api` 前缀完成 DOCX 解析闭环。

## 3. 背景与问题

当前 FastAPI 只有根路由和 `/api/health`。数据库、存储和 Worker 能力即使完成，也需要由 API 进行输入校验、事务编排、任务投递和响应转换，且不能把内部模型或物理路径直接暴露给浏览器。

## 4. 功能范围

- 实现 DOCX multipart 上传并创建文档与版本记录。
- 实现文档分页列表和详情查询。
- 实现显式创建解析任务的接口。
- 实现解析任务状态、进度和错误查询。
- 实现文档产物列表、Markdown 内容预览和受控文件下载。
- 定义统一错误响应、分页结构和 OpenAPI 描述。
- 对不存在、状态冲突、非法上传和不可下载场景返回明确状态码。
- 使用依赖覆盖、临时存储和替身任务投递进行 API 测试。

## 5. 非目标范围

- 在 HTTP 请求内直接执行解析。
- 用户认证、权限、多租户或公开分享链接。
- 文档删除、批量操作和复杂搜索。
- RAGFlow 入库和问答 API。
- 向客户端返回服务器绝对路径、堆栈或内部异常对象。

## 6. 设计方案

HTTP 路由只处理协议层职责，业务编排放在应用服务中，持久化通过数据库依赖访问，文件读取通过存储适配器完成，任务投递通过可替换接口触发。

首版路由：

```text
POST /api/documents
GET  /api/documents
GET  /api/documents/{id}
POST /api/documents/{id}/parse
GET  /api/parse-jobs/{id}
GET  /api/documents/{id}/artifacts
GET  /api/artifacts/{id}/download
```

Markdown 预览可通过产物下载接口的受控媒体类型实现，或增加窄范围内容接口；最终方案在 Task 中依据 Web 使用方式确定。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| `apps/api/src/docflow_api/main.py` | 修改 | 注册文档、任务和产物路由 |
| `apps/api/src/docflow_api/routes/` | 新增 | HTTP 路由与请求校验 |
| `apps/api/src/docflow_api/schemas/` | 新增 | 请求、响应、分页和错误模型 |
| `apps/api/src/docflow_api/services/` | 新增或修改 | 文档、任务和产物编排 |
| `tests/test_api.py`、`tests/` | 修改或新增 | API 契约和错误路径测试 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 009 | `docs/task/v0_1/task_009_document_upload_api.md` | 实现 DOCX 上传契约 | done |
| Task 010 | `docs/task/v0_1/task_010_document_query_api.md` | 实现文档列表、详情和分页 | done |
| Task 011 | `docs/task/v0_1/task_011_parse_job_api.md` | 实现解析创建、状态和重试契约 | done |
| Task 012 | `docs/task/v0_1/task_012_artifact_api.md` | 实现产物列表、预览和下载 | done |
| Task 013 | `docs/task/v0_1/task_013_api_errors_and_openapi.md` | 统一错误结构并完善 OpenAPI | done |

## 9. 依赖关系

- 前置 Feature：Feature 001；任务创建和真实状态查询依赖 Feature 002。
- 后续 Feature：Feature 004、Feature 005。
- 可并行范围：Feature 002 进行期间，可先基于明确的服务接口和替身开发上传、列表、详情及产物契约。

## 10. 验收标准

- 所有首版路由均使用 `/api` 前缀并出现在 OpenAPI 中。
- 合法 DOCX 上传后返回稳定文档标识，非法文件返回统一错误结构。
- 文档列表支持确定性排序和有边界的分页参数。
- 创建解析任务不会阻塞等待解析结果，冲突状态有明确响应。
- 任务查询可展示状态、阶段进度和安全的失败原因。
- 产物接口只允许访问数据库登记且位于存储根目录内的文件。
- API 测试不依赖真实 Redis、Worker 或外部网络。

## 11. 风险与限制

- 上传请求中断可能留下临时文件，需要清理策略。
- 下载接口需要防止路径穿越、媒体类型欺骗和过大内存占用。
- 分页与错误模型一旦被 Web 使用，后续变更需保持兼容。

## 12. 后续建议

契约稳定后冻结首版 Web 所需字段，由 Feature 004 接入并在 Feature 005 中做完整闭环验收。
