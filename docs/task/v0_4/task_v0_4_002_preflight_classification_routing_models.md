# Task 002：Preflight、分类、路由与错误模型

## 1. 文档信息
- 版本：v0.4
- Task 编号：002
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_001_classification_routing_contract.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_002_preflight_classification_routing_models.md`

## 2. 分支要求
使用 `feature/v0.4_classification_routing_contract`。

## 3. 任务目标
定义 PreflightResult、ClassificationResult、RoutingDecision、RoutingSnapshot 与 PipelineError 的不可变格式无关模型。

## 4. 修改范围
- `packages/document_parser/src/document_parser/`
- `packages/shared/`（仅确需跨层共享的稳定字段）
- `tests/` 对应模型测试

## 5. 不允许修改范围
- 不实现 Probe、分类算法、Router 或持久化。
- 不在模型中保存凭据、完整 Prompt 或 sampled_text 持久化策略。

## 6. 实施步骤
1. 复用现有 dataclass 风格定义显式类型。
2. 区分 Classification.source 与 Routing.source/override_mode。
3. 定义快照版本字段和可空 LLM 版本。
4. 定义阶段错误、retryable 和 UserAction。
5. 增加构造、序列化边界和非法组合测试。

## 7. 验收标准
- 用户覆盖 document_type 与 Profile 覆盖具有不同审计语义。
- 快照包含 baseline 要求的全部版本字段且不含敏感数据。
- PipelineError 能表达阶段、代码、重试和用户动作。

## 8. 测试要求
- 新增模型测试文件并运行 `python -m pytest <该测试文件>`
- `python -m pytest tests/test_document_parser.py`
- `python -m ruff check packages/document_parser/src tests`

## 9. 交付物
公共模型、导出、测试和对应 status。
