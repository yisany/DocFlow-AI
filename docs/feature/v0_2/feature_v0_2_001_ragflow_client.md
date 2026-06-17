# Feature 001：RAGFlow 客户端与错误边界

## 1. 文档信息

- 版本：v0.2
- Feature 编号：001
- 状态：done
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 推荐分支：`feature/v0.2_ragflow_client`

## 2. 功能目标

在 `packages/ragflow_client` 内建立真实 RAGFlow HTTP 适配边界，封装鉴权、请求构造、响应解析、超时控制和错误转换，为后续知识库配置、文档入库和状态同步提供稳定客户端能力。

## 3. 背景与问题

当前 RAGFlow 模块仅包含环境配置，尚未发起真实请求。API、Worker 和 Web 不能直接依赖 RAGFlow 原始接口细节，否则外部服务版本变化会扩散到 DocFlow 内部契约。

## 4. 功能范围

- 读取并校验 RAGFlow 基础配置，包括 base URL、API token、超时和重试相关参数。
- 定义客户端协议、请求模型、响应模型和错误类型。
- 封装鉴权 Header、URL 拼接、JSON / 文件请求和受控超时。
- 将鉴权失败、远端错误、超时、网络异常和无效响应转换为 DocFlow 可处理的错误结构。
- 为后续 Feature 暴露最小客户端方法，不在调用方散落 HTTP 细节。
- 使用 mock 或假传输层覆盖成功、失败和边界测试。

## 5. 非目标范围

- 不直接实现 DocFlow 文档入库业务流程。
- 不新增数据库模型或外部 ID 映射。
- 不实现 Web 页面或 API 操作入口。
- 不让单元测试访问真实 RAGFlow 服务。
- 不在前端或日志中暴露 RAGFlow Token。

## 6. 设计方案

`packages/ragflow_client` 作为唯一外部服务适配层。上层模块只依赖明确的 Python 方法、领域化响应和错误类型，不感知 HTTP 状态码、RAGFlow 原始字段或鉴权细节。

建议最小结构：

```text
RagflowSettings
  -> RagflowClient
  -> request / response DTO
  -> RagflowClientError subclasses
```

客户端方法应保持小而明确，优先覆盖知识库查询、文档上传、解析触发、文档状态查询和删除等后续 Feature 需要的基础调用。具体方法清单由 task 在阅读 RAGFlow 当前 API 后确认。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| `packages/ragflow_client/` | 修改或新增 | 客户端、配置、DTO、错误和测试替身 |
| `apps/api/src/docflow_api/config.py` | 修改 | 如需统一读取 RAGFlow 配置，仅暴露服务端配置 |
| `tests/` | 修改或新增 | 客户端配置、请求构造和错误转换测试 |
| `.env.example` | 修改 | 补充无敏感值的 RAGFlow 示例配置 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 001 | `docs/task/v0_2/task_v0_2_001_ragflow_settings_and_errors.md` | 定义 RAGFlow 配置、错误类型和客户端协议 | done |
| Task 002 | `docs/task/v0_2/task_v0_2_002_ragflow_http_client.md` | 实现 HTTP 客户端请求封装、鉴权、超时和响应解析 | done |
| Task 003 | `docs/task/v0_2/task_v0_2_003_ragflow_client_tests.md` | 使用假传输层覆盖成功、错误和无效响应场景 | done |

## 9. 依赖关系

- 前置 Feature：无，依赖 v0.1 已完成的解析闭环和配置边界。
- 后续 Feature：Feature 002、Feature 003、Feature 004。
- 阻塞条件：客户端错误边界未稳定前，不应让 API 或 Worker 直接调用 RAGFlow。

## 10. 验收标准

- RAGFlow API token 只在服务端配置和适配层内使用。
- 客户端可通过可替换传输层或 mock 完成单元测试。
- 超时、鉴权失败、远端错误、网络异常和无效响应有明确错误类型。
- 上层模块无需拼接 RAGFlow URL、Header 或解析原始错误响应。
- 自动化测试不依赖真实网络服务。

## 11. 风险与限制

- RAGFlow API 契约可能随版本变化，需要在 README 或 task 中记录验证版本。
- 首版客户端方法不应一次性覆盖全部 RAGFlow API，避免过度封装。
- 错误分类需要兼顾可观测性和避免泄露敏感响应内容。

## 12. 后续建议

完成后进入 Feature 002，基于客户端能力建立知识库配置和外部 ID 映射，而不是在业务层新增 HTTP 调用。
