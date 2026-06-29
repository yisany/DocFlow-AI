# Status：Task 011 可选 LLM 分类适配器

## 1. 文档信息

- 状态：done
- 关联 task：`docs/task/v0_4/task_v0_4_011_optional_llm_classifier.md`
- 执行分支：`feature/v0.4_classifier_router`
- 生成时间：2026-06-29

## 2. 执行摘要

新增默认关闭的 LLM 分类协议与适配器，仅在规则回退后调用；响应严格限制为受控文档类型和
置信度，不接受 Parser/Profile 标识。

## 3. 验收与测试

- 覆盖关闭、无客户端、超时、网络错误、非法 JSON、未知类型和低置信度回退。
- 适配器与 Prompt 版本可供后续快照记录，测试全部使用假客户端。
- 分类/路由矩阵：42 passed；完整测试：335 passed，1 warning；Ruff 通过。

## 4. 分支状态

- 当前分支：`feature/v0.4_classifier_router`
- 是否已合并 dev：否，等待 Feature 003 提交后按授权合并。
