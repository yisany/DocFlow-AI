# Feature 002：知识库配置与外部 ID 映射

## 1. 文档信息

- 版本：v0.2
- Feature 编号：002
- 状态：done
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 推荐分支：`feature/v0.2_kb_configuration_mapping`

## 2. 功能目标

建立 DocFlow 本地文档版本与 RAGFlow 数据集、文档等外部对象的映射关系，并管理知识库配置，使后续入库、状态同步、重试和版本替换具备可追踪的本地状态基础。

## 3. 背景与问题

当前系统已有文档、版本、解析任务和产物记录，但缺少 RAGFlow 侧数据集、文档 ID 和索引状态的本地持久化。没有映射关系时，无法可靠查询外部状态、避免重复入库或执行版本替换。

## 4. 功能范围

- 设计知识库配置的服务端读取和校验方式，支持指定默认 RAGFlow 数据集。
- 新增或扩展本地模型，保存文档版本与外部数据集、文档、任务等 ID 的映射。
- 定义 DocFlow 内部入库状态与 RAGFlow 外部状态的分离模型。
- 提供数据访问层或服务函数，用于创建、查询、更新映射记录。
- 补充数据库迁移和模型测试。
- 确保配置和映射记录不暴露外部服务密钥。

## 5. 非目标范围

- 不实现真实文档上传和索引触发。
- 不实现 Web 操作页面。
- 不实现失败重试、重新入库或版本替换策略。
- 不把 RAGFlow 原始状态枚举直接作为 DocFlow 公共状态。
- 不支持多租户权限模型。

## 6. 设计方案

知识库配置以服务端环境变量或后续受控配置表为来源，首版优先使用环境变量定义默认数据集，避免引入管理后台。外部 ID 映射作为 DocFlow 业务数据库记录，关联到本地 `document_versions`。

建议最小关系：

```text
document_versions 1 -> N indexing_records
indexing_records
  -> ragflow_dataset_id
  -> ragflow_document_id
  -> docflow_indexing_status
  -> external_status_snapshot
```

内部状态只表达 DocFlow 对流程的认知，例如待入库、提交中、解析中、索引中、成功、失败、已替换等。RAGFlow 原始状态作为快照或映射来源保存，避免污染内部契约。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| `apps/api/src/docflow_api/config.py` | 修改 | 增加服务端知识库配置读取和校验 |
| `apps/api/src/docflow_api/db/` | 修改 | 新增或扩展入库映射模型 |
| `migrations/` | 修改或新增 | 增加映射表迁移 |
| `packages/shared/` | 修改或新增 | 定义内部入库状态与类型 |
| `tests/` | 修改或新增 | 配置、模型、迁移和状态转换测试 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 004 | `docs/task/v0_2/task_v0_2_004_kb_settings.md` | 增加默认知识库配置读取、校验和示例环境变量 | done |
| Task 005 | `docs/task/v0_2/task_v0_2_005_indexing_mapping_model.md` | 新增外部 ID 映射模型和迁移 | done |
| Task 006 | `docs/task/v0_2/task_v0_2_006_indexing_status_model.md` | 定义内部入库状态、状态转换和数据访问测试 | done |

## 9. 依赖关系

- 前置 Feature：Feature 001，依赖 RAGFlow 客户端配置和错误边界。
- 后续 Feature：Feature 003、Feature 004、Feature 005。
- 阻塞条件：映射模型未稳定前，不应实现可重复提交或版本替换。

## 10. 验收标准

- DocFlow 可保存本地文档版本与 RAGFlow 数据集、文档 ID 的映射。
- 内部状态与 RAGFlow 外部状态分开建模。
- 数据库迁移可从现有 v0.1 数据库向前升级。
- 配置示例不包含真实 token 或外部密钥。
- 测试覆盖配置缺失、映射创建、映射查询和状态更新。

## 11. 风险与限制

- 默认知识库配置不足以支撑复杂多知识库管理，后续可能需要管理 API。
- 版本替换语义会影响映射表唯一约束，需要在 task 中细化。
- 外部状态快照字段需要避免保存敏感响应内容。

## 12. 后续建议

完成后执行 Feature 003，将解析产物提交到已配置知识库，并基于映射记录同步入库状态。
