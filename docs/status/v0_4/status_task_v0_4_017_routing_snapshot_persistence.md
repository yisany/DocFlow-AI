# Status：Task 017 RoutingSnapshot 持久化

- 状态：done
- 执行分支：`feature/v0.4_routing_persistence_api_web`
- 生成时间：2026-06-29

ParseJob 新增 `routing_overrides` 与 `routing_snapshot` JSON 字段及 Alembic 迁移。快照保存分类、
决策、实现与组件版本、格式和非敏感配置版本，不保存 sampled_text、密钥或完整 Prompt。

验证：迁移/持久化/API/Worker 定向测试 15 passed；完整后端 353 passed，1 warning；Ruff 通过。

分支尚未合并 dev，等待 Feature 005 统一提交后按授权合并。
