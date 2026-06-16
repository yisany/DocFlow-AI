# Task 017：Web 产物预览与下载

## 1. 文档信息

- 版本：v0.1
- Task 编号：017
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_004_web_document_workspace.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置依赖：Task 016 Web 解析任务轮询
- 预期 status：`docs/status/v0_1/status_task_017_web_artifact_preview.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认 Task 016 已完成并生成对应 status；
2. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
3. 切换到 `feature/v0.1_web_document_workspace`；
4. 在该 feature 分支上完成本 task；
5. 完成后停留在该 feature 分支；
6. 不自动合并回 `dev`；
7. 不删除任何分支。

## 3. 任务目标

实现解析产物列表、Markdown 安全预览和 ZIP/单项产物下载入口，使解析成功后用户能查看和获取结果。

## 4. 背景说明

Feature 003 已提供产物列表和下载接口。Web 需要在任务成功后加载产物，优先预览 Markdown，并提供下载链接。

## 5. 修改范围

允许修改：

- `apps/web/src/App.vue`
- `apps/web/src/components/`
- `apps/web/src/composables/`
- `apps/web/src/api/`
- `apps/web/src/styles.css`
- `apps/web/src/**/*.test.ts`
- `docs/status/v0_1/status_task_017_web_artifact_preview.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 后端 API、Worker 或数据库模型；
- 上传、列表和轮询既有契约；
- 将 Markdown 渲染为不受信任 HTML；
- 外部服务密钥或浏览器持久化凭据。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Task 016 status 和本 task。
2. 解析成功后调用产物列表 API。
3. 根据产物类型选择首个 Markdown 产物进行预览。
4. 以纯文本或安全渲染方式展示 Markdown，禁止执行不受信任 HTML/脚本。
5. 为 ZIP 和单项产物提供下载入口，使用 API client 生成受控下载 URL。
6. 展示空产物、加载中和下载错误状态。
7. 增加 Markdown 预览和下载入口测试或验证记录。
8. 运行本 task 要求的验证命令。
9. 生成对应 status 文档。

## 8. 验收标准

- 解析成功后可加载并展示产物列表。
- Markdown 产物可安全预览。
- ZIP 和单项产物可通过受控 API 下载。
- 空产物和文件缺失错误有明确 UI 反馈。
- 不执行不受信任 HTML 或脚本。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web run build`
- 如项目已有前端测试命令，运行产物预览和下载相关测试。

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 产物列表 UI。
- Markdown 预览 UI。
- 产物下载入口。
- 测试或验证记录。
- `docs/status/v0_1/status_task_017_web_artifact_preview.md`。

## 11. 注意事项

- 不使用 `v-html` 渲染未净化 Markdown。
- 不直接拼接服务器物理路径。
- 不修改后端下载契约。
