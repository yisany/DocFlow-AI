# Task 002：Router、Worker 与路由快照 v2

## 1. 文档信息

- 版本：v0.5
- Task 编号：002
- 状态：done
- 关联 baseline：`docs/baseline/v0_5_baseline.md`
- 关联 feature：`docs/feature/v0_5/feature_v0_5_001_doctype_parser_routing.md`
- 关联 mapping：`docs/mapping/v0_5_mapping.md`
- 预期 status：`docs/status/v0_5/status_task_v0_5_002_router_worker_snapshot_v2.md`

## 2. 分支要求

在 `feature/v0.5_doctype_parser_routing` 执行，不自动合并。

## 3. 任务目标

根据文件名确定 DocType/Extractor，自动或显式选择业务 Parser，并写入 v2 快照。

## 4. 修改范围

- 分类、Router、Worker 解析任务
- 路由持久化与重试
- 对应单元测试

## 5. 实施步骤

1. 将分类输出改为 Parser 推荐。
2. 实现两种路由模式及能力校验。
3. 写入 v2 路由快照。
4. 保证重试复用 v2 决策。

## 6. 验收标准

- 自动与指定 Parser 均生成 v2 快照。
- TXT/MD 拒绝 job-guide。
- 重试不重新分类。

## 7. 测试要求

- `python -m pytest tests/test_classifier_router.py tests/test_parse_job_worker.py tests/test_routing_persistence.py`
