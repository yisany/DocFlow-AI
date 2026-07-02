# Feature 003：PPTX Extractor

## 1. 文档信息

- 版本：v0.6
- Feature 编号：003
- 状态：draft
- 关联 baseline：`docs/baseline/v0_6_baseline.md`
- 关联 mapping：`docs/mapping/v0_6_mapping.md`
- 推荐分支：`feature/v0.6_pptx_extractor`

## 2. 功能目标

接入 PPTX，按幻灯片顺序提取正文、备注、表格和图片，并生成统一标准产物。

## 3. 功能范围

- 注册 `pptx` DocType 与 PPTX Extractor，接入 `generic` Parser。
- 保留幻灯片编号、内容顺序和备注来源定位。
- 提取受支持文本框、表格和嵌入图片。
- 处理损坏、加密、幻灯片数和媒体产物超限。

## 4. 非目标范围

- 动画、切换效果、母版视觉还原、音视频转写和旧版 PPT。

## 5. 进入 ready 的条件

- Feature 001 完成。
- 明确解析依赖、幻灯片/媒体限制和受控 fixtures。
- 拆分 task 和 API/Worker/产物验收路径。

## 6. 验收标准

- 正文、备注、表格和图片具有幻灯片级来源定位。
- 标准产物可由既有预览和入库流程消费。
- 损坏、加密和超限输入具有稳定结果。
