# Task 018：解析任务覆盖 API

## 1. 文档信息
- 版本：v0.4
- Task 编号：018
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_005_routing_persistence_api_web.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_018_parse_job_override_api.md`

## 2. 分支要求
使用 `feature/v0.4_routing_persistence_api_web`。

## 3. 任务目标
扩展创建解析任务和查询响应，支持三种覆盖模式并在入队前完成能力校验。

## 4. 修改范围
- `apps/api/src/docflow_api/schemas/documents.py`
- `apps/api/src/docflow_api/services/parse_jobs.py`
- `apps/api/src/docflow_api/routes/documents.py`
- API 测试

## 5. 不允许修改范围
- 不在 API 进程执行正式解析。
- 非法覆盖不得创建 ParseJob 或发送 Celery 任务。

## 6. 实施步骤
1. 增加 document_type/profile/parser_id 请求字段。
2. 推导并校验 override_mode。
3. 返回稳定 4xx PipelineError。
4. 响应暴露分类与路由摘要。
5. 覆盖所有合法/非法组合测试。

## 7. 验收标准
- 单独 parser_id、能力不足和类型/Profile 冲突返回 4xx。
- document_type 覆盖和路由覆盖来源正确。
- 既有无覆盖请求保持兼容。

## 8. 测试要求
- `python -m pytest tests/test_parse_job_api.py tests/test_parse_job_dispatch.py`
- 新增覆盖 API 测试
- `python -m ruff check apps/api/src tests`

## 9. 交付物
API 契约、服务校验、测试和 status。
