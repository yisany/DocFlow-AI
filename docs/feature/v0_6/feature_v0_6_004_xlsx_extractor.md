# Feature 004：XLSX Extractor

## 1. 文档信息

- 版本：v0.6
- Feature 编号：004
- 状态：draft
- 关联 baseline：`docs/baseline/v0_6_baseline.md`
- 关联 mapping：`docs/mapping/v0_6_mapping.md`
- 推荐分支：`feature/v0.6_xlsx_extractor`

## 2. 功能目标

接入 XLSX，按工作表输出结构化表格、可检索文本和可预览标准产物。

## 3. 功能范围

- 注册 `xlsx` DocType 与 XLSX Extractor，接入 `generic` Parser。
- 保留工作表名和单元格区域来源定位。
- 明确定义公式单元格、空行列、合并单元格和日期/数值的读取语义。
- 处理损坏、加密、工作表数、单元格数和产物量超限。

## 4. 非目标范围

- 执行宏、重新计算公式、完整图表渲染、外部链接抓取和旧版 XLS。

## 5. 进入 ready 的条件

- Feature 001 完成。
- 明确解析依赖、公式读取策略、资源阈值和受控 fixtures。
- 拆分 task 和结构化表格验收用例。

## 6. 验收标准

- 工作表数据可稳定映射为统一表格和预览内容。
- 来源定位可以回溯到工作表及区域。
- 公式、空表、损坏和超限输入具有明确语义。
