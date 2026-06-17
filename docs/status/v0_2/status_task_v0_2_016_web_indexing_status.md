# Status：Task 016 Web 入库状态与操作

## 1. 文档信息

- 版本：v0.2
- Task 编号：016
- 状态：done
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_005_indexing_workspace.md`
- 关联 task：`docs/task/v0_2/task_v0_2_016_web_indexing_status.md`
- 执行分支：`feature/v0.2_indexing_workspace`
- 生成时间：2026-06-17

## 2. 执行摘要

在 Web 文档工作台新增 RAGFlow 入库状态区、提交入库、失败重试和有界轮询能力。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `apps/web/src/api/types.ts` | 新增 `IndexingRecord` 类型 |
| 修改 | `apps/web/src/api/client.ts` | 新增入库创建、查询和重试 API client |
| 修改 | `apps/web/src/App.vue` | 新增入库状态展示、操作按钮和轮询逻辑 |
| 修改 | `apps/web/src/styles.css` | 新增入库状态补充样式 |
| 修改 | `apps/web/scripts/verify-workspace.mjs` | 扩展前端静态检查项 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `fnm use 22; npm --prefix apps/web test` | 通过 | Verified 26 checks |
| `fnm use 22; npm --prefix apps/web run build` | 通过 | vue-tsc 与 Vite build 通过 |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| Web 可显示未入库、入库中、成功和失败状态 | 是 | 入库状态标签覆盖主要状态 |
| 用户可从文档版本发起入库 | 是 | `提交入库` 调用创建 API |
| 失败记录可触发重试 | 是 | `重试入库` 调用 retry API |
| 轮询有上限且切换文档会停止 | 是 | 120 次上限，切换/卸载清理 timer |

## 6. 遗留问题

未使用真实浏览器截图验收；本次以前端静态检查和生产构建作为验证。

## 7. 风险与影响

前端仅展示 dataset id 和状态摘要，不展示或保存 RAGFlow token。

## 8. 后续建议

真实联调后可根据 RAGFlow 状态耗时调整轮询间隔。

## 9. 分支状态

- 当前分支：`feature/v0.2_indexing_workspace`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
