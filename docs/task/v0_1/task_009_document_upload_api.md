# Task 009：文档上传 API

## 1. 文档信息

- 版本：v0.1
- Task 编号：009
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_003_document_management_api.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置依赖：Feature 001、Feature 002 已完成
- 预期 status：`docs/status/v0_1/status_task_009_document_upload_api.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
2. 从 `dev` 创建或切换到 `feature/v0.1_document_management_api`；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不删除任何分支。

## 3. 任务目标

实现 `POST /api/documents` DOCX multipart 上传契约，完成上传校验、受控存储写入、文档与版本记录创建，并返回稳定文档标识。

## 4. 背景说明

Feature 001 已提供数据库模型、本地存储和上传校验。Feature 003 需要先暴露上传入口，使 Web 能通过 DocFlow API 创建文档和版本记录，但不得在 HTTP 请求中执行解析。

## 5. 修改范围

允许修改：

- `apps/api/src/docflow_api/main.py`
- `apps/api/src/docflow_api/routes/`
- `apps/api/src/docflow_api/schemas/`
- `apps/api/src/docflow_api/services/`
- `tests/`
- `docs/status/v0_1/status_task_009_document_upload_api.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- Worker 解析执行逻辑；
- Celery 投递策略；
- 数据库模型字段和 Alembic 迁移；
- Web 前端页面；
- RAGFlow 客户端网络行为；
- 真实 `storage/` 用户数据。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Feature 001/002 status 和本 task。
2. 检查现有上传校验、存储适配器、数据库 session 依赖和 FastAPI 路由结构。
3. 新增文档上传路由，接收 multipart `file`。
4. 复用上传校验，拒绝非 DOCX、超限、危险文件名和路径穿越。
5. 将文件写入受控存储键，创建 `Document` 与 `DocumentVersion`。
6. 返回稳定响应模型，不暴露服务器绝对路径。
7. 增加 API 测试覆盖成功上传和非法上传。
8. 运行本 task 要求的验证命令。
9. 生成对应 status 文档。

## 8. 验收标准

- `POST /api/documents` 出现在 OpenAPI 中。
- 合法 DOCX 上传后创建文档和版本记录。
- 响应只包含业务标识、状态、文件名、大小等安全字段。
- 非 DOCX、超限、危险文件名返回明确错误。
- API 测试使用临时数据库和临时存储，不依赖真实 Redis、Worker 或外部网络。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_document_upload_api.py`
- `python -m ruff check apps/api/src/docflow_api tests/test_document_upload_api.py`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 文档上传路由。
- 请求/响应 schema。
- 上传编排服务。
- API 测试。
- `docs/status/v0_1/status_task_009_document_upload_api.md`。

## 11. 注意事项

- 不在本 task 中创建解析任务。
- 不在 HTTP 请求内执行 DOCX 解析。
- 不返回物理路径或内部异常堆栈。
