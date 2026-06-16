# Task 015：Web 上传与文档列表

## 1. 文档信息

- 版本：v0.1
- Task 编号：015
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_004_web_document_workspace.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置依赖：Task 014 Web API 客户端
- 预期 status：`docs/status/v0_1/status_task_015_web_upload_and_documents.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认 Task 014 已完成并生成对应 status；
2. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
3. 切换到 `feature/v0.1_web_document_workspace`；
4. 在该 feature 分支上完成本 task；
5. 完成后停留在该 feature 分支；
6. 不自动合并回 `dev`；
7. 不删除任何分支。

## 3. 任务目标

将 Web 静态工作台接入文档上传、文档列表和文档详情 API，使用户可选择或拖拽 DOCX 并查看真实文档数据。

## 4. 背景说明

Feature 003 已提供上传、列表和详情契约。Web 需要替换静态演示数据，建立上传、刷新、选中态和详情展示的最小业务闭环。

## 5. 修改范围

允许修改：

- `apps/web/src/App.vue`
- `apps/web/src/components/`
- `apps/web/src/composables/`
- `apps/web/src/styles.css`
- `apps/web/src/**/*.test.ts`
- `docs/status/v0_1/status_task_015_web_upload_and_documents.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 后端 API、Worker 或数据库模型；
- 解析任务轮询和产物预览逻辑；
- 外部服务密钥、浏览器存储和直连外部服务；
- 大范围重构现有视觉风格或引入大型 UI 框架。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Task 014 status 和本 task。
2. 检查现有静态工作台结构和样式。
3. 接入文档列表加载、空状态、加载状态和错误状态。
4. 实现文件选择和拖拽上传，只提示 DOCX 格式。
5. 上传成功后刷新列表并选中新文档。
6. 展示文档详情、最新版本、状态和基础元数据。
7. 增加关键状态测试或说明当前测试能力限制。
8. 运行本 task 要求的验证命令。
9. 生成对应 status 文档。

## 8. 验收标准

- 文档列表来自真实 API，不再依赖静态演示数据。
- 用户可选择或拖拽 DOCX 上传。
- 上传成功后列表刷新并展示真实文档详情。
- 上传失败显示后端安全错误消息。
- 页面保持现有视觉风格并支持基础响应式布局。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web run build`
- 如项目已有前端测试命令，运行上传和列表相关测试。

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 上传与文档列表/详情 UI。
- 相关组件或组合式逻辑。
- 关键状态测试或验证记录。
- `docs/status/v0_1/status_task_015_web_upload_and_documents.md`。

## 11. 注意事项

- 不在本 task 中创建解析任务。
- 不实现 Markdown 预览或产物下载。
- 不保存外部服务密钥。
