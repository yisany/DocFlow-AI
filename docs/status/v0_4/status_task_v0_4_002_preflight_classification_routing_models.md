# Status：Task 002 Preflight、分类、路由与错误模型

## 1. 文档信息

- 状态：done
- 关联 task：`docs/task/v0_4/task_v0_4_002_preflight_classification_routing_models.md`
- 执行分支：`feature/v0.4_classification_routing_contract`
- 生成时间：2026-06-29

## 2. 执行摘要

新增不可变 Preflight、Classification、Routing、RoutingSnapshot 和 PipelineError 模型，
分类来源、路由来源和覆盖模式分别表达并校验。

## 3. 主要变更

- 快照包含 Parser、Processor、双注册表、分类规则、LLM、Router 和配置版本字段。
- Profile 覆盖、Parser/Profile 覆盖和 document_type 覆盖使用不同来源约束。
- 阶段错误使用受控 PipelineStage 与 UserAction。

## 4. 测试结果

- 定向契约测试：31 passed。
- 完整后端测试：311 passed，1 warning。
- `python -m ruff check .`：通过。

## 5. 验收结论

验收标准全部满足；本 Task 不实现实际 Probe、分类、Router 或持久化。

## 6. 分支状态

- 当前分支：`feature/v0.4_classification_routing_contract`
- 是否已合并 dev：否，等待 Feature 001 提交后按用户授权合并。
- 是否删除分支：否。
