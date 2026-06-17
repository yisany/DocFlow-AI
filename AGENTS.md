# DocFlow AI Agent 指南

## 1. 项目定位

DocFlow AI 是面向多格式文档的解析、知识库构建与智能问答平台。仓库当前处于初始化阶段，目标链路为：上传 DOCX、异步解析、查看标准化产物、提交 RAGFlow 入库、基于知识库创建会话。

不要把规划能力当作已实现能力。当前实际状态如下：

- FastAPI 仅提供根路由和 `/api/health` 健康检查。
- Celery 仅完成 Redis broker/backend 初始化，尚无业务任务。
- `DocxParser.parse()` 已接入本地 DOCX 转换流水线，可生成 Markdown、JSON、图片与 ZIP 产物。
- RAGFlow 模块仅包含环境配置，尚未发起真实请求。
- Vue 页面是静态工作台原型，尚未接入上传和任务 API。

## 2. 技术栈

- Python 3.11+、FastAPI、Pydantic Settings、Celery、SQLAlchemy、SQLite（v0.1 初版）、Redis；PostgreSQL 作为后续部署演进选项。
- Vue 3、TypeScript、Vite；前端开发要求 Node.js 20+。
- Python 使用 `pytest` 测试、`ruff` 检查；前端构建包含 `vue-tsc` 类型检查。

## 3. 仓库结构与职责

```text
apps/api/                  HTTP 契约、配置和请求编排
apps/worker/               Celery 配置与后台任务执行
apps/web/                  Vue 3 Web 工作台
packages/document_parser/  格式无关的解析协议和数据模型
packages/docx_parser/      DOCX 解析器适配实现
packages/ragflow_client/   RAGFlow 配置、协议和 API 细节
packages/shared/           跨模块共享的稳定领域类型
deploy/docker/             API、Worker、Web 容器构建文件
docs/                      架构说明和文档驱动开发规范
storage/                   本地产物目录，不提交真实文档内容
tests/                     后端测试
```

模块边界必须保持清晰：

- API 负责校验、HTTP 契约和任务编排，不直接执行文档解析。
- Worker 通过 `DocumentParser` 协议调用解析器，不依赖具体 HTTP 路由。
- `packages/document_parser` 只能定义格式无关协议与模型。
- 格式解析器不得导入 `apps/api`，也不得直接写数据库记录。
- RAGFlow 的鉴权、请求和响应转换必须封装在 `packages/ragflow_client`。
- Web 只访问 DocFlow API，不接收、不保存外部服务密钥。
- 外部服务必须位于适配层之后；测试不得依赖真实网络服务。

## 4. 开始任务前

1. 先阅读用户指定的 task 文档及其关联 feature、baseline、mapping。
2. 再阅读 `README.md`、`docs/architecture/overview.md` 和 `docs/文档驱动开发规范.md`。
3. 检查当前分支和工作区状态，不覆盖或回退用户已有改动。
4. 搜索仓库确认真实文件、接口和配置，不臆造路径或已实现能力。
5. 修改前列出 3 至 6 条计划，优先选择最小、可验证的改动。

文档冲突时，遵循：用户当前明确指令 > task > feature > baseline > mapping > 文档驱动规范 > README/AGENTS/历史 status。

只有在对应文档目录和任务文档实际存在时，才执行完整的 baseline/feature/task/status 流程。不要为了普通的小改动虚构版本文档；若用户明确要求按 task 执行，则完成后必须生成或更新对应 status。

## 5. 文档驱动开发规则

`docs/文档驱动开发规范.md` 是后续任务拆分、执行、验收和状态回写的完整规范；AGENTS.md 只保留执行摘要，避免重复消耗上下文。

