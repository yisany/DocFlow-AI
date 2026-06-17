# RAGFlow 入库配置与联调

本文档说明 DocFlow AI v0.2 对接 RAGFlow 的本地配置、联调顺序、测试边界和常见故障。不要把真实 token、账号密码或私有服务地址提交到仓库。

## 配置变量

DocFlow 使用 `DOCFLOW_` 前缀读取本地服务配置：

| 变量 | 说明 |
| --- | --- |
| `DOCFLOW_DATABASE_URL` | DocFlow 数据库连接，v0.2 本地默认 SQLite |
| `DOCFLOW_REDIS_URL` | Celery broker/backend 使用的 Redis 地址 |
| `DOCFLOW_STORAGE_ROOT` | 上传文件、解析产物和下载产物的本地存储目录 |
| `DOCFLOW_RAGFLOW_DEFAULT_DATASET_ID` | 默认提交入库的 RAGFlow dataset id |

RAGFlow 客户端使用 `RAGFLOW_` 前缀读取外部服务配置：

| 变量 | 说明 |
| --- | --- |
| `RAGFLOW_BASE_URL` | RAGFlow 服务地址，例如本地或测试环境地址 |
| `RAGFLOW_API_KEY` | RAGFlow API key，只能放在本地 `.env` 或部署环境变量中 |
| `RAGFLOW_TIMEOUT` | 普通请求超时时间，默认 `30.0` 秒 |
| `RAGFLOW_UPLOAD_TIMEOUT` | 文档上传请求超时时间，默认 `60.0` 秒 |

Web 不读取、不接收、不保存 `RAGFLOW_API_KEY`。浏览器只访问 DocFlow API 的 `/api` 路由。

## 本地联调顺序

1. 复制示例环境文件并填写本地值：

```powershell
Copy-Item .env.example .env
```

2. 至少配置以下变量：

```powershell
DOCFLOW_RAGFLOW_DEFAULT_DATASET_ID=<dataset-id>
RAGFLOW_BASE_URL=<ragflow-base-url>
RAGFLOW_API_KEY=<api-key>
```

3. 启动 Redis：

```powershell
docker compose up -d redis
```

4. 执行数据库迁移：

```powershell
.\.venv\Scripts\python -m alembic upgrade head
```

5. 启动 API：

```powershell
.\.venv\Scripts\python -m uvicorn docflow_api.main:app --reload
```

6. 启动 Worker：

```powershell
.\.venv\Scripts\celery -A docflow_worker.celery_app:celery_app worker --loglevel=INFO
```

7. 启动 Web：

```powershell
npm --prefix apps/web run dev
```

8. 在 Web 工作台上传 DOCX，完成解析后点击“提交入库”，观察入库状态从提交中、解析中或索引中进入已入库或失败。

## API 验证入口

常用 API：

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| `POST` | `/api/document-versions/{id}/indexing` | 对文档版本发起入库 |
| `GET` | `/api/document-versions/{id}/indexing` | 查询文档版本入库记录 |
| `POST` | `/api/indexing-records/{id}/retry` | 重试失败入库记录 |

API 响应会包含 dataset id、远端 document id、远端状态、错误摘要、重试次数和当前有效标记，但不会包含 RAGFlow token。

## 自动化测试边界

自动化测试不得访问真实 RAGFlow、Redis 或外部网络服务。当前测试使用以下方式隔离外部边界：

- 后端 API 测试通过依赖覆盖记录入队 ID，不启动真实 Celery worker。
- Worker 测试使用假 RAGFlow 客户端，不发送真实 HTTP 请求。
- 前端测试只做本地源码约束检查和构建验证。

推荐验证命令：

```powershell
.\.venv\Scripts\python -m pytest tests/test_indexing_api.py tests/test_indexing_worker.py tests/test_indexing_retry_replace.py -q
$env:LLM_ENABLE='False'; .\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m ruff check .
npm --prefix apps/web test
npm --prefix apps/web run build
```

## 常见故障

| 现象 | 可能原因 | 处理建议 |
| --- | --- | --- |
| API 返回 `indexing_request_invalid` | `DOCFLOW_RAGFLOW_DEFAULT_DATASET_ID` 未配置 | 在 `.env` 中填写默认 dataset id 后重启 API |
| Worker 报 `RAGFlow not configured` | `RAGFLOW_BASE_URL` 或 `RAGFLOW_API_KEY` 缺失 | 在本地环境变量中补齐 RAGFlow 配置 |
| 入库状态长时间停留在索引中 | RAGFlow 仍在解析或向量化 | 稍后刷新状态，必要时检查 RAGFlow 控制台 |
| 入库失败且可重试 | 远端临时错误、超时或限流 | 在 Web 点击“重试入库”，或调用 retry API |
| 旧版本仍可在 RAGFlow 检索 | v0.2 只做本地替换标记 | 后续可在 RAGFlow 删除接口稳定后补充远端删除或停用 |

## 安全要求

- 不提交 `.env`。
- 不在日志、截图、Issue、PR 或文档中粘贴 `RAGFLOW_API_KEY`。
- 不在 Web 代码、构建变量或浏览器存储中放置外部服务密钥。
- 使用共享测试环境时，为 DocFlow 单独创建测试 dataset，避免污染生产知识库。
