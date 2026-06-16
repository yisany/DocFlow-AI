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
.\.venv\Scripts\python -m uvicorn docflow_api.main:app --reload
```

启动 Redis：

```powershell
docker compose up -d redis
```

v0.1 初版数据库使用 SQLite，本地开发不要求启动 PostgreSQL。

前端需要 Node.js 20+：

```powershell
cd apps/web
npm install
npm run dev
```

## 验证

```powershell
.\.venv\Scripts\python -m pytest
.\.venv\Scripts\python -m ruff check .
```

## 当前边界

- DOCX 解析器已通过统一 `DocumentParser` 协议接入，可离线生成 Markdown、JSON、图片与 ZIP 产物。
- RAGFlow 客户端当前只承载配置与接口边界，不发起真实网络调用。
- 所有密钥必须通过本地 `.env` 或部署环境变量提供。
