# Task 016：v0.3 验收收口

## 1. 文档信息

- 版本：v0.3
- Task 编号：016
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 feature：`docs/feature/v0_3/feature_v0_3_005_chat_workspace.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 预期 status：`docs/status/v0_3/status_task_v0_3_016_v0_3_acceptance.md`

## 2. 分支要求

创建或切换到 `feature/v0.3_chat_workspace`，完成后停留在该分支；不自动合并、发布或删除分支。

## 3. 任务目标

完成 v0.3 知识库问答闭环验收，更新文档状态、运行后端和前端验证，并记录遗留问题。

## 4. 背景说明

所有功能 task 完成后，需要一次版本级收口，确认会话、检索、回答、SSE 和 Web 工作台满足 baseline 验收标准。

## 5. 修改范围

- `docs/mapping/v0_3_mapping.md`
- `docs/baseline/v0_3_baseline.md`
- `docs/feature/v0_3/`
- `README.md` 或新增 v0.3 配置说明（仅必要时）
- `docs/status/v0_3/status_task_v0_3_016_v0_3_acceptance.md`

## 6. 不允许修改范围

- 不新增业务功能。
- 不自动创建 release 分支。
- 不合并回 `dev`、`main` 或 `master`。
- 不删除任何分支或数据。

## 7. 实施步骤

1. 确认 Task 001-015 均已完成并有 status。
2. 对照 v0.3 baseline 验收标准逐项检查。
3. 运行后端测试、ruff 和前端构建。
4. 更新 mapping、feature 和 baseline 状态。
5. 补充必要配置或联调说明。
6. 生成最终 status 文档。

## 8. 验收标准

- 用户可创建会话、发送问题并看到流式回答。
- 会话历史和引用可刷新后查询。
- 检索失败、模型失败和客户端断开有明确状态。
- Web 不接触外部服务凭据。
- 版本级验证命令结果被真实记录。

## 9. 测试要求

必须运行：

- `python -m pytest`
- `python -m ruff check .`
- `npm --prefix apps/web run build`

无法执行时必须在 status 中说明原因。

## 10. 交付物

- v0.3 文档状态更新。
- v0.3 验收 status。
- 必要的 README 或配置说明更新。

## 11. 注意事项

- 不得伪造测试通过结果。
- 若仍有失败测试或未完成 task，必须标记为 blocked 或 partial，而不是 done。