1. 新增开发任务优先按 baseline / feature / task / status / mapping 组织。
2. 执行 task 前必须阅读对应 task、feature、baseline、mapping、相关 status，以及本文件和 README。
3. 文档冲突优先级：用户当前明确指令 > task > feature > baseline > mapping > `docs/文档驱动开发规范.md` > README / AGENTS / 历史 status。
4. 默认只执行状态为 `ready` 的 task，或用户明确要求执行的 task。
5. 开始修改前必须确认分支、未提交用户改动、修改范围、验收标准、测试要求和高风险操作。
6. 文档驱动任务默认从 `dev` 创建或切换到 `feature/$version_$feature` 分支；完成后停留在 feature 分支。
7. 不自动合并回 `dev`，不自动创建 `release/*`，不自动合并到 `master` / `main`，不删除任何分支。
8. 只做 task 要求的最小变更；不擅自扩大范围、重构无关模块、改变公共接口或数据格式。
9. 完成 task 后必须生成或更新对应 status 文档，真实记录变更、测试结果、验收对照、风险、遗留问题和分支状态。
10. 不得伪造测试结果，不得跳过失败测试后声称完成。
11. 本项目 `docs/task/v*` 下的 task 编号必须按版本目录从 `001` 重新计数；task 文件必须命名为 `task_$version_$no_$desc.md`，例如 `task_v0_2_001_xxx.md`。创建或映射新版本 task 时，不得沿用上一版本的连续编号，除非用户先明确修改项目编号策略。

历史任务如仍使用 `tasks/` 目录或全局 Task 编号，应保持编号连续；新版本、新功能优先使用 `docs/baseline/`、`docs/feature/`、`docs/task/`、`docs/status/`、`docs/mapping/`。

## 6. 编码约定

### Python

- 兼容 Python 3.11，遵循 Ruff 配置：行宽 100，规则集 `E`、`F`、`I`、`UP`。
- 公共函数、方法和数据结构使用明确类型标注。
- 优先使用 `pathlib.Path`、标准库数据结构和显式异常处理。
- 配置统一通过 `pydantic-settings` 和环境变量读取，不在业务代码中散落环境读取逻辑。
- 解析器输入输出应使用 `ParseOptions`、`ParseResult` 等统一模型。
- 新增解析格式时实现 `DocumentParser` 协议，并保持 API 与具体格式解耦。
- 只为不直观的设计意图添加简短注释，不添加复述代码的注释。

### Web

- 使用 Vue 3 Composition API、`<script setup lang="ts">` 和严格 TypeScript。
- API 调用统一使用 `/api` 前缀；本地由 Vite 代理到 `localhost:8000`，容器内由 Nginx 代理到 `api:8000`。
- 不在前端代码、构建变量或浏览器存储中放置 RAGFlow、LLM 或数据库凭据。
- 保持现有页面视觉与组件风格，除非任务明确要求重构设计系统。

## 7. 配置与数据安全

- `.env`、Token、API Key、私钥、账号密码和真实文档内容不得提交或输出到日志。
- 示例配置只维护变量名和无敏感默认值；实际密钥由本地或部署环境变量提供。
- DocFlow 配置使用 `DOCFLOW_` 前缀，RAGFlow 配置使用 `RAGFLOW_` 前缀。
- 不主动添加遥测、分析上报或未经要求的外部网络调用。
- 测试产物使用临时目录；不要污染或清空 `storage/` 中的用户数据。

## 8. 测试与验证

行为变更必须增加或更新测试。先运行最窄检查，再扩大验证范围。

```powershell
# 后端单个测试文件
python -m pytest tests/test_api.py
python -m pytest tests/test_document_parser.py

# 后端完整验证
python -m pytest
python -m ruff check .

# 前端验证
npm --prefix apps/web run build
```

涉及服务联调时可使用：

```powershell
docker compose up -d redis
python -m uvicorn docflow_api.main:app --reload
celery -A docflow_worker.celery_app:celery_app worker --loglevel=INFO
npm --prefix apps/web run dev
```

v0.1 初版数据库使用 SQLite，本地不要求启动 PostgreSQL；后续切换 PostgreSQL 时再补充迁移与联调要求。

不要让单元测试依赖外部数据库服务、Redis、RAGFlow、LLM 或其他实时网络服务；使用依赖注入、替身或 mock 隔离边界。无法执行某项验证时，必须说明未执行的命令和原因，不得声称通过。

## 9. 变更与交付约束

- 优先小而可审查的 diff，不做与当前任务无关的重构、格式化或依赖升级。
- 公共 HTTP 契约、解析结果模型、状态枚举和环境变量发生变化时，同步更新测试与相关文档。
- 不自动删除分支、强制推送、清空数据、修改生产配置、合并到 `dev`/`main` 或发布版本。
- 提交信息采用简短 Conventional Commit 风格，如 `feat:`、`fix:`、`test:`、`docs:`、`refactor:`、`chore:`。
- 完成代码任务后，中文汇报变更摘要、修改文件、实际运行的验证命令、结果和已知限制。
