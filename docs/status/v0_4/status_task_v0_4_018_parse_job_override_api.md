# Status：Task 018 解析任务覆盖 API

- 状态：done
- 执行分支：`feature/v0.4_routing_persistence_api_web`
- 生成时间：2026-06-29

解析任务创建 API 支持 document_type、Profile 和 Parser/Profile 覆盖；单独 parser_id、未知值、
格式不兼容和显式类型/Profile 冲突在创建及入队前返回结构化 400 routing_failed。

既有空请求兼容，响应新增可空 RoutingSnapshot。完整后端 353 passed，1 warning；Ruff 通过。

分支尚未合并 dev，等待 Feature 005 统一提交后按授权合并。
