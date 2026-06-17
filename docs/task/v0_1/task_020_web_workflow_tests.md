# Task 020：Web 工作流测试

## 1. 文档信息

- 版本：v0.1
- Task 编号：020
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_005_parse_workflow_acceptance.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置依赖：Task 019 后端集成测试
- 预期 status：`docs/status/v0_1/status_task_020_web_workflow_tests.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认 Task 019 已完成并生成对应 status；
2. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
3. 切换到 `feature/v0.1_parse_workflow_acceptance`；
4. 在该 feature 分支上完成本 task；
5. 完成后停留在该 feature 分支；
6. 不自动合并回 `dev`；
7. 不删除任何分支。

## 3. 任务目标

为 Web 文档工作台补充关键用户流程测试或轻量可验证替身，覆盖上传入口、文档列表、任务状态、失败反馈和产物区域的前端行为。

## 4. 背景说明

Feature 004 已完成 Web 接入，但项目尚未配置前端测试脚本。v0.1 收口需要至少提供可重复执行的前端构建和关键流程验证方式。

## 5. 修改范围

允许修改：

- `apps/web/src/`
- `apps/web/package.json`
- `apps/web/package-lock.json`
- `apps/web/` 测试配置文件；
- `docs/status/v0_1/status_task_020_web_workflow_tests.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 后端 API、Worker 或数据库模型；
- Web 公开 API 契约；
- 引入大型 UI 框架或重写页面结构；
- 外部服务密钥、遥测或真实网络依赖。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Task 019 status 和本 task。
2. 检查 Web 现有构建、测试脚本和依赖。
3. 优先补充轻量前端测试脚本；如依赖缺失且无法安装，则记录构建级验证限制。
4. 覆盖上传入口、空状态、错误状态、任务状态和产物区的关键渲染。
5. 如发现 Feature 004 的验收缺陷，只做最小修复。
6. 运行前端构建和可用测试命令。
7. 生成对应 status 文档。

## 8. 验收标准

- 前端具备可重复执行的关键流程验证方式。
- 上传、列表、任务和产物区域至少被测试或被明确记录为构建验证覆盖。
- 不依赖真实 API、Redis、Worker、RAGFlow 或外部网络。
- `npm --prefix apps/web run build` 通过。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web run build`
- 如新增前端测试脚本，运行该测试脚本。

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- Web 工作流测试或验证脚本。
- 必要的最小 Web 验收缺陷修复。
- `docs/status/v0_1/status_task_020_web_workflow_tests.md`。

## 11. 注意事项

- 不把真实后端作为前端测试前提。
- 不引入与本 task 无关的设计系统改造。
- 不跳过构建验证。
