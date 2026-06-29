# Status：Task 003 ExtractedDocument 有序 Block 契约

## 1. 文档信息

- 状态：done
- 关联 task：`docs/task/v0_4/task_v0_4_003_extracted_document_block_contract.md`
- 执行分支：`feature/v0.4_classification_routing_contract`
- 生成时间：2026-06-29

## 2. 执行摘要

新增有序 Block、来源定位、来源跨度、表格和媒体资源契约，并在文档构造时验证顺序、
唯一性、资源完整性和 metadata 可序列化性。

## 3. 主要变更

- Block 支持标题、正文、列表、表格、图片和注释类型。
- 拒绝重复 Block ID、重复或逆序 order_index、悬空引用及资源类型错误。
- 支持段落、节点等无页码来源定位，不伪造页码。

## 4. 测试结果

- 定向契约测试：31 passed。
- 完整后端测试：311 passed，1 warning。
- `python -m ruff check .`：通过。

## 5. 验收结论

验收标准全部满足；具体格式提取留给后续 Feature。

## 6. 分支状态

- 当前分支：`feature/v0.4_classification_routing_contract`
- 是否已合并 dev：否，等待 Feature 001 提交后按用户授权合并。
- 是否删除分支：否。
