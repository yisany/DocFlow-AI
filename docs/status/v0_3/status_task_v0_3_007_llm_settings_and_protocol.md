# Status：Task 007 llm_settings_and_protocol

## 1. 文档信息

- 版本：v0.3
- Task 编号：007
- 状态：done
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_003_answer_generation.md`
- 关联 task：`docs/task/v0_3/task_v0_3_007_llm_settings_and_protocol.md`
- 执行分支：`feature/v0.3_answer_generation`
- 生成时间：2026-06-18

## 2. 执行摘要

新增服务端 LLM 配置、供应商无关协议、流式 delta 模型、错误类型和测试用静态 LLM 客户端。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `apps/api/src/docflow_api/config.py` | 新增 `DOCFLOW_LLM_*` 配置读取 |
| 修改 | `.env.example` | 补充服务端 LLM 配置变量名，敏感默认值为空 |
| 新增 | `apps/api/src/docflow_api/services/llm.py` | 新增 LLM 配置 DTO、协议、delta 和错误类型 |
| 新增 | `tests/test_llm_adapter.py` | 覆盖配置转换、协议替身和错误 |
| 修改 | `tests/test_api_config.py` | 覆盖 LLM 配置默认值和环境变量读取 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\.venv\Scripts\python -m pytest tests/test_api_config.py` | 通过 | 4 passed |
| `.\.venv\Scripts\python -m pytest tests/test_llm_adapter.py` | 通过 | 4 passed |
| `.\.venv\Scripts\python -m pytest tests/test_api_config.py tests/test_llm_adapter.py tests/test_answer_generation.py tests/test_conversation_service.py` | 通过 | 21 passed |
| `.\.venv\Scripts\python -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| LLM 配置只在服务端读取 | 是 | 配置进入 `docflow_api.config.Settings`，未修改 Web |
| 业务层可依赖协议而非真实 SDK | 是 | `LlmClient` 协议定义 `stream()` |
| 流式 delta 和错误语义明确 | 是 | `LlmDelta` 和 `LlmServiceError` 已定义 |
| 测试不访问真实模型服务 | 是 | 使用 `StaticLlmClient` 替身 |

## 6. 遗留问题

- 暂无已知遗留问题。

## 7. 风险与影响

本任务未接入真实供应商 SDK，不会发起模型网络请求；实际供应商适配留给后续任务或部署配置。

## 8. 后续建议

后续可基于 `LlmClient` 协议实现 OpenAI-compatible 适配器。

## 9. 分支状态

- 当前分支：`feature/v0.3_answer_generation`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
