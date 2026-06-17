# Task 019：后端集成测试

## 1. 文档信息

- 版本：v0.1
- Task 编号：019
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_005_parse_workflow_acceptance.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置依赖：Feature 001-004 已完成并生成对应 status
- 预期 status：`docs/status/v0_1/status_task_019_backend_integration_tests.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.1_parse_workflow_acceptance`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

补充后端版本级集成测试，覆盖文档上传、任务创建、解析产物登记、查询、下载和关键失败路径，确认前四个 Feature 的后端能力能够组成最小闭环。

## 4. 背景说明

Feature 001-003 已分别实现持久化、异步解析和 HTTP 契约，但仍需要一组更接近业务链路的后端集成测试来验证模块边界和状态流转。

## 5. 修改范围

允许修改：

- `tests/`
- `apps/api/` 中为测试暴露替身或修复验收缺陷所需的最小代码；
- `apps/worker/` 中为测试隔离或修复验收缺陷所需的最小代码；
- `packages/` 中为修复验收缺陷所需的最小代码；
- `docs/status/v0_1/status_task_019_backend_integration_tests.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 公共 HTTP 契约和已发布字段语义；
- 数据库模型或迁移结构；
- Web UI；
- 外部服务密钥、真实本地数据或生产配置；
- RAGFlow、LLM 或外部网络集成。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、前置 status 和本 task。
2. 检查现有后端测试、fixture、依赖覆盖和测试数据。
3. 增加或完善后端集成测试，使用临时数据库、临时存储和替身任务投递。
4. 覆盖成功上传、解析任务创建、产物查询和下载。
5. 覆盖至少一种非法上传、解析失败或重试相关失败路径。
6. 如发现 Feature 001-003 的验收缺陷，只做最小修复。
7. 运行后端测试和 Ruff。
8. 生成对应 status 文档。

## 8. 验收标准

- 后端集成测试不依赖真实 Redis、RAGFlow、LLM 或外部网络。
- 测试使用临时数据库和临时存储，不读取或清空用户 `storage/` 内容。
- 测试覆盖上传、任务创建、产物查询和下载的成功链路。
- 测试覆盖至少一个非法输入或失败路径。
- `python -m pytest` 和 `python -m ruff check .` 通过，或真实记录失败原因。

## 9. 测试要求

必须运行：

- `.\.venv\Scripts\python -m pytest`
- `.\.venv\Scripts\python -m ruff check .`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 后端集成测试。
- 必要的最小验收缺陷修复。
- `docs/status/v0_1/status_task_019_backend_integration_tests.md`。

## 11. 注意事项

- 不启动真实外部服务作为单元/集成测试前提。
- 不把真实文档、密钥或本地数据写入仓库。
- 不在本 task 中改造前端。
