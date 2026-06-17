# Feature 006：LLM 解析配置开关

## 1. 文档信息

- 版本：v0.1
- Feature 编号：006
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 推荐分支：`feature/v0.1_llm_parse_config`

## 2. 功能目标

通过环境变量显式控制 DOCX 解析是否启用 LLM 重组能力。默认保持离线规则解析；只有 `LLM_ENABLE=True` 时，Worker 才把解析选项设置为使用 LLM，并在 LLM 调用前校验 deepseek 配置完整性。

## 3. 背景与问题

当前 DOCX 解析流水线已有 LLM 重组能力，但正常 API/Worker 链路默认使用 `ParseOptions.use_llm=False`。用户需要一个清晰的 MVP 级开关，避免误以为 `.env` 中空白 LLM 配置会被调用，同时为后续启用 deepseek 提供明确失败边界。

## 4. 功能范围

- 在 `.env.example` 中新增 `LLM_ENABLE=False`。
- `LLM_ENABLE` 默认关闭，关闭时不校验 LLM provider、base URL、model 或 API key。
- `LLM_ENABLE=True` 时，Worker 默认传递 `ParseOptions(use_llm=True)`。
- 启用 LLM 解析时，`LLM_PROVIDER`、`LLM_BASE_URL`、`LLM_MODEL`、`LLM_API_KEY` 均不能为空。
- v0.1 只支持 `LLM_PROVIDER=deepseek`。
- 补充配置读取、校验和 Worker 传参测试。

## 5. 非目标范围

- 不新增前端开关或 API 请求参数。
- 不保存 LLM 配置到数据库。
- 不接入除 deepseek 之外的模型供应商。
- 不改变 LLM prompt、解析产物格式或 RAGFlow 入库策略。
- 不处理生产级密钥管理、限流、重试或模型调用成本统计。

## 6. 设计方案

`.env` 中的 `LLM_ENABLE` 作为全局运行期开关。Worker 在构造默认 `ParseOptions` 时读取该开关：

```text
LLM_ENABLE=False
  -> ParseOptions.use_llm=False
  -> DOCX pipeline 使用规则重组

LLM_ENABLE=True
  -> ParseOptions.use_llm=True
  -> DOCX pipeline 进入 LLM 重组
  -> 校验 deepseek 配置
```

LLM 配置仍保留在解析器适配层之后，不暴露给 Web，也不写入数据库。若启用后配置缺失或 provider 不是 deepseek，解析任务应失败并记录受控错误。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| `.env.example` | 修改 | 新增 `LLM_ENABLE=False` 并声明 deepseek provider |
| `packages/docx_parser/src/docx_parser/pipeline/processors/llm_rewriter.py` | 修改 | 增加开关读取、布尔解析、provider 限制和完整性校验 |
| `apps/worker/src/docflow_worker/tasks/parse.py` | 修改 | 默认解析选项根据 `LLM_ENABLE` 传递 `use_llm` |
| `tests/test_pipeline_modules.py` | 修改 | 覆盖 LLM 开关和配置校验 |
| `tests/test_parse_job_worker.py` | 修改 | 覆盖 Worker 默认传参 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 023 | `docs/task/v0_1/task_023_llm_parse_config.md` | 新增 LLM_ENABLE 开关、deepseek 校验和 Worker 传参 | done |

## 9. 验收标准

- `.env.example` 包含 `LLM_ENABLE=False`，默认不启用 LLM。
- `LLM_ENABLE=True` 时 Worker 默认使用 `ParseOptions(use_llm=True)`。
- LLM 调用前校验 `LLM_PROVIDER`、`LLM_BASE_URL`、`LLM_MODEL`、`LLM_API_KEY` 均非空。
- 非 `deepseek` provider 会明确失败。
- 关闭 LLM 时保留现有规则解析行为。
- 相关后端测试通过。

## 10. 风险与限制

- `LLM_ENABLE=True` 后解析任务会依赖本地 `.env`、网络和 deepseek 服务可用性。
- 当前开关是全局级别，无法按单个文档或单个任务选择。
- 启用后若配置缺失，失败会发生在解析任务执行阶段。

## 11. 后续建议

后续可在 v0.2 或独立 feature 中增加 API 级任务参数、前端开关、模型调用审计和更细粒度的失败分类。
