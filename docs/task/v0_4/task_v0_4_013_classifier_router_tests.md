# Task 013：分类与路由测试收口

## 1. 文档信息
- 版本：v0.4
- Task 编号：013
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_003_classifier_router.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_013_classifier_router_tests.md`

## 2. 分支要求
使用 `feature/v0.4_classifier_router`。

## 3. 任务目标
补齐规则、LLM、覆盖、能力匹配、回退和版本快照的分类路由测试矩阵。

## 4. 修改范围
- 分类/Router 测试文件
- 固定脱敏 PreflightResult fixtures
- 必要的测试辅助工具

## 5. 不允许修改范围
- 不用跳过或放宽断言掩盖失败。
- 不依赖真实 LLM、Redis 或网络。

## 6. 实施步骤
1. 覆盖高/低置信度和冲突证据。
2. 覆盖 LLM 开关、超时、非法响应。
3. 覆盖全部 override_mode 和非法组合。
4. 覆盖默认/generic/无匹配。
5. 验证版本和来源字段。

## 7. 验收标准
- 每条优先级和失败路径有独立断言。
- 默认 Profile 不吞掉高置信度分类。
- 能力存在与内容存在不混淆。

## 8. 测试要求
- 运行全部分类与 Router 测试文件
- `python -m pytest tests/test_parser_registry.py`
- `python -m ruff check apps/worker/src packages/document_parser/src tests`

## 9. 交付物
测试矩阵、fixtures 和 status。
