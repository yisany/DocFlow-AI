# Task 022：v0.1 文档收口

## 1. 文档信息

- 版本：v0.1
- Task 编号：022
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_005_parse_workflow_acceptance.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置依赖：Task 021 完整解析闭环验收
- 预期 status：`docs/status/v0_1/status_task_022_v0_1_documentation_closeout.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认 Task 021 已完成并生成对应 status；
2. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
3. 切换到 `feature/v0.1_parse_workflow_acceptance`；
4. 在该 feature 分支上完成本 task；
5. 完成后停留在该 feature 分支；
6. 不自动合并回 `dev`；
7. 不自动创建 release 分支；
8. 不删除任何分支。

## 3. 任务目标

更新 README、配置说明、mapping、feature 和 baseline 状态，形成 v0.1 是否可以进入发布确认的文档结论。

## 4. 背景说明

Feature 005 是 v0.1 的最终收口 Feature。完成测试和验收后，需要让文档与实际运行方式一致，并明确剩余限制。

## 5. 修改范围

允许修改：

- `README.md`
- `.env.example`
- `docs/baseline/v0_1_baseline.md`
- `docs/feature/v0_1/feature_v0_1_005_parse_workflow_acceptance.md`
- `docs/mapping/v0_1_mapping.md`
- `docs/status/v0_1/status_task_022_v0_1_documentation_closeout.md`
- 必要的运行说明或故障排查文档

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 生产密钥或真实 `.env`；
- 自动创建 release 分支、tag 或发布版本；
- 与运行文档无关的业务代码；
- 删除历史 status 或 task 文档。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Task 021 status 和本 task。
2. 汇总 Task 019-021 的验证结果和遗留问题。
3. 更新 README 的本地运行、完整闭环验证和故障排查说明。
4. 如 `.env.example` 缺少必要变量名，只补充无敏感默认值。
5. 将 Feature 005、Task 019-022、mapping 和 baseline 状态同步为最终状态。
6. 记录 v0.1 发布确认建议和已知限制。
7. 运行最终验证命令。
8. 生成对应 status 文档。

## 8. 验收标准

- README 与实际 API、Worker、Web 启动方式一致。
- 配置示例不包含密钥、token 或真实本地数据。
- Mapping 显示 v0.1 所有 Feature、Task、Status 状态一致。
- Baseline 结论真实反映已验证项和遗留限制。
- 不自动创建 release 分支或合并到主分支。

## 9. 测试要求

必须运行：

- `.\.venv\Scripts\python -m pytest`
- `.\.venv\Scripts\python -m ruff check .`
- `npm --prefix apps/web run build`

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- README 和配置说明更新。
- baseline、feature、mapping 状态收口。
- v0.1 发布确认建议。
- `docs/status/v0_1/status_task_022_v0_1_documentation_closeout.md`。

## 11. 注意事项

- 不宣告未验证的能力。
- 不自动发布 v0.1。
- 不将 RAGFlow 入库、知识库问答或生产部署能力写成已完成。
