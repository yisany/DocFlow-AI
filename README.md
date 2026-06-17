# DocFlow AI

DocFlow AI 是一个面向多格式文档的解析、知识库构建与智能问答平台。当前仓库处于初始化阶段，第一条交付链路是：上传 DOCX、异步解析、查看产物、提交 RAGFlow 入库、基于知识库创建会话。

## 项目结构

```text
apps/api/                  FastAPI 接口服务
apps/worker/               Celery 异步任务进程
apps/web/                  Vue 3 Web 工作台
packages/document_parser/  统一解析器协议
packages/docx_parser/      DOCX 解析器适配层
packages/ragflow_client/   RAGFlow 集成边界
packages/shared/           公共领域类型
deploy/docker/             容器构建配置
docs/architecture/         架构决策与边界说明
tests/                     后端基础测试
```

## 本地开发

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
Copy-Item .env.example .env
.\.venv\Scripts\python -m alembic upgrade head
.\.venv\Scripts\python -m uvicorn docflow_api.main:app --reload
```

启动 Redis：

```powershell
docker compose up -d redis
```

v0.1 初版数据库使用 SQLite，本地开发不要求启动 PostgreSQL。

启动 Worker：

```powershell
.\.venv\Scripts\celery -A docflow_worker.celery_app:celery_app worker --loglevel=INFO
```

前端需要 Node.js 20+：

```powershell
cd apps/web
npm install
npm run dev
```

v0.1 闭环验证建议顺序：

```powershell
docker compose up -d redis
.\.venv\Scripts\python -m alembic upgrade head
.\.venv\Scripts\python -m uvicorn docflow_api.main:app --reload
.\.venv\Scripts\celery -A docflow_worker.celery_app:celery_app worker --loglevel=INFO
npm --prefix apps/web run dev
```

然后访问 `http://127.0.0.1:3000`，上传一个受控 DOCX，创建解析任务，等待 Worker 完成后预览 Markdown 并下载产物。

## 验证

```powershell
.\.venv\Scripts\python -m pytest
.\.venv\Scripts\python -m ruff check .
npm --prefix apps/web test
npm --prefix apps/web run build
```

如果 `docker compose up -d redis` 失败，请先确认 Docker Desktop 已启动；如果 6379 端口被占用，请调整 `DOCFLOW_REDIS_URL` 和 Redis 端口映射。

## 当前边界

- DOCX 解析器已通过统一 `DocumentParser` 协议接入，可离线生成 Markdown、JSON、图片与 ZIP 产物。
- RAGFlow 客户端当前只承载配置与接口边界，不发起真实网络调用。
- 所有密钥必须通过本地 `.env` 或部署环境变量提供。
- v0.1 本地闭环依赖 Redis、API、Worker 和 Web 同时运行；完整服务组合验收需本机 Docker/Redis 可用。
