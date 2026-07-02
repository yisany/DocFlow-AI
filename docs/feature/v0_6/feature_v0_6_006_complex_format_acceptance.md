# Feature 006：复杂格式综合验收

## 1. 文档信息

- 版本：v0.6
- Feature 编号：006
- 状态：draft
- 关联 baseline：`docs/baseline/v0_6_baseline.md`
- 关联 mapping：`docs/mapping/v0_6_mapping.md`
- 推荐分支：`feature/v0.6_complex_format_acceptance`

## 2. 功能目标

验证 PDF、PPTX、XLSX、图片/OCR 与既有上传、路由、Worker、产物、预览和入库链路兼容，
并完成 v0.6 收口。

## 3. 功能范围

- 建立跨格式正常、无效、边界、资源限制和降级验收矩阵。
- 验证 v2 路由快照、来源定位、质量报告和错误展示。
- 验证标准产物可被 Web 预览与既有入库流程消费。
- 回归 DOCX、Markdown、TXT。
- 更新 README、架构、baseline、mapping 和最终 status。

## 4. 非目标范围

- 在验收阶段引入新格式、重做解析架构或扩大 OCR 能力。

## 5. 进入 ready 的条件

- Feature 002–005 均完成并具备独立 status。
- 所有格式支持范围、依赖、限制和 fixtures 已固定。
- 拆分验收 task，并明确不能运行的外部联调如何隔离记录。

## 6. 验收标准

- baseline 中每项验收标准均有自动化证据或明确的受控人工验证记录。
- 完整测试、Ruff、前端测试和构建通过。
- 文档不再把规划能力描述为已实现能力。
