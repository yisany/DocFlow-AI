# Task 006：入库状态模型与数据访问

## 1. 文档信息

- 版本：v0.2
- Task 编号：006
- 状态：ready
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_002_kb_configuration_mapping.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 前置任务：Task 004、Task 005
- 预期 status：`docs/status/v0_2/status_task_v0_2_006_indexing_status_model.md`

## 2. 分支要求

在 `feature/v0.2_kb_configuration_mapping` 分支执行，完成后不自动合并回 `dev`。

## 3. 任务目标

定义 DocFlow 内部入库状态与数据访问服务，支持创建映射记录、查询文档版本入库记录和更新状态。

## 4. 背景说明

RAGFlow 原始状态不能直接扩散到 DocFlow 内部枚举。Feature 002 需要稳定的内部状态和最小数据访问函数，供后续入库 Worker 和 API 使用。

## 5. 修改范围

- `packages/shared/src/docflow_shared/status.py`
- `apps/api/src/docflow_api/services/`
- `tests/`

## 6. 不允许修改范围

- 不实现真实上传、解析触发或状态轮询。
- 不实现 HTTP 路由和 Web 页面。
- 不保存外部服务密钥。

## 7. 实施步骤

1. 新增内部入库状态枚举。
2. 新增入库记录数据访问服务。
3. 增加状态更新、外部状态快照和错误摘要测试。
4. 回写 status、feature 和 mapping。

## 8. 验收标准

- 内部入库状态与 RAGFlow 外部状态分离。
- 可创建、查询和更新入库记录。
- 测试覆盖配置缺失、映射创建、映射查询和状态更新。

## 9. 测试要求

- `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_records.py tests/test_indexing_service.py -q`
- `.\.venv\Scripts\python.exe -m pytest -q`
- `.\.venv\Scripts\python.exe -m ruff check .`

## 10. 交付物

- 内部状态枚举。
- 数据访问服务。
- 测试。
- status 文档。
