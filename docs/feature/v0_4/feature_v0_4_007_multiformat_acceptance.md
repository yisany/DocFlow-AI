# Feature 007：v0.4 多格式验收

## 1. 文档信息

- 版本：v0.4
- Feature 编号：007
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 推荐分支：`feature/v0.4_multiformat_acceptance`

## 2. 功能目标

通过跨格式集成测试、分类质量样例和版本级验证确认 v0.4 架构可作为 v0.5 复杂格式前置基础。

## 3. 功能范围

- DOCX、Markdown、TXT 跨格式闭环测试。
- 作业指导书与 generic 分类样例集。
- 路由、快照、质量报告、错误和重试验收。
- baseline、feature、mapping、status 最终回写。

## 4. 非目标范围

- 不新增业务功能或复杂格式。
- 不创建 release 分支、不合并到 dev/main。
- 不依赖真实 Redis、RAGFlow、LLM 完成单元和集成测试。

## 5. 设计方案

使用固定脱敏 fixtures、临时 SQLite/存储和依赖替身覆盖完整路径。分类样例记录混淆情况，不设未经评估的准确率承诺。

## 6. 涉及模块

- `tests/`
- `docs/baseline/v0_4_baseline.md`
- `docs/mapping/v0_4_mapping.md`
- v0.4 feature/status 文档

## 7. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| 025 | `docs/task/v0_4/task_v0_4_025_cross_format_integration_tests.md` | 跨格式集成测试 | draft |
| 026 | `docs/task/v0_4/task_v0_4_026_classification_quality_dataset.md` | 分类质量样例 | draft |
| 027 | `docs/task/v0_4/task_v0_4_027_v0_4_acceptance.md` | 版本验收 | draft |

## 8. 依赖关系

- 前置：Feature 001–006 全部完成。
- 后续：v0.5 复杂格式扩展。

## 9. 验收标准

- baseline 全部验收项有真实测试或明确限制记录。
- DOCX 既有能力无回归，Markdown/TXT 闭环可用。
- v0.5 前置契约稳定且文档状态真实。

## 10. 风险

- 任何失败测试或缺失 status 都必须阻止版本标记 done。
