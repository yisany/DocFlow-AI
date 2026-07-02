# Feature 005：图片与扫描件 OCR Extractor

## 1. 文档信息

- 版本：v0.6
- Feature 编号：005
- 状态：draft
- 关联 baseline：`docs/baseline/v0_6_baseline.md`
- 关联 mapping：`docs/mapping/v0_6_mapping.md`
- 推荐分支：`feature/v0.6_image_ocr_extractor`

## 2. 功能目标

为受控图片格式和扫描件提供可替换、可超时的 OCR 提取能力，并生成统一文本和媒体产物。

## 3. 功能范围

- 明确首批图片 MIME/扩展名白名单并注册对应 DocType/Extractor。
- 通过适配层调用 OCR；自动化测试使用本地替身。
- 保存 OCR 文本、来源信息、置信度 metadata 和原始媒体引用。
- 处理像素数、页数、文件大小、超时和 OCR 不可用场景。
- 扫描 PDF 与文本型 PDF 的分流必须在 Feature 002/005 设计中形成单一职责。

## 4. 非目标范围

- 手写、公式、图纸、视频、实时摄像头或通用视觉理解。
- 将供应商密钥传给 Web、写入路由快照或提交到仓库。

## 5. 进入 ready 的条件

- Feature 001 完成，且 Feature 002 已明确扫描 PDF 分流边界。
- 明确 OCR 适配器协议、部署方式、超时、语言和资源阈值。
- 拆分 task，并准备无敏感内容的受控 fixtures 与替身输出。

## 6. 验收标准

- OCR 成功、无文字、低置信度、超时和适配器不可用均有受控结果。
- 测试不依赖真实 OCR 网络服务。
- 任务不会因外部工具异常无限挂起。
