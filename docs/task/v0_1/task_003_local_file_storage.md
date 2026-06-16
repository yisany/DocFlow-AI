# Task 003：本地文件存储适配器

## 1. 文档信息

- 版本：v0.1
- Task 编号：003
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_001_document_persistence.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置任务：Task 001 数据库会话与核心模型
- 预期 status：`docs/status/v0_1/status_task_003_local_file_storage.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认 Task 001 已完成并生成对应 status；
2. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
3. 切换到 `feature/v0.1_document_persistence`；
4. 在该 feature 分支上完成本 task；
5. 完成后停留在该 feature 分支；
6. 不自动合并回 `dev`；
7. 不删除任何分支。

## 3. 任务目标

定义并实现本地文件存储边界，确保上传原文件和解析产物只能写入配置的存储根目录，并以受控相对存储键供数据库记录引用。

## 4. 背景说明

API、Worker 和解析器不应自行拼接物理路径。统一存储适配器可以隔离本地目录组织方式，并为后续云对象存储或共享卷部署保留替换空间。

## 5. 修改范围

允许修改：

- `apps/api/src/docflow_api/config.py`
- `packages/storage/` 或项目中确认的存储适配层目录
- `packages/shared/src/docflow_shared/`
- `tests/`
- `docs/status/v0_1/status_task_003_local_file_storage.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- DOCX 解析流水线内部产物结构；
- Web 前端业务页面；
- RAGFlow 客户端网络行为；
- Alembic 迁移脚本；
- 用户真实 `storage/` 数据；
- 与存储边界无关的大范围重构。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Task 001 status 和本 task。
2. 搜索仓库确认是否已有存储适配目录或命名约定。
3. 定义最小存储协议，覆盖写入、读取、存在性判断和受控路径解析。
4. 实现本地文件存储适配器，所有物理路径必须限制在 `storage_root` 内。
5. 约定数据库保存相对存储键，不暴露客户端绝对路径。
6. 增加临时目录测试，覆盖正常写入和路径穿越拒绝。
7. 运行本 task 要求的验证命令。
8. 生成对应 status 文档。

## 8. 验收标准

- 存储适配器可将文件写入配置的本地根目录。
- 返回值为受控相对存储键，可供数据库模型引用。
- 路径穿越、绝对路径逃逸和根目录外访问会被明确拒绝。
- 测试只使用临时目录，不清空或污染真实 `storage/`。
- API、Worker 和解析器无需知道物理目录组织细节。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_local_storage.py`
- `python -m ruff check packages apps tests/test_local_storage.py`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 本地存储协议与适配器。
- 存储配置补充。
- 存储安全测试。
- `docs/status/v0_1/status_task_003_local_file_storage.md`。

## 11. 注意事项

- 不实现上传 HTTP 路由。
- 不实现云对象存储。
- 不做文件去重、垃圾回收或生命周期清理策略。
- 不删除任何用户文件。
