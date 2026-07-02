# Feature 002：文本型 PDF Extractor

## 1. 文档信息

- 版本：v0.6
- Feature 编号：002
- 状态：draft
- 关联 baseline：`docs/baseline/v0_6_baseline.md`
- 关联 mapping：`docs/mapping/v0_6_mapping.md`
- 推荐分支：`feature/v0.6_pdf_extractor`

## 2. 功能目标

接入文本型 PDF，在保留页级来源定位的前提下生成统一 blocks、tables、media 和标准产物。

## 3. 功能范围

- 注册 `pdf` DocType 与 PDF Extractor，并接入 `generic` 业务 Parser。
- 解析可复制文本的 PDF；提取页级文本、受支持表格和图片。
- 处理空文本层、加密、损坏、页数超限和提取超时。
- 增加本地受控 fixtures、单元测试及 API/Worker 集成测试。

## 4. 非目标范围

- 扫描 PDF OCR；该能力归 Feature 005。
- 完整版面还原、公式识别或 PDF 编辑。
- 在本 Feature 中选择尚未评审的第三方依赖。

## 5. 进入 ready 的条件

- Feature 001 完成。
- 明确 PDF 库、许可证、页数/文件大小边界和扫描 PDF 判定方式。
- 拆分 task，并定义正常、加密、损坏、空文本层和超限 fixtures。

## 6. 验收标准

- 文本型 PDF 可通过现有上传、Worker、产物和预览链路。
- 每个主要 block 具有页级来源定位。
- 不支持、加密、损坏和超限输入返回稳定错误或受控 warning。
