# Status：Task 023 LLM 解析配置开关

## 1. 文档信息

- 版本：v0.1
- Task 编号：023
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_006_llm_parse_config.md`
- 关联 task：`docs/task/v0_1/task_023_llm_parse_config.md`
- 执行分支：`feature/v0.1_llm_parse_config`
- 生成时间：2026-06-17

## 2. 执行摘要

已新增 `LLM_ENABLE` 开关，默认关闭 LLM 解析；当环境变量设置为 `True` 时，Worker 默认传递 `ParseOptions(use_llm=True)`，并由 LLM 配置加载逻辑校验 deepseek provider 和必要配置。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `.env.example` | 新增 `LLM_ENABLE=False`，示例 provider 改为 `deepseek` |
| 修改 | `packages/docx_parser/src/docx_parser/pipeline/processors/llm_rewriter.py` | 增加 LLM 开关读取、布尔解析、provider 限制和配置完整性校验 |
| 修改 | `apps/worker/src/docflow_worker/tasks/parse.py` | Worker 默认解析选项根据 `LLM_ENABLE` 设置 `use_llm` |
| 修改 | `tests/test_pipeline_modules.py` | 增加 LLM 开关、非法值、缺配置和 provider 限制测试 |
| 修改 | `tests/test_parse_job_worker.py` | 增加 Worker 传递 `use_llm` 的测试 |
| 修改 | `docs/baseline/v0_1_baseline.md` | 增加 Feature 006 和 LLM 配置验收要求 |
| 新增 | `docs/feature/v0_1/feature_v0_1_006_llm_parse_config.md` | 新增 feature 文档 |
| 新增 | `docs/task/v0_1/task_023_llm_parse_config.md` | 新增 task 文档 |
| 修改 | `docs/mapping/v0_1_mapping.md` | 增加 Feature 006、Task 023 和状态映射 |
| 新增 | `docs/status/v0_1/status_task_023_llm_parse_config.md` | 记录本 task 执行结果 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `python -m pytest tests/test_pipeline_modules.py tests/test_parse_job_worker.py` | 失败 | 系统 Python 缺少 `pydantic_settings`，测试收集失败 |
| `.\.venv\Scripts\python.exe -m pytest tests/test_pipeline_modules.py tests/test_parse_job_worker.py` | 通过 | 60 passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| `.env.example` 中存在默认关闭的 `LLM_ENABLE=False` | 是 | 已新增 |
| `LLM_ENABLE=True` 时 Worker 默认传递 `ParseOptions(use_llm=True)` | 是 | 已通过 Worker 测试覆盖 |
| 启用 LLM 调用时四项配置不能为空 | 是 | `load_llm_settings` 校验 provider、base URL、model、API key |
| `LLM_PROVIDER` 不是 `deepseek` 时明确报错 | 是 | 已新增测试覆盖 |
| 默认关闭时现有解析仍走规则重组 | 是 | Worker 默认传递 `use_llm=False`，现有解析测试保持通过 |

## 6. 遗留问题

- 暂无已知遗留问题。

## 7. 风险与影响

- 启用 `LLM_ENABLE=True` 后，解析任务会依赖 deepseek 配置、网络和外部服务可用性。
- 当前开关是全局环境变量，不能按单个文档或任务单独控制。

## 8. 后续建议

后续可增加 API 级 `use_llm` 参数、前端开关、调用失败分类和模型调用审计。

## 9. 分支状态

- 当前分支：`feature/v0.1_llm_parse_config`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
