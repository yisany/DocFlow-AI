# Task 004：Parser/Profile Registry 契约

## 1. 文档信息
- 版本：v0.4
- Task 编号：004
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_001_classification_routing_contract.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_004_parser_profile_registry_contract.md`

## 2. 分支要求
使用 `feature/v0.4_classification_routing_contract`。

## 3. 任务目标
定义 ParserCapability、ProfileCapability、ProfileProcessor 协议及双注册表能力匹配行为。

## 4. 修改范围
- `packages/document_parser/`
- `apps/worker/src/docflow_worker/parsers/registry.py`
- `tests/test_parser_registry.py`

## 5. 不允许修改范围
- 不实现最终分类路由优先级。
- 不导入 API 路由或具体 Web 类型。

## 6. 实施步骤
1. 将扩展名到单实例映射演进为候选能力注册。
2. 增加 Profile Registry 与版本。
3. 校验 required capabilities 是 Parser capabilities 子集。
4. 支持 generic 的 required/optional/is_fallback 声明。
5. 测试重复注册、未知能力、格式不兼容和能力不足。

## 7. 验收标准
- 同一格式可有多个 Parser 候选。
- Profile 注册独立于 Parser 实现类。
- Capability 表示能力而非文档内容是否存在。

## 8. 测试要求
- `python -m pytest tests/test_parser_registry.py`
- `python -m ruff check apps/worker/src/docflow_worker/parsers packages/document_parser/src tests/test_parser_registry.py`

## 9. 交付物
双注册表、能力契约、测试和 status。
