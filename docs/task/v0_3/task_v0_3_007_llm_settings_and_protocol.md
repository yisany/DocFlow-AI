# Task 007：LLM 配置与协议

## 1. 文档信息

- 版本：v0.3
- Task 编号：007
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_003_answer_generation.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 预期 status：`docs/status/v0_3/status_task_v0_3_007_llm_settings_and_protocol.md`

## 2. 分支要求

创建或切换到 `feature/v0.3_answer_generation`，完成后停留在该分支；不自动合并、发布或删除分支。

## 3. 任务目标

定义服务端 LLM 配置、可替换协议、流式事件和错误类型，为回答生成编排提供模型边界。

## 4. 背景说明

回答生成需要模型能力，但业务层不能直接依赖某个供应商 SDK 或在测试中访问真实模型服务。

## 5. 修改范围

- `apps/api/src/docflow_api/config.py`
- `apps/api/src/docflow_api/services/` 或新增 LLM adapter 模块
- `.env.example`
- `tests/test_api_config.py` 或新增 LLM 配置测试

## 6. 不允许修改范围

- 不调用真实 LLM。
- 不实现检索编排和 SSE 路由。
- 不在 Web、构建变量或日志中暴露模型密钥。
- 不引入大型依赖，除非用户明确确认。

## 7. 实施步骤

1. 阅读现有配置、RAGFlow 客户端协议和错误风格。
2. 增加 LLM 服务端配置变量名和校验。
3. 定义模型协议、流式 delta 事件和错误类型。
4. 增加假 LLM 实现或测试替身。
5. 补充配置和协议测试。
6. 生成对应 status 文档。

## 8. 验收标准

- LLM 配置只在服务端读取。
- 业务层可依赖协议而非真实 SDK。
- 流式 delta 和错误语义明确。
- 测试不访问真实模型服务。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_api_config.py`
- `python -m pytest tests/test_llm_adapter.py`

## 10. 交付物

- LLM 配置、协议和错误边界。
- 配置和协议测试。
- `docs/status/v0_3/status_task_v0_3_007_llm_settings_and_protocol.md`。

## 11. 注意事项

- 示例配置只写变量名和无敏感默认值。
- 如尚未接入真实供应商，协议和假实现也必须可驱动后续编排测试。
