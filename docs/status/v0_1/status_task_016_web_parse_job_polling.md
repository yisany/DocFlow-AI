# Status：Task 016 web_parse_job_polling

## 1. 文档信息

- 版本：v0.1
- Task 编号：016
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_004_web_document_workspace.md`
- 关联 task：`docs/task/v0_1/task_016_web_parse_job_polling.md`
- 执行分支：`feature/v0.1_web_document_workspace`
- 生成时间：2026-06-16

## 2. 执行摘要

接入解析任务创建、状态展示、受控轮询和失败重试，轮询会在终态、错误、切换文档或组件卸载时停止。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/web/src/composables/useParseJobPolling.ts` | 提供有边界的任务轮询 composable |
| 修改 | `apps/web/src/App.vue` | 接入创建任务、进度展示、失败原因和重试操作 |
| 修改 | `apps/web/src/styles.css` | 补充任务状态和操作按钮样式 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `fnm use 22; npm run build` | 通过 | `vue-tsc -b && vite build` 通过 |
| `npm test` | 未执行 | `apps/web/package.json` 未定义测试脚本 |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 用户可创建解析任务 | 是 | 调用 `createParseJob()` |
| `parsed` / `failed` 后停止轮询 | 是 | 终态集合控制停止 |
| 切换文档或卸载清理旧轮询 | 是 | `selectDocument()` 和 `onBeforeUnmount()` 均停止 |
| 失败状态展示并允许重试 | 是 | 展示 `error_message`，失败任务启用重试 |
| 不使用 WebSocket 或无限轮询 | 是 | 2 秒间隔，最多 120 次 |

## 6. 遗留问题

- 轮询间隔和最大次数当前为首版固定值，后续可按真实任务耗时调整。

## 7. 风险与影响

如果后端新增更多终态，Web 需要同步更新终态集合。

## 8. 后续建议

Feature 005 应覆盖解析成功、失败和重试的真实服务组合场景。

## 9. 分支状态

- 当前分支：`feature/v0.1_web_document_workspace`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是

