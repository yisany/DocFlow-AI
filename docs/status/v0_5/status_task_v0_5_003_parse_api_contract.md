# Status：Task 003 解析任务 API 契约

- 状态：done
- 执行分支：`feature/v0.5_doctype_parser_routing`
- 关联 task：`docs/task/v0_5/task_v0_5_003_parse_api_contract.md`
- 生成时间：2026-07-02

## 执行摘要

创建解析任务只接受可选业务 `parser_id`；旧字段由 Pydantic extra-forbid 拒绝，未知或不兼容 Parser 返回路由错误。

## 测试结果

- API、OpenAPI、持久化和重试测试包含在路由窄测试中并通过。

## 遗留问题

暂无已知遗留问题。
