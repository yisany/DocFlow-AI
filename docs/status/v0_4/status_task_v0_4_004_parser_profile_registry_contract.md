# Status：Task 004 Parser/Profile Registry 契约

## 1. 文档信息

- 状态：done
- 关联 task：`docs/task/v0_4/task_v0_4_004_parser_profile_registry_contract.md`
- 执行分支：`feature/v0.4_classification_routing_contract`
- 生成时间：2026-06-29

## 2. 执行摘要

Worker Parser Registry 支持同一格式的多个 Parser 候选，并新增独立 Profile Registry；
二者通过受控 Capability 和兼容格式匹配，不依赖 API 或 Web 类型。

## 3. 主要变更

- Parser 注册同时保存实现和能力声明，保留旧 `get_for_path()` 调用。
- Profile 注册拒绝重复 Profile，并按 required capabilities、格式和文档类型筛选。
- 现有 DOCX Parser 增加显式能力与版本声明。

## 4. 测试结果

- Parser/Profile Registry 与契约测试：31 passed。
- 完整后端测试：311 passed，1 warning。
- `python -m ruff check .`：通过。

## 5. 验收结论

验收标准全部满足；最终路由优先级留给 Feature 003。

## 6. 分支状态

- 当前分支：`feature/v0.4_classification_routing_contract`
- 是否已合并 dev：否，等待 Feature 001 提交后按用户授权合并。
- 是否删除分支：否。
