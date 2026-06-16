# Task 010：文档查询 API

## 1. 文档信息

- 版本：v0.1
- Task 编号：010
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_003_document_management_api.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置依赖：Task 009 文档上传 API
- 预期 status：`docs/status/v0_1/status_task_010_document_query_api.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认 Task 009 已完成并生成对应 status；
2. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
3. 切换到 `feature/v0.1_document_management_api`；
4. 在该 feature 分支上完成本 task；
5. 完成后停留在该 feature 分支；
6. 不自动合并回 `dev`；
7. 不删除任何分支。

## 3. 任务目标

实现 `GET /api/documents` 和 `GET /api/documents/{id}`，提供确定性排序、分页列表和文档详情查询。

## 4. 背景说明

上传完成后，Web 需要通过 API 查询已有文档、最新版本和当前状态。查询响应不能泄露内部 ORM 对象或物理存储路径。

## 5. 修改范围

允许修改：

- `apps/api/src/docflow_api/routes/`
- `apps/api/src/docflow_api/schemas/`
- `apps/api/src/docflow_api/services/`
- `tests/`
- `docs/status/v0_1/status_task_010_document_query_api.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 上传契约的已有响应字段；
- Worker 或 Celery 逻辑；
- 数据库模型字段和 Alembic 迁移；
- Web 前端；
- RAGFlow 客户端网络行为。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Task 009 status 和本 task。
2. 定义分页请求参数和统一分页响应 schema。
3. 实现文档列表服务，按创建时间倒序或稳定 ID 排序。
4. 实现文档详情服务，包含文档、版本和必要状态字段。
5. 对不存在的文档返回明确 404。
6. 增加 API 测试覆盖分页边界、排序和详情不存在。
7. 运行本 task 要求的验证命令。
8. 生成对应 status 文档。

## 8. 验收标准

- `GET /api/documents` 支持有边界的分页参数。
- 列表排序确定且测试固定。
- `GET /api/documents/{id}` 返回安全详情字段。
- 不存在文档返回明确错误结构和 404。
- 测试不依赖 Redis、Worker 或外部网络。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_document_query_api.py`
- `python -m ruff check apps/api/src/docflow_api tests/test_document_query_api.py`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 文档列表和详情路由。
- 分页与详情 schema。
- 查询服务和 API 测试。
- `docs/status/v0_1/status_task_010_document_query_api.md`。

## 11. 注意事项

- 不实现删除、搜索或批量操作。
- 不暴露服务器绝对路径。
- 不改变上传 API 的既有行为。
