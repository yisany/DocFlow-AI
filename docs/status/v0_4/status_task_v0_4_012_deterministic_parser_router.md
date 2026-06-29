# Status：Task 012 确定性 Parser Router

## 1. 文档信息

- 状态：done
- 关联 task：`docs/task/v0_4/task_v0_4_012_deterministic_parser_router.md`
- 执行分支：`feature/v0.4_classifier_router`
- 生成时间：2026-06-29

## 2. 执行摘要

实现双注册表上的确定性 Router，按用户覆盖、已确认分类、默认 Profile、Generic 和无匹配失败
顺序选择组合，并输出统一 routing_failed 错误。

## 3. 验收与测试

- document_type 覆盖记录用户分类来源，Profile/Parser-Profile 覆盖记录 user_override。
- 默认 Profile 不覆盖高置信度分类；Generic 回退不改写原 ClassificationResult。
- 覆盖能力不足、格式不兼容、未知标识和无匹配路径。
- 完整测试：335 passed，1 warning；Ruff 通过。

## 4. 分支状态

- 当前分支：`feature/v0.4_classifier_router`
- 是否已合并 dev：否，等待 Feature 003 提交后按授权合并。
