# Task 018：Web 状态反馈与基础可访问性

## 1. 文档信息

- 版本：v0.1
- Task 编号：018
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_004_web_document_workspace.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 前置依赖：Task 017 Web 产物预览与下载
- 预期 status：`docs/status/v0_1/status_task_018_web_state_and_accessibility.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认 Task 017 已完成并生成对应 status；
2. 确认当前仓库无未提交的用户改动，或确认改动与本任务不冲突；
3. 切换到 `feature/v0.1_web_document_workspace`；
4. 在该 feature 分支上完成本 task；
5. 完成后停留在该 feature 分支；
6. 不自动合并回 `dev`；
7. 不删除任何分支。

## 3. 任务目标

完善 Web 文档工作台的空状态、加载状态、错误状态、键盘操作、响应式布局和基础测试，使首版界面可交付给 Feature 005 做闭环验收。

## 4. 背景说明

前四个 Web task 完成业务能力后，需要收口交互状态和基础可访问性，避免首版在异常、窄屏或键盘操作下不可用。

## 5. 修改范围

允许修改：

- `apps/web/src/App.vue`
- `apps/web/src/components/`
- `apps/web/src/composables/`
- `apps/web/src/styles.css`
- `apps/web/src/**/*.test.ts`
- `docs/status/v0_1/status_task_018_web_state_and_accessibility.md`

## 6. 不允许修改范围

除非用户明确确认，否则不得修改：

- 后端 API、Worker 或数据库模型；
- 引入大型 UI 框架或完整重写设计系统；
- 外部服务密钥、浏览器持久化凭据或遥测；
- Feature 005 的真实服务组合验收文档。

## 7. 实施步骤

1. 阅读 baseline、feature、mapping、Task 017 status 和本 task。
2. 检查工作台全部业务状态，补齐空、加载、错误、成功和禁用态。
3. 确认按钮、上传控件和列表项支持基础键盘操作和可识别标签。
4. 调整响应式布局，避免主要文本和控件重叠。
5. 补充关键组件或页面测试。
6. 运行前端构建和可用测试命令。
7. 生成对应 status 文档。

## 8. 验收标准

- 主要工作流均有明确加载、空状态和错误反馈。
- 上传、解析、重试、预览和下载按钮具备清晰可用/禁用态。
- 键盘用户可完成主要操作。
- 移动和桌面宽度下控件不重叠。
- `npm --prefix apps/web run build` 通过。

## 9. 测试要求

必须运行：

- `npm --prefix apps/web run build`
- 如项目已有前端测试命令，运行全部前端测试。

如验证无法执行，必须在 status 文档中记录命令、失败原因和影响范围。

## 10. 交付物

- 状态反馈与基础可访问性改进。
- 前端测试或验证记录。
- `docs/status/v0_1/status_task_018_web_state_and_accessibility.md`。

## 11. 注意事项

- 不扩大到完整设计系统重构。
- 不新增外部遥测或网络服务。
- 不替代 Feature 005 的真实闭环验收。
