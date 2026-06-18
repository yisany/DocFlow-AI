# Task 002：会话持久化服务

## 1. 文档信息

- 版本：v0.3
- Task 编号：002
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_001_conversation_persistence.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 预期 status：`docs/status/v0_3/status_task_v0_3_002_conversation_service.md`

## 2. 分支要求

创建或切换到 `feature/v0.3_conversation_persistence`，完成后停留在该分支；不自动合并、发布或删除分支。

## 3. 任务目标

实现会话创建、消息追加、助手消息状态更新、引用保存和历史查询服务。

## 4. 背景说明

后续回答编排和 SSE 路由需要复用统一服务，避免在路由中直接操作数据库模型。

## 5. 修改范围

- `apps/api/src/docflow_api/services/`
- `apps/api/src/docflow_api/schemas/`（仅服务测试需要 DTO 时）
- `tests/` 中会话服务相关测试

## 6. 不允许修改范围

- 不实现 HTTP 路由。
- 不调用真实检索或模型服务。
- 不修改迁移之外的历史数据。
- 不改变 v0.2 入库 API 行为。

## 7. 实施步骤

1. 确认 Task 001 已完成。
2. 阅读现有 service 层风格和异常处理方式。
3. 实现创建会话、追加用户消息、创建助手消息、更新完成或失败状态、保存引用和查询历史。
4. 为不存在的会话、非法状态转换和空消息增加显式错误。
5. 增加服务层测试。
6. 生成对应 status 文档。

## 8. 验收标准

- 服务可创建会话并查询列表。
- 服务可追加用户和助手消息。
- 服务可保存引用并按消息返回。
- 服务可将助手消息更新为完成或失败。
- 测试覆盖成功路径和关键错误路径。

## 9. 测试要求

必须运行：

- `python -m pytest tests/test_conversation_service.py`

如测试文件命名不同，应在 status 中记录实际命令。

## 10. 交付物

- 会话持久化服务。
- 服务层测试。
- `docs/status/v0_3/status_task_v0_3_002_conversation_service.md`。

## 11. 注意事项

- 事务边界应清晰，避免部分消息写入后引用失败导致状态不明。
- 错误摘要不得包含密钥或完整外部响应。
