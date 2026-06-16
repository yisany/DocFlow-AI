# Task 012：解析产物 API

## 1. 文档信息

- 版本：v0.1
- Task 编号：012
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_003_document_management_api.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置依赖：Task 011 解析任务 API
- 预期 status：`docs/status/v0_1/status_task_012_artifact_api.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认 Task 011 已完成并生成对应 status；
2. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
3. 切换到 `feature/v0.1_document_management_api`；
4. 在该 feature 分支上完成本 task；
5. 完成后停留在该 feature 分支；
6. 不自动合并回 `dev`；
7. 不删除任何分支。

## 3. 任务目标

实现文档产物列表、Markdown 预览和受控文件下载 API，确保只能访问数据库登记且位于存储根目录内的产物。

## 4. 背景说明

Worker 已登记 `ParseArtifact` 记录。Web 需要列出产物、预览 Markdown、下载 ZIP 或单项文件，但 API 不得把物理路径直接暴露给浏览器。

## 5. 修改范围

允许修改：

- `apps/api/src/docflow_api/routes/`
- `apps/api/src/docflow_api/schemas/`
- `apps/api/src/docflow_api/services/`
- `tests/`
- `docs/status/v0_1/status_task_012_artifact_api.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- Worker 产物登记逻辑；
- 数据库模型字段和 Alembic 迁移；
- 文档上传和解析任务契约的既有行为；
- Web 前端；
- RAGFlow 客户端网络行为。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Task 011 status 和本 task。
2. 实现 `GET /api/documents/{id}/artifacts`。
3. 实现 `GET /api/artifacts/{id}/download`，通过存储适配器解析受控路径。
4. 为 Markdown 产物提供可预览内容，优先复用下载接口的媒体类型。
5. 对不存在、文件丢失、路径越界、不可预览场景返回明确错误。
6. 增加测试覆盖产物列表、Markdown 内容、文件下载和拒绝非法访问。
7. 运行本 task 要求的验证命令。
8. 生成对应 status 文档。

## 8. 验收标准

- 产物列表只返回数据库登记产物。
- 下载接口只访问存储根目录内文件。
- Markdown 可用安全媒体类型预览。
- 不存在或文件丢失返回明确错误。
- 测试使用临时存储和临时数据库，不依赖外部服务。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_artifact_api.py`
- `python -m ruff check apps/api/src/docflow_api tests/test_artifact_api.py`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 产物列表和下载路由。
- 产物响应 schema。
- 产物访问服务和 API 测试。
- `docs/status/v0_1/status_task_012_artifact_api.md`。

## 11. 注意事项

- 不返回服务器绝对路径。
- 不允许任意 storage key 下载。
- 不新增删除或批量下载能力。
