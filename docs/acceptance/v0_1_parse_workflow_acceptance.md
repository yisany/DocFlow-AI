# v0.1 解析闭环验收记录

## 1. 验收信息

- 版本：v0.1
- Feature：Feature 005 解析闭环验收
- 执行分支：`feature/v0.1_parse_workflow_acceptance`
- 执行时间：2026-06-16
- 结论：done

## 2. 已完成验证

| 验证项 | 命令 | 结果 |
| --- | --- | --- |
| 后端完整测试 | `.\.venv\Scripts\python -m pytest` | 149 passed, 1 warning |
| 后端 Ruff | `.\.venv\Scripts\python -m ruff check .` | All checks passed |
| Web 工作流验证 | `fnm use 22; npm --prefix apps/web test` | Verified 19 checks |
| Web 构建 | `fnm use 22; npm --prefix apps/web run build` | build passed |
| Redis 连接 | Python Redis client ping | `True` |
| API 健康检查 | `GET /api/health` | `status: ok` |
| Worker 启动 | `celery ... worker --pool=solo` | connected and ready |
| Web 页面 | `http://127.0.0.1:3001` | 页面可加载 |
| 完整解析链路 | API 上传 DOCX、创建任务、轮询、查询产物、下载 Markdown | parsed |

## 3. 真实服务组合尝试

| 步骤 | 命令 | 结果 |
| --- | --- | --- |
| 启动 Redis | `docker compose up -d redis` | 失败：无法连接 Docker Desktop Linux Engine |
| 检查本机 Redis CLI | `redis-cli ping` | 失败：`redis-cli` 不存在 |
| 检查 6379 端口 | `Test-NetConnection -ComputerName 127.0.0.1 -Port 6379` | `TcpTestSucceeded: False` |
| 使用外部 Redis | Python Redis client ping | 通过 |
| 启动 API | `python -m uvicorn docflow_api.main:app --host 127.0.0.1 --port 8000` | 通过 |
| 启动 Worker | `celery -A docflow_worker.celery_app:celery_app worker --loglevel=INFO --pool=solo` | 通过 |
| 启动 Web | `npm run dev -- --host 127.0.0.1 --port 3001` | 通过 |

## 4. 闭环结果

- 非法上传返回 400。
- DOCX 上传返回 201。
- 解析任务创建返回 202。
- Worker 处理后任务状态为 `parsed`。
- 产物包含 `markdown`、`json`、`image` 和 `zip`。
- Markdown 下载返回 200。
- 文档详情状态为 `parsed`。
- Web 页面可展示已解析文档、Markdown 预览和下载项。

## 5. 替代覆盖

- `tests/test_backend_parse_workflow_integration.py` 使用临时 SQLite、临时存储和 Worker `process_parse_job()` 覆盖上传、创建任务、解析、产物查询、下载、解析失败和重试路径。
- Web 验证脚本覆盖上传入口、列表、错误状态、任务操作、产物区域和轮询清理契约。

## 6. 发布建议

v0.1 可提交给用户做 release 前确认。创建 release 分支、合并主分支或打 tag 仍需用户明确指令。
