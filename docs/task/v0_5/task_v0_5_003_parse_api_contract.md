# Task 003：解析任务 API 契约

## 1. 文档信息

- 版本：v0.5
- Task 编号：003
- 状态：done
- 关联 baseline：`docs/baseline/v0_5_baseline.md`
- 关联 feature：`docs/feature/v0_5/feature_v0_5_001_doctype_parser_routing.md`
- 关联 mapping：`docs/mapping/v0_5_mapping.md`
- 预期 status：`docs/status/v0_5/status_task_v0_5_003_parse_api_contract.md`

## 2. 分支要求

在 `feature/v0.5_doctype_parser_routing` 执行，不自动合并。

## 3. 任务目标

解析任务创建 API 只接受可选业务 `parser_id`，并拒绝旧字段和不兼容组合。

## 4. 修改范围

- API schema、route、service、OpenAPI
- API 和持久化测试

## 5. 实施步骤

1. 收窄请求 schema。
2. 根据文件名生成 DocType，并校验 parser_id。
3. 更新错误响应与测试。

## 6. 验收标准

- `{}` 表示自动识别。
- `{"parser_id":"generic|job-guide"}` 表示指定 Parser。
- 旧字段、未知值和不兼容组合返回 4xx。

## 7. 测试要求

- `python -m pytest tests/test_parse_job_api.py tests/test_routing_persistence.py tests/test_api_errors_and_openapi.py`
