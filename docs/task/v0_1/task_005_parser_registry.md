# Task 005：解析器注册机制

## 1. 文档信息

- 版本：v0.1
- Task 编号：005
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_002_async_parse_jobs.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置依赖：Feature 001 已完成
- 预期 status：`docs/status/v0_1/status_task_005_parser_registry.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.1_async_parse_jobs`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

建立 Worker 侧解析器注册机制，首版只注册 DOCX，并通过 `DocumentParser` 协议按文件扩展名选择解析器。

## 4. 背景说明

Feature 002 的 Worker 执行流程需要先稳定解析器选择边界，避免业务任务直接依赖具体 `DocxParser` 实现。

## 5. 修改范围

允许修改：

- `apps/worker/src/docflow_worker/parsers/`
- `apps/worker/src/docflow_worker/`
- `packages/document_parser/`（仅在协议类型确有缺口时小范围修改）
- `tests/`
- `docs/status/v0_1/status_task_005_parser_registry.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- API HTTP 路由；
- Celery 解析任务执行逻辑；
- 数据库模型和 Alembic 迁移；
- DOCX 解析流水线内部实现；
- RAGFlow 客户端网络行为；
- 与解析器注册无关的大范围重构。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Feature 001 status 和本 task。
2. 检查现有 `DocumentParser` 协议与 `DocxParser` 实现。
3. 在 Worker 侧新增解析器注册表和默认注册函数。
4. 实现按扩展名选择解析器，未知格式返回明确异常。
5. 增加测试覆盖 DOCX 命中、未知格式拒绝和重复注册行为。
6. 运行本 task 要求的验证命令。
7. 生成对应 status 文档。

## 8. 验收标准

- 默认注册表包含且只包含 DOCX 解析器。
- `.docx` 输入可选择 `DocxParser`。
- 未知扩展名会被明确拒绝。
- 注册机制依赖 `DocumentParser` 协议，不导入 API 路由。
- 测试不依赖 Redis、外部数据库、RAGFlow 或真实网络服务。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_parser_registry.py`
- `python -m ruff check apps/worker/src/docflow_worker packages/document_parser/src tests/test_parser_registry.py`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- Worker 侧解析器注册表。
- 默认 DOCX 注册逻辑。
- 注册表测试。
- `docs/status/v0_1/status_task_005_parser_registry.md`。

## 11. 注意事项

- 不在本 task 中执行解析。
- 不新增 Celery 任务。
- 不实现 API 服务层或 HTTP 路由。
