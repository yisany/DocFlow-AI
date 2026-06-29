# Task 020：Web 路由控制与展示

## 1. 文档信息
- 版本：v0.4
- Task 编号：020
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_005_routing_persistence_api_web.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_020_web_routing_controls.md`

## 2. 分支要求
使用 `feature/v0.4_routing_persistence_api_web`。

## 3. 任务目标
在现有文档工作台展示格式、分类、Parser/Profile、来源和覆盖模式，并提供受控覆盖输入。

## 4. 修改范围
- `apps/web/src/` 文档上传、详情和 API client
- 相关前端单元测试

## 5. 不允许修改范围
- 不在浏览器保存外部服务密钥。
- 不允许自由文本输入任意 parser_id/profile。
- 不重构无关页面或设计系统。

## 6. 实施步骤
1. 更新 API 类型和表单模型。
2. 提供自动、文档类型、Profile、强制组合模式。
3. 展示分类/路由来源和版本摘要。
4. 处理 4xx PipelineError 与 UserAction。
5. 增加交互和状态测试。

## 7. 验收标准
- 用户能区分自动识别与手动覆盖。
- 非法组合在服务端拒绝后有明确提示。
- 默认上传流程保持兼容。

## 8. 测试要求
- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

## 9. 交付物
Web 控件、展示、API 类型、测试和 status。
