# Task 025：跨格式集成测试

## 1. 文档信息
- 版本：v0.4
- Task 编号：025
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_007_multiformat_acceptance.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_025_cross_format_integration_tests.md`

## 2. 分支要求
使用 `feature/v0.4_multiformat_acceptance`。

## 3. 任务目标
使用临时数据库、存储和替身覆盖 DOCX、Markdown、TXT 的上传到标准产物闭环。

## 4. 修改范围
- `tests/` 集成测试与脱敏 fixtures
- 必要的测试辅助依赖注入

## 5. 不允许修改范围
- 不依赖真实 Redis、RAGFlow、LLM 或外部数据库。
- 不为测试复制格式专属业务流程。

## 6. 实施步骤
1. 覆盖三种格式上传、路由、解析、质量和产物。
2. 覆盖 job-guide/generic、覆盖模式和重试。
3. 覆盖损坏、编码、能力不足和 writer 失败。
4. 验证快照、错误、质量报告和下载。
5. 运行 DOCX 既有回归。

## 7. 验收标准
- 三种格式复用同一 API/Worker 流程。
- 失败和降级状态可审计。
- 测试产物只写临时目录。

## 8. 测试要求
- 新增跨格式集成测试
- `python -m pytest`
- `python -m ruff check .`

## 9. 交付物
集成测试、fixtures、测试结果和 status。
