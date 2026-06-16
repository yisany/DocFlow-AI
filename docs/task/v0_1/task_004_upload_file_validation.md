# Task 004：上传文件安全校验

## 1. 文档信息

- 版本：v0.1
- Task 编号：004
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_001_document_persistence.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置任务：Task 003 本地文件存储适配器
- 预期 status：`docs/status/v0_1/status_task_004_upload_file_validation.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认 Task 003 已完成并生成对应 status；
2. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
3. 切换到 `feature/v0.1_document_persistence`；
4. 在该 feature 分支上完成本 task；
5. 完成后停留在该 feature 分支；
6. 不自动合并回 `dev`；
7. 不删除任何分支。

## 3. 任务目标

实现 DOCX 上传边界的最小安全校验，覆盖扩展名、文件大小、文件名和路径安全，供后续上传 API 复用。

## 4. 背景说明

上传入口必须先拒绝非 DOCX、超限文件、危险文件名和路径穿越输入，避免 API 或存储适配器接收不可信路径和不受控文件内容。

## 5. 修改范围

允许修改：

- `apps/api/src/docflow_api/config.py`
- `apps/api/src/docflow_api/`
- `packages/shared/src/docflow_shared/`
- `tests/`
- `docs/status/v0_1/status_task_004_upload_file_validation.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 完整文档上传 HTTP 路由；
- Celery 任务投递或执行逻辑；
- DOCX 解析流水线；
- RAGFlow 客户端网络行为；
- Alembic 迁移脚本；
- 生产配置、密钥或真实 `storage/` 数据。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Task 003 status 和本 task。
2. 搜索现有上传、配置和错误处理约定。
3. 增加上传大小限制配置，使用安全默认值。
4. 实现文件名、扩展名、大小和路径安全校验函数。
5. 为校验失败定义明确异常或错误结果，便于后续 API 映射 HTTP 响应。
6. 增加测试覆盖合法 DOCX、非 DOCX、超限、空文件名、危险文件名和路径穿越。
7. 运行本 task 要求的验证命令。
8. 生成对应 status 文档。

## 8. 验收标准

- 合法 `.docx` 文件名和大小可通过校验。
- 非 DOCX、超限文件、危险文件名和路径穿越输入会被明确拒绝。
- 校验逻辑不依赖真实网络、Redis、RAGFlow 或外部数据库。
- 校验结果可被后续上传 API 稳定复用。
- 测试不写入用户真实 `storage/` 数据。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_upload_validation.py`
- `python -m ruff check apps/api/src/docflow_api packages/shared/src/docflow_shared tests/test_upload_validation.py`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 上传文件安全校验逻辑。
- 上传限制配置。
- 校验测试。
- `docs/status/v0_1/status_task_004_upload_file_validation.md`。

## 11. 注意事项

- 不在本 task 中实现完整上传 API。
- 不读取或写入真实用户文件。
- 不将校验失败静默吞掉。
- 不引入外部网络调用。
