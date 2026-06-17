# Status：Task 006 入库状态模型与数据访问

## 1. 文档信息

- 版本：v0.2
- Task 编号：006
- 状态：done
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_002_kb_configuration_mapping.md`
- 关联 task：`docs/task/v0_2/task_v0_2_006_indexing_status_model.md`
- 执行分支：`feature/v0.2_kb_configuration_mapping`
- 生成时间：2026-06-17

## 2. 执行摘要

新增 DocFlow 内部入库状态枚举和最小数据访问服务，支持默认数据集配置校验、创建映射记录、按文档版本查询记录和更新状态。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `packages/shared/src/docflow_shared/status.py` | 新增 `IndexingStatus` |
| 修改 | `packages/shared/src/docflow_shared/__init__.py` | 导出 `IndexingStatus` |
| 新增 | `apps/api/src/docflow_api/services/indexing_records.py` | 新增入库记录服务函数 |
| 新增 | `tests/test_indexing_service.py` | 覆盖配置缺失、创建、查询、更新和缺失记录错误 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\.venv\Scripts\python.exe -m pytest tests/test_api_config.py tests/test_indexing_records.py tests/test_indexing_service.py tests/test_migrations.py -q` | 通过 | 10 passed |
| `$env:LLM_ENABLE='False'; .\.venv\Scripts\python.exe -m pytest -q` | 通过 | 197 passed, 1 warning |
| `.\.venv\Scripts\python.exe -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 内部入库状态与外部状态分离 | 是 | `IndexingStatus` 独立于 `external_status` |
| 可创建映射记录 | 是 | `create_indexing_record` 已覆盖 |
| 可查询文档版本入库记录 | 是 | `list_indexing_records_for_version` 已覆盖 |
| 可更新状态和外部快照 | 是 | `update_indexing_record_status` 已覆盖 |
| 配置缺失有明确错误 | 是 | `require_default_dataset_id` 会抛出服务错误 |

## 6. 遗留问题

暂无已知遗留问题。

## 7. 风险与影响

服务层当前只做本地数据访问，不触发外部请求；后续 Worker 接入时需要处理事务与远端调用之间的一致性。

## 8. 后续建议

继续执行 Feature 003，基于映射记录实现文档入库任务和状态同步。

## 9. 分支状态

- 当前分支：`feature/v0.2_kb_configuration_mapping`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
