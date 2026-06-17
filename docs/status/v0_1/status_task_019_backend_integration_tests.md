# Status：Task 019 backend_integration_tests

## 1. 文档信息

- 版本：v0.1
- Task 编号：019
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_005_parse_workflow_acceptance.md`
- 关联 task：`docs/task/v0_1/task_019_backend_integration_tests.md`
- 执行分支：`feature/v0.1_parse_workflow_acceptance`
- 生成时间：2026-06-16

## 2. 执行摘要

新增后端解析闭环集成测试，使用临时 SQLite、临时存储和假 DOCX 解析器覆盖上传、任务创建、Worker 解析、产物查询、下载、解析失败和重试路径。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `tests/test_backend_parse_workflow_integration.py` | 后端上传到产物下载的集成测试 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\.venv\Scripts\python -m pytest tests/test_backend_parse_workflow_integration.py` | 通过 | 2 passed, 1 warning |
| `.\.venv\Scripts\python -m pytest` | 通过 | 149 passed, 1 warning |
| `.\.venv\Scripts\python -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 不依赖真实 Redis、RAGFlow、LLM 或外部网络 | 是 | 测试使用依赖覆盖和直接 Worker 调用 |
| 使用临时数据库和临时存储 | 是 | 复用 `make_api_client(tmp_path)` |
| 覆盖上传、任务、产物和下载成功链路 | 是 | 单测串起 API 与 Worker |
| 覆盖失败路径 | 是 | 覆盖解析器缺失导致失败和显式重试 |
| 后端测试与 Ruff 通过 | 是 | 全量命令通过 |

## 6. 遗留问题

- 暂无已知后端集成测试遗留问题。

## 7. 风险与影响

测试使用假解析器，避免依赖 LibreOffice/Pandoc；真实 DOCX 解析仍需 Task 021 在服务组合环境中验证。

## 8. 后续建议

在 Docker/Redis 可用环境中补跑完整服务组合验收。

## 9. 分支状态

- 当前分支：`feature/v0.1_parse_workflow_acceptance`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是

