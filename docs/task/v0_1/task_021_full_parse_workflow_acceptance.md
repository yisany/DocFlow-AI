# Task 021：完整解析闭环验收

## 1. 文档信息

- 版本：v0.1
- Task 编号：021
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_005_parse_workflow_acceptance.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置依赖：Task 020 Web 工作流测试
- 预期 status：`docs/status/v0_1/status_task_021_full_parse_workflow_acceptance.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认 Task 020 已完成并生成对应 status；
2. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
3. 切换到 `feature/v0.1_parse_workflow_acceptance`；
4. 在该 feature 分支上完成本 task；
5. 完成后停留在该 feature 分支；
6. 不自动合并回 `dev`；
7. 不删除任何分支。

## 3. 任务目标

执行或记录 v0.1 真实服务组合的完整解析闭环验收，确认 SQLite、Redis、API、Worker 和 Web 的本地运行链路可按文档复现。

## 4. 背景说明

单元和集成测试不能完全覆盖多进程服务组合、Vite 代理、Celery 投递和浏览器操作。需要一次版本级闭环验收记录。

## 5. 修改范围

允许修改：

- `docs/status/v0_1/status_task_021_full_parse_workflow_acceptance.md`
- `docs/acceptance/` 或同类验收记录目录；
- 仅为修复闭环验收缺陷所需的最小代码。

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 生产部署配置；
- 数据库迁移结构；
- 真实用户 `storage/` 数据；
- 外部服务密钥；
- RAGFlow、LLM 或外部网络服务。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Task 020 status 和本 task。
2. 准备受控 DOCX fixture 或复用测试 fixture。
3. 尝试按 README 启动 Redis、API、Worker 和 Web，或记录当前环境无法启动的原因。
4. 验证上传、任务创建、轮询、产物预览和下载链路。
5. 验证非法上传、解析失败、Worker 暂停或重试中的至少一个失败路径。
6. 记录服务启动命令、验收步骤、结果、失败原因和环境限制。
7. 如发现缺陷，只做最小修复并重新验证。
8. 生成对应 status 文档。

## 8. 验收标准

- 验收记录包含服务启动命令和测试数据来源。
- 成功链路或无法完成的阻塞点被真实记录。
- 至少一个失败路径被验证或记录无法验证原因。
- 不依赖外部 RAGFlow、LLM 或真实网络服务。
- 未清空或覆盖用户真实 `storage/` 数据。

## 9. 测试要求

必须运行或记录原因：

- `docker compose up -d redis`
- `.\.venv\Scripts\python -m uvicorn docflow_api.main:app --reload`
- `.\.venv\Scripts\celery -A docflow_worker.celery_app:celery_app worker --loglevel=INFO`
- `npm --prefix apps/web run dev`

如无法执行完整服务组合，必须在 status 文档中记录阻塞原因、已完成替代验证和影响范围。

## 10. 交付物

- 完整闭环验收记录。
- 必要的最小验收缺陷修复。
- `docs/status/v0_1/status_task_021_full_parse_workflow_acceptance.md`。

## 11. 注意事项

- 不自动清理用户真实数据目录。
- 不把无法验证的项写成已通过。
- 不自动创建 release 分支。
