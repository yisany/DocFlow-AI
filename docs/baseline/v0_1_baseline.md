# v0.1 Baseline：文档解析闭环

## 1. 文档信息

- 版本：v0.1
- 状态：done
- 创建时间：2026-06-15
- 最后更新：2026-06-17
- 关联 mapping：`docs/mapping/v0_1_mapping.md`

## 2. 版本目标

完成 DocFlow AI 的首个可用业务闭环：用户通过 Web 上传 DOCX，API 持久化文档并创建异步任务，Worker 独立执行解析，用户可以查看进度、预览 Markdown 和下载产物。

## 3. 背景与问题

当前系统已有 DOCX 本地解析能力，但 API 只有根路由和健康检查，Celery 尚无业务任务，Web 仍是静态原型。解析能力无法被用户通过产品界面稳定使用，也无法在服务重启后查询任务和产物。

## 4. 版本范围

- 建立文档、版本、解析任务和解析产物的最小数据模型。
- 初版使用 SQLite，通过 SQLAlchemy 和 Alembic 管理访问与迁移。
- 提供安全的本地文件存储适配器和上传校验。
- API 创建解析任务，Worker 通过解析器协议异步执行转换。
- 通过 `LLM_ENABLE` 控制是否启用 LLM 解析；启用时必须提供 deepseek 相关配置。
- 实现任务状态流转、失败原因、幂等和受控重试。
- 提供文档上传、列表、详情、解析、任务查询、产物列表和下载 API。
- 将现有 Web 原型接入真实 API，支持上传、进度、预览、下载、失败展示和重试。
- 补充统一错误结构、分页、OpenAPI 描述和闭环测试。

## 5. 非目标范围

- RAGFlow 入库和索引状态管理。
- 知识库问答、SSE 和引用展示。
- DOCX 之外的其他文档格式。
- 云对象存储、用户权限和多租户隔离。
- 生产级高可用部署与大规模并发优化。

## 6. 设计原则

- API 只负责 HTTP 契约、校验和任务编排，不直接解析文档。
- Worker 通过 `DocumentParser` 协议调用解析器。
- 数据库保存业务元数据，文件内容通过存储适配器管理。
- v0.1 以 SQLite 降低本地闭环复杂度，模型设计避免绑定 SQLite 专属能力，保留后续迁移 PostgreSQL 的空间。
- 上传路径、扩展名和文件大小必须在边界处校验。
- Web 只访问 DocFlow API，不保存外部服务凭据。
- 单元测试使用临时目录和替身隔离数据库、Redis 与 Worker 边界。

## 7. Feature 拆分

| Feature | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Feature 001 | `docs/feature/v0_1/feature_v0_1_001_document_persistence.md` | 建立数据模型、迁移和本地存储 | done |
| Feature 002 | `docs/feature/v0_1/feature_v0_1_002_async_parse_jobs.md` | 实现异步解析、状态流转、幂等和重试 | done |
| Feature 003 | `docs/feature/v0_1/feature_v0_1_003_document_management_api.md` | 提供文档、任务和产物 HTTP 契约 | done |
| Feature 004 | `docs/feature/v0_1/feature_v0_1_004_web_document_workspace.md` | 接入上传、列表、预览、下载和重试界面 | done |
| Feature 005 | `docs/feature/v0_1/feature_v0_1_005_parse_workflow_acceptance.md` | 完成前后端闭环测试和版本验收 | done |
| Feature 006 | `docs/feature/v0_1/feature_v0_1_006_llm_parse_config.md` | 通过环境变量控制 LLM 解析和 deepseek 配置校验 | done |

## 8. 关键设计

核心状态流转：

```text
uploaded -> parsing -> parsed
                  -> failed
```

核心调用链：

```text
Web
  -> Document API
  -> database and local storage
  -> Celery queue
  -> Worker
  -> DocumentParser
  -> artifact records
  -> Web polling, preview and download
```

建议首版 HTTP 契约：

```text
POST /api/documents
GET  /api/documents
GET  /api/documents/{id}
POST /api/documents/{id}/parse
GET  /api/parse-jobs/{id}
GET  /api/documents/{id}/artifacts
GET  /api/artifacts/{id}/download
```

具体字段、状态码和错误码在对应 Feature 中定义，baseline 不提前固化未验证的实现细节。

## 9. 验收标准

- 用户可通过 Web 上传一个合法 DOCX 文件。
- 文档、版本、任务和产物信息可持久化，服务重启后仍可查询。
- API 创建任务后不阻塞等待解析完成。
- Worker 可独立完成转换并正确更新成功或失败状态。
- Web 可轮询并展示任务状态、进度和失败原因。
- 用户可预览 Markdown，并下载 ZIP 或单项产物。
- 重复请求和失败重试不会产生不可控的重复任务或错误覆盖。
- 后端测试、Ruff 检查和前端构建通过。
- `.env.example` 提供默认关闭的 `LLM_ENABLE=False`；设置为 `True` 后，缺少 `LLM_PROVIDER`、`LLM_BASE_URL`、`LLM_MODEL` 或 `LLM_API_KEY` 会阻止 LLM 解析成功。
- v0.1 的 LLM provider 仅支持 `deepseek`，其他 provider 必须明确报错。

## 10. 风险与限制

- 数据库事务与 Celery 投递之间需要处理一致性问题。
- SQLite 并发写能力有限，v0.1 只覆盖单机初版闭环，不作为高并发部署方案。
- 本地存储只适合单机或共享卷部署。
- 大文件上传、长任务和浏览器轮询需要设置明确限制。
- 解析进度可能只能提供阶段级信息，无法保证精确百分比。
- LLM 解析依赖外部模型服务，默认关闭；启用后任务成功率受本地密钥、网络和 deepseek 服务可用性影响。

## 11. 后续建议

闭环稳定后进入 v0.2，将标准化文档产物提交到 RAGFlow 并管理外部索引状态。

## 12. v0.1 收口结论

- 后端单元与集成测试、Ruff、Web 工作流验证脚本和 Web 构建已通过。
- 使用用户提供的 Redis、SQLite、本地 API、Celery Worker 和 Vite Web 完成真实解析闭环验收。
- Web 可展示已解析文档、Markdown 预览和产物下载项；v0.1 可提交给用户做 release 前确认。
