# Task 023：LLM 解析配置开关

## 1. 文档信息

- 版本：v0.1
- Task 编号：023
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_006_llm_parse_config.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 预期 status：`docs/status/v0_1/status_task_023_llm_parse_config.md`

## 2. 分支要求

- 从 `dev` 创建或切换到 `feature/v0.1_llm_parse_config`。
- 在该 feature 分支完成本 task。
- 完成后停留在该 feature 分支。
- 不自动合并回 `dev`。
- 不删除任何分支。

## 3. 任务目标

新增 `LLM_ENABLE` 配置开关，使 MVP 默认继续使用规则解析；当用户显式设置 `LLM_ENABLE=True` 时，Worker 启用 LLM 解析，并在调用 LLM 前校验 deepseek 配置完整。

## 4. 背景说明

DOCX 解析流水线已有 LLM 重组代码，但 API/Worker 默认不会传递 `use_llm=True`。本 task 明确运行期开关和配置失败边界，避免空配置下产生误调用或不清晰行为。

## 5. 修改范围

- `.env.example`
- `packages/docx_parser/src/docx_parser/pipeline/processors/llm_rewriter.py`
- `apps/worker/src/docflow_worker/tasks/parse.py`
- `tests/test_pipeline_modules.py`
- `tests/test_parse_job_worker.py`
- `docs/baseline/v0_1_baseline.md`
- `docs/feature/v0_1/feature_v0_1_006_llm_parse_config.md`
- `docs/mapping/v0_1_mapping.md`
- `docs/status/v0_1/status_task_023_llm_parse_config.md`

## 6. 不允许修改范围

- 不修改解析产物格式。
- 不新增前端功能。
- 不新增 API 请求字段。
- 不引入新的模型供应商。
- 不把密钥写入代码、测试输出或文档示例。
- 不修改 RAGFlow 入库逻辑。

## 7. 实施步骤

1. 阅读 v0.1 baseline、mapping、文档驱动规范和相关代码。
2. 在 `.env.example` 新增 `LLM_ENABLE=False`。
3. 增加 LLM 开关读取和布尔校验。
4. 限制 `LLM_PROVIDER` 只能为 `deepseek`。
5. Worker 默认解析选项根据 `LLM_ENABLE` 设置 `use_llm`。
6. 补充配置校验和 Worker 传参测试。
7. 更新 baseline、feature、mapping 和 status 文档。
8. 运行后端相关测试。

## 8. 验收标准

- `.env.example` 中存在默认关闭的 `LLM_ENABLE=False`。
- `LLM_ENABLE=True` 时，Worker 默认传递 `ParseOptions(use_llm=True)`。
- 启用 LLM 调用时，四项配置 `LLM_PROVIDER`、`LLM_BASE_URL`、`LLM_MODEL`、`LLM_API_KEY` 不能为空。
- `LLM_PROVIDER` 不是 `deepseek` 时明确报错。
- 默认关闭时现有解析仍走规则重组。

## 9. 测试要求

必须运行：

- `.\.venv\Scripts\python.exe -m pytest tests/test_pipeline_modules.py tests/test_parse_job_worker.py`

如使用系统 Python 失败，必须记录失败原因。

## 10. 交付物

- 代码变更。
- 测试变更。
- `.env.example` 示例配置变更。
- baseline、feature、mapping 和 status 文档变更。

## 11. 注意事项

- 不输出或提交真实 LLM API key。
- 不扩大到前端按任务选择 LLM。
- 不自动合并回 `dev`。
