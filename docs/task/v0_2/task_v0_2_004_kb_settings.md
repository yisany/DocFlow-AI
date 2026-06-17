# Task 004：RAGFlow 知识库配置

## 1. 文档信息

- 版本：v0.2
- Task 编号：004
- 状态：ready
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_002_kb_configuration_mapping.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 预期 status：`docs/status/v0_2/status_task_v0_2_004_kb_settings.md`

## 2. 分支要求

Agent 执行本任务前，必须创建或切换到 `feature/v0.2_kb_configuration_mapping`，完成后停留在该分支，不自动合并回 `dev`。

## 3. 任务目标

在服务端配置中增加默认 RAGFlow 知识库数据集 ID，并补充示例环境变量与配置测试。

## 4. 背景说明

Feature 002 需要本地映射记录指向 RAGFlow 数据集。首版只支持服务端环境变量配置默认数据集，不引入 Web 密钥输入或知识库管理后台。

## 5. 修改范围

- `apps/api/src/docflow_api/config.py`
- `.env.example`
- `tests/test_api_config.py` 或新增配置测试文件

## 6. 不允许修改范围

- 不实现真实 RAGFlow 调用。
- 不向 Web 暴露 RAGFlow token。
- 不新增知识库管理 API。

## 7. 实施步骤

1. 增加服务端默认数据集配置字段。
2. 在 `.env.example` 只增加变量名和非敏感默认值。
3. 增加配置默认值和环境变量读取测试。
4. 运行相关测试与 ruff。

## 8. 验收标准

- 可通过 `DOCFLOW_RAGFLOW_DEFAULT_DATASET_ID` 配置默认数据集 ID。
- 默认值为空，不包含真实外部 ID 或 token。
- 配置测试覆盖默认值与环境变量读取。

## 9. 测试要求

- `.\.venv\Scripts\python.exe -m pytest tests/test_api_config.py -q`
- `.\.venv\Scripts\python.exe -m ruff check apps/api/src/docflow_api/config.py tests/test_api_config.py`

## 10. 交付物

- 配置代码变更。
- 配置测试。
- status 文档。
