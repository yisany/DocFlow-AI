# Task 027：v0.4 验收收口

## 1. 文档信息
- 版本：v0.4
- Task 编号：027
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_007_multiformat_acceptance.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_027_v0_4_acceptance.md`

## 2. 分支要求
使用 `feature/v0.4_multiformat_acceptance`；完成后停留在该分支，不创建 release、不合并、不发布。

## 3. 任务目标
对照 baseline 完成 v0.4 版本级验收、状态回写和 v0.5 前置条件确认。

## 4. 修改范围
- `docs/baseline/v0_4_baseline.md`
- `docs/mapping/v0_4_mapping.md`
- `docs/feature/v0_4/`
- 必要 README/架构说明
- 对应验收 status

## 5. 不允许修改范围
- 不新增业务功能。
- 不自动合并 dev/main，不创建 release，不删除分支或数据。
- 不伪造测试或完成状态。

## 6. 实施步骤
1. 确认 Task 001–026 均有真实 status。
2. 对照 baseline 验收标准逐项核验。
3. 运行后端全量测试、Ruff、前端测试与构建。
4. 核验文档支持矩阵、限制和 v0.5 前置条件。
5. 回写 baseline/feature/mapping 状态并生成最终 status。

## 7. 验收标准
- DOCX job-guide/generic 与 Markdown/TXT 闭环满足 baseline。
- 路由快照、覆盖、质量和错误可审计。
- 所有失败、限制和未执行命令被真实记录。

## 8. 测试要求
- `python -m pytest`
- `python -m ruff check .`
- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

## 9. 交付物
文档状态回写、版本验证记录和 `docs/status/v0_4/status_task_v0_4_027_v0_4_acceptance.md`。
