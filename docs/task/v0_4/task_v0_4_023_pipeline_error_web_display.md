# Task 023：阶段错误与 Web 展示

## 1. 文档信息
- 版本：v0.4
- Task 编号：023
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_006_parse_quality_control.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_023_pipeline_error_web_display.md`

## 2. 分支要求
使用 `feature/v0.4_parse_quality_control`。

## 3. 任务目标
统一 API/Worker 阶段错误映射，并在 Web 展示质量等级、retryable 和 UserAction。

## 4. 修改范围
- API/Worker 错误转换与响应 schema
- Web 任务详情和错误组件
- 后端与前端测试

## 5. 不允许修改范围
- 不通过自由文本推断用户动作。
- 不输出密钥、绝对路径或完整正文。
- 不重构无关页面。

## 6. 实施步骤
1. 映射八类阶段错误代码。
2. 统一脱敏和 retryable/UserAction。
3. API 暴露质量与错误摘要。
4. Web 根据枚举展示重传、换 Profile、缩小文件等动作。
5. 测试未知值和降级 warning。

## 7. 验收标准
- 用户能区分格式、分类、路由、Parser、Processor、Writer 和 Checker 失败。
- UserAction 未知值安全降级，不执行任意行为。
- warning/degraded 不显示为普通成功。

## 8. 测试要求
- 相关后端 API/Worker 测试
- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`

## 9. 交付物
错误映射、Web 展示、测试和 status。
