# Feature 003：文档分类器与确定性 Router

## 1. 文档信息

- 版本：v0.4
- Feature 编号：003
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 推荐分支：`feature/v0.4_classifier_router`

## 2. 功能目标

基于 PreflightResult 实现本地规则分类、可选 LLM 分类和确定性 Parser/Profile 路由，并完整记录来源、覆盖方式和版本。

## 3. 功能范围

- 识别 `job_guide` 与 `generic` 的本地规则分类器。
- 低置信度时可选调用 LLM 适配器。
- 实现用户覆盖、默认 Profile、generic 回退和无匹配失败顺序。
- 校验 Parser 能力满足 Profile 必需能力。
- 记录 Classification 与 Routing 不同来源。

## 4. 非目标范围

- 不允许 LLM 返回任意 Parser ID。
- 不训练分类模型。
- 不依赖真实网络服务完成测试。

## 5. 设计方案

分类器只输出受控 document_type、置信度和证据；Router 查询双注册表形成有效组合。用户只覆盖 document_type 时仍由 Router 选路，Profile 或 Parser/Profile 覆盖记录 user_override。

## 6. 涉及模块

- `packages/document_parser/`
- `apps/worker/src/docflow_worker/parsers/`
- 可选 LLM 适配层
- `tests/`

## 7. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| 010 | `docs/task/v0_4/task_v0_4_010_rule_document_classifier.md` | 本地规则分类 | draft |
| 011 | `docs/task/v0_4/task_v0_4_011_optional_llm_classifier.md` | 可选 LLM 分类 | draft |
| 012 | `docs/task/v0_4/task_v0_4_012_deterministic_parser_router.md` | 确定性路由 | draft |
| 013 | `docs/task/v0_4/task_v0_4_013_classifier_router_tests.md` | 分类路由测试 | draft |

## 8. 依赖关系

- 前置：Feature 001；DOCX 场景依赖 Feature 002。
- 后续：Feature 004–007。

## 9. 验收标准

- 高置信度规则结果不会被系统默认 Profile 覆盖。
- LLM 关闭、失败或非法响应均有确定性回退。
- 三种覆盖模式及非法组合行为可测试、可审计。

## 10. 风险

- 规则误判必须通过置信度、证据、generic 回退和用户覆盖控制。
