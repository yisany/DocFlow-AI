# Feature 001：分类与路由基础契约

## 1. 文档信息

- 版本：v0.4
- Feature 编号：001
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 推荐分支：`feature/v0.4_classification_routing_contract`

## 2. 功能目标

建立文档预检、分类、能力声明、路由、标准化提取、错误和版本快照的格式无关契约，为后续 Parser、Profile Processor 和运行时编排提供稳定边界。

## 3. 功能范围

- 统一机器标识、Capability 和 UserAction 枚举。
- 定义 PreflightResult、ClassificationResult、RoutingDecision、RoutingSnapshot 和 PipelineError。
- 定义有序 Block、来源定位、来源跨度和资源引用。
- 定义 Parser/Profile Capability 及双注册表协议。
- 保持现有 DocumentParser、ParseOptions、ParseResult 的兼容迁移路径。

## 4. 非目标范围

- 不实现具体分类算法、DOCX 抽取或 Web 页面。
- 不改变现有产物内容和 RAGFlow 行为。
- 不调用 LLM、Redis 或外部服务。

## 5. 设计方案

契约位于 `packages/document_parser` 等格式无关边界。Capability 使用受控枚举；Block 以 `order_index` 表达唯一阅读顺序；注册表只依赖协议和能力描述，不导入 API 路由或具体业务 Processor。

## 6. 涉及模块

- `packages/document_parser/`
- `packages/shared/`
- `apps/worker/src/docflow_worker/parsers/`
- `tests/`

## 7. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| 001 | `docs/task/v0_4/task_v0_4_001_machine_identifiers_capabilities.md` | 标识、Capability、UserAction | draft |
| 002 | `docs/task/v0_4/task_v0_4_002_preflight_classification_routing_models.md` | 预检、分类、路由和错误模型 | draft |
| 003 | `docs/task/v0_4/task_v0_4_003_extracted_document_block_contract.md` | 有序 Block 契约 | draft |
| 004 | `docs/task/v0_4/task_v0_4_004_parser_profile_registry_contract.md` | 双注册表与能力匹配 | draft |
| 005 | `docs/task/v0_4/task_v0_4_005_contract_tests_compatibility_migration.md` | 契约测试与兼容迁移 | draft |

## 8. 依赖关系

- 前置：v0.3.1 已有解析任务与 Web 基础。
- 后续：Feature 002–007 均依赖本 Feature。

## 9. 验收标准

- 标识、枚举、数据模型和注册表协议具有明确类型与校验。
- Block 顺序、定位和资源引用可被契约测试验证。
- 现有 DocumentParser 调用边界保持兼容。

## 10. 风险

- 过度抽象可能丢失格式特征；格式扩展只能进入受控 metadata。
- 一次实现全部契约风险过高，必须按 Task 001–005 分步交付。
