# Task 012：确定性 Parser Router

## 1. 文档信息
- 版本：v0.4
- Task 编号：012
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_003_classifier_router.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_012_deterministic_parser_router.md`

## 2. 分支要求
使用 `feature/v0.4_classifier_router`。

## 3. 任务目标
实现用户覆盖、规则、LLM、默认 Profile、generic 和不支持错误的确定性路由顺序。

## 4. 修改范围
- `apps/worker/src/docflow_worker/parsers/`
- `packages/document_parser/` 路由协议
- Router 单元测试

## 5. 不允许修改范围
- 不直接解析文档或写数据库。
- 不让系统默认 Profile 覆盖高置信度分类。

## 6. 实施步骤
1. 实现三种 override_mode 和单独 parser_id 拒绝。
2. 查询双注册表并校验格式/Capability。
3. 实现默认与 generic 回退。
4. 生成 RoutingDecision、validated_by 和版本。
5. 统一 routing_failed 错误。

## 7. 验收标准
- 路由优先级严格符合 baseline。
- document_type 覆盖与 Profile 覆盖来源分离。
- generic 可回退但不改写原分类结果。

## 8. 测试要求
- `python -m pytest tests/test_parser_registry.py`
- 新增 Router 单元测试
- `python -m ruff check apps/worker/src packages/document_parser/src tests`

## 9. 交付物
Router、错误映射、测试和 status。
