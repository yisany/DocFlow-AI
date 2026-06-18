# Task 015：Web 状态与测试收口

## 1. 文档信息

- 版本：v0.3
- Task 编号：015
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_005_chat_workspace.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 预期 status：`docs/status/v0_3/status_task_v0_3_015_web_chat_states_tests.md`

## 2. 分支要求

创建或切换到 `feature/v0.3_chat_workspace`，完成后停留在该分支；不自动合并、发布或删除分支。

## 3. 任务目标

补齐 Web 问答工作台的加载、空状态、流式中、完成、失败和引用展示测试或可验证构建检查。

## 4. 背景说明

前端接入 SSE 后容易出现状态不同步、重复发送或错误提示缺失，需要在 v0.3 收口前验证关键 UI 状态。

## 5. 修改范围

- `apps/web/src/`
- `apps/web` 测试文件
- 必要的测试配置或 mock

## 6. 不允许修改范围

- 不更改后端 API。
- 不接入真实外部服务。
- 不重写整个前端架构。

## 7. 实施步骤

1. 确认 Task 014 已完成。
2. 梳理前端关键状态和失败路径。
3. 增加 API mock 或流式事件 mock。
4. 覆盖发送中、完成、失败、空引用和历史加载场景。
5. 运行前端测试和构建。
6. 生成对应 status 文档。

## 8. 验收标准

- 关键 UI 状态有测试或明确构建验证。
- 失败状态不会阻塞再次提问。
- 引用缺失字段时 UI 不崩溃。
- 前端构建通过或失败原因被记录。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web run build`

如新增测试命令，例如 `npm --prefix apps/web test`，必须运行并记录。

## 10. 交付物

- 前端状态测试或 mock。
- 必要的小范围修复。
- `docs/status/v0_3/status_task_v0_3_015_web_chat_states_tests.md`。

## 11. 注意事项

- 不要用真实网络服务驱动前端测试。
- 避免测试实现与 UI 文案过度耦合。
