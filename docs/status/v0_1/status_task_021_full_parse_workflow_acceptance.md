# Status：Task 021 full_parse_workflow_acceptance

## 1. 文档信息

- 版本：v0.1
- Task 编号：021
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_005_parse_workflow_acceptance.md`
- 关联 task：`docs/task/v0_1/task_021_full_parse_workflow_acceptance.md`
- 执行分支：`feature/v0.1_parse_workflow_acceptance`
- 生成时间：2026-06-16

## 2. 执行摘要

使用外部 Redis、SQLite、本地 API、Celery Worker 和 Vite Web 完成真实服务组合验收。验证了非法上传、DOCX 上传、任务创建、Worker 解析、产物查询、Markdown 下载和 Web 页面展示。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `docs/acceptance/v0_1_parse_workflow_acceptance.md` | 记录验收命令、闭环结果和发布建议 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `docker compose up -d redis` | 失败 | 无法连接 Docker Desktop Linux Engine |
| `redis-cli ping` | 失败 | 本机未找到 `redis-cli` |
| `Test-NetConnection -ComputerName 127.0.0.1 -Port 6379` | 失败 | `TcpTestSucceeded: False` |
| Python Redis client ping | 通过 | 外部 Redis 返回 `True` |
| `.\.venv\Scripts\python -m pip install -e ".[dev]"` | 通过 | 刷新 editable install，补齐 `docflow_storage` 包 |
| `.\.venv\Scripts\python -m alembic upgrade head` | 通过 | SQLite 迁移完成 |
| `GET /api/health` | 通过 | API 返回 `status: ok` |
| Celery Worker 启动 | 通过 | Worker connected and ready |
| API 解析闭环脚本 | 通过 | `final_status=parsed`，Markdown 下载 200 |
| Web 页面检查 | 通过 | 可见已解析文档、Markdown 预览和下载项 |
| `.\.venv\Scripts\python -m pytest` | 通过 | 149 passed, 1 warning |
| `.\.venv\Scripts\python -m ruff check .` | 通过 | All checks passed |
| `fnm use 22; npm --prefix apps/web test` | 通过 | Verified 19 checks |
| `fnm use 22; npm --prefix apps/web run build` | 通过 | Web build passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 包含服务启动命令和测试数据来源 | 是 | 已记录启动命令和受控 DOCX 来源 |
| 成功链路或阻塞点真实记录 | 是 | 外部 Redis 服务组合解析成功 |
| 至少一个失败路径被验证 | 是 | 非法上传返回 400；后端集成测试覆盖解析失败和重试 |
| 不依赖外部 RAGFlow 或 LLM | 是 | 未触达 RAGFlow、LLM；Redis 使用用户提供的局域网服务 |
| 不清空用户真实 `storage/` | 是 | 未执行清空或删除操作 |

## 6. 遗留问题

- Docker Desktop 本地 Redis 路径仍不可用；本次验收改用用户提供的外部 Redis。
- Web 页面展示已验证，文件上传动作本身通过 API 脚本完成，未通过浏览器文件选择器上传。

## 7. 风险与影响

外部 Redis 凭据只存在本地 `.env`，不得提交。Windows Worker 本地验收使用 `--pool=solo`。

## 8. 后续建议

v0.1 可提交给用户做 release 前确认；是否创建 release 分支仍需用户明确指令。

## 9. 分支状态

- 当前分支：`feature/v0.1_parse_workflow_acceptance`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
