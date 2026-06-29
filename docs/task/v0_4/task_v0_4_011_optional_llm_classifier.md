# Task 011：可选 LLM 分类适配器

## 1. 文档信息
- 版本：v0.4
- Task 编号：011
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_003_classifier_router.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_011_optional_llm_classifier.md`

## 2. 分支要求
使用 `feature/v0.4_classifier_router`。

## 3. 任务目标
实现仅在规则低置信度且显式启用时调用的 LLM 分类适配器。

## 4. 修改范围
- 分类适配层和配置边界
- 受控 JSON 响应解析
- mock/替身测试

## 5. 不允许修改范围
- 不在 Web、数据库或日志暴露密钥和完整 Prompt。
- 不允许 LLM 直接返回任意 parser_id/profile。
- 测试不得访问真实网络。

## 6. 实施步骤
1. 定义启用条件、超时和允许的 document_type。
2. 构造最小采样 Prompt 与版本。
3. 严格解析 JSON、置信度和证据。
4. 对配置缺失、超时、非法值和低置信度执行回退。
5. 使用假客户端测试。

## 7. 验收标准
- 默认关闭且不会误调用。
- 非法响应不会产生不存在的路由标识。
- 快照可记录 adapter/prompt 版本。

## 8. 测试要求
- 新增 LLM 分类适配器测试
- `python -m pytest` 的相关窄测试文件
- `python -m ruff check .` 的相关模块范围

## 9. 交付物
适配器、配置、替身测试和 status。
