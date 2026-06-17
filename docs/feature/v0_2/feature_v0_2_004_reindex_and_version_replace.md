# Feature 004：失败重试、重新入库与版本替换

## 1. 文档信息

- 版本：v0.2
- Feature 编号：004
- 状态：done
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 推荐分支：`feature/v0.2_reindex_and_version_replace`

## 2. 功能目标

为 RAGFlow 入库流程补充受控重试、重新入库和文档版本替换能力，避免失败后只能人工清理，也避免新旧版本外部索引关系不可追踪。

## 3. 背景与问题

外部服务调用可能因超时、限流、鉴权、远端错误或索引失败而中断。文档新版本解析完成后，也需要替换旧版本的知识库内容。没有明确策略时，重复提交会造成知识库污染和状态不可追溯。

## 4. 功能范围

- 定义可重试、不可重试和需要人工处理的错误分类。
- 实现失败入库记录的受控重试，保持幂等和审计信息。
- 实现同一文档新版本重新入库流程。
- 定义旧版本外部文档删除、停用或标记替换的策略。
- 保存重试次数、最近失败原因、替换来源和当前有效版本信息。
- 补充重试、重复请求、替换成功和替换失败测试。

## 5. 非目标范围

- 不实现复杂人工审批流。
- 不支持跨租户、多知识库批量迁移。
- 不保证 RAGFlow 内部索引删除立即生效。
- 不实现知识库问答结果对新旧版本的引用校正。
- 不在浏览器保存或传递外部服务凭据。

## 6. 设计方案

重试和替换应基于 Feature 002 的映射模型和 Feature 003 的入库任务状态。每次操作都应明确目标记录、操作类型和幂等键，避免用户重复点击或任务重复投递导致多个有效外部文档同时存在。

建议状态关系：

```text
failed indexing record
  -> retry
  -> same record or new attempt

document version N+1 indexed
  -> mark version N superseded
  -> delete or deactivate old RAGFlow document when supported
```

RAGFlow 旧文档处理策略由 task 根据实际 API 能力确认。若远端不支持可靠删除，应在本地标记旧记录为已替换，并在风险中说明一致性窗口。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| `apps/worker/` | 修改 | 重试、重新入库和版本替换任务 |
| `apps/api/src/docflow_api/` | 修改 | 如需新增服务层操作和状态校验 |
| `apps/api/src/docflow_api/db/` | 修改 | 记录重试次数、替换关系或有效标记 |
| `packages/ragflow_client/` | 修改 | 如需补充删除或停用远端文档方法 |
| `tests/` | 修改或新增 | 幂等、重试和版本替换测试 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 011 | `docs/task/v0_2/task_v0_2_011_indexing_retry_policy.md` | 定义错误分类、重试条件和重试次数记录 | done |
| Task 012 | `docs/task/v0_2/task_v0_2_012_reindex_operation.md` | 实现失败记录重新入库和幂等保护 | done |
| Task 013 | `docs/task/v0_2/task_v0_2_013_document_version_replace.md` | 实现新版本入库后的旧版本替换策略 | done |
| Task 014 | `docs/task/v0_2/task_v0_2_014_reindex_replace_tests.md` | 覆盖重试、重复请求、替换成功和替换失败测试 | done |

## 9. 依赖关系

- 前置 Feature：Feature 001、Feature 002、Feature 003。
- 后续 Feature：Feature 005。
- 阻塞条件：基础入库和状态同步未完成前，不应实现重新入库或版本替换入口。

## 10. 验收标准

- 可重试失败能受控重新提交，并记录重试次数和最近错误。
- 不可重试失败不会被静默重复执行。
- 同一文档新版本成功入库后，本地能识别当前有效版本。
- 旧版本外部文档处理策略明确，并有测试覆盖。
- 重复请求不会生成多个不可追踪的有效索引记录。

## 11. 风险与限制

- RAGFlow 删除或停用旧文档可能存在延迟，期间新旧内容可能同时可检索。
- 幂等策略依赖本地事务和唯一约束，需要结合数据库能力验证。
- 错误分类初版可能需要随实际联调经验调整。

## 12. 后续建议

完成后执行 Feature 005，将入库、重试、重新入库和状态展示通过 API 与 Web 暴露给用户。
