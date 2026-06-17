# Status：Task 020 web_workflow_tests

## 1. 文档信息

- 版本：v0.1
- Task 编号：020
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_005_parse_workflow_acceptance.md`
- 关联 task：`docs/task/v0_1/task_020_web_workflow_tests.md`
- 执行分支：`feature/v0.1_parse_workflow_acceptance`
- 生成时间：2026-06-16

## 2. 执行摘要

新增零依赖 Web 工作流验证脚本，并接入 `npm test`，覆盖工作台关键 API、上传、状态反馈、任务操作、Markdown 预览和轮询清理契约。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `apps/web/package.json` | 新增 `test` 脚本 |
| 新增 | `apps/web/scripts/verify-workspace.mjs` | Web 工作流契约验证 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `fnm use 22; npm --prefix apps/web test` | 通过 | Verified 19 checks |
| `fnm use 22; npm --prefix apps/web run build` | 通过 | `vue-tsc -b && vite build` 通过 |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 前端具备可重复验证方式 | 是 | `npm --prefix apps/web test` |
| 上传、列表、任务和产物区域被覆盖 | 是 | 脚本检查关键源码契约 |
| 不依赖真实后端或外部网络 | 是 | 只读取本地源码 |
| Web 构建通过 | 是 | Vite 构建通过 |

## 6. 遗留问题

- 当前不是浏览器交互级 E2E 测试；真实浏览器闭环留给 Task 021。

## 7. 风险与影响

源码契约验证能防止关键入口被误删，但不能替代 DOM 交互和网络 mock 测试。

## 8. 后续建议

后续可引入 Vitest 或 Playwright，覆盖真实点击、上传和轮询 UI 行为。

## 9. 分支状态

- 当前分支：`feature/v0.1_parse_workflow_acceptance`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是

