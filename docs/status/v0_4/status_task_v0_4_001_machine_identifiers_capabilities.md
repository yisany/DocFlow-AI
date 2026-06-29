# Status：Task 001 机器标识与受控 Capability

## 1. 文档信息

- 状态：done
- 关联 task：`docs/task/v0_4/task_v0_4_001_machine_identifiers_capabilities.md`
- 执行分支：`feature/v0.4_classification_routing_contract`
- 生成时间：2026-06-29

## 2. 执行摘要

新增 `document_type`、`profile`、`parser_id` 的严格命名校验，定义受控
`ExtractionCapability` 与 `UserAction`，非法大小写、分隔符和自由字符串会被拒绝。

## 3. 主要变更

- 新增格式无关机器标识校验和提取能力枚举。
- 在共享包中新增跨 API、Worker 使用的 `UserAction`。
- 增加合法标识、非法混合命名和未知枚举测试。

## 4. 测试结果

- 定向契约测试：31 passed。
- 完整后端测试：311 passed，1 warning。
- `python -m ruff check .`：通过。

## 5. 验收结论

验收标准全部满足，无遗留问题。

## 6. 分支状态

- 当前分支：`feature/v0.4_classification_routing_contract`
- 是否已合并 dev：否，等待 Feature 001 提交后按用户授权合并。
- 是否删除分支：否。
