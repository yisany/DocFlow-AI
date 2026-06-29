# Task 003：ExtractedDocument 有序 Block 契约

## 1. 文档信息
- 版本：v0.4
- Task 编号：003
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_001_classification_routing_contract.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_003_extracted_document_block_contract.md`

## 2. 分支要求
使用 `feature/v0.4_classification_routing_contract`。

## 3. 任务目标
定义 ExtractedDocument、Block、SourceLocation、SourceSpan、Table 与 Media 引用契约。

## 4. 修改范围
- `packages/document_parser/src/document_parser/`
- `tests/test_document_parser.py` 或新增等价契约测试

## 5. 不允许修改范围
- 不实现 DOCX/Markdown/TXT 提取。
- 不把绝对路径或格式专属大对象加入核心模型。

## 6. 实施步骤
1. 定义 Block 类型、唯一 block_id 和严格递增 order_index。
2. 定义受控来源定位与可选跨度。
3. 定义 table/media 明细及 resource_ref 完整性校验。
4. 允许受控 metadata 扩展并限制不可序列化值。
5. 增加顺序、悬空引用和降级定位测试。

## 7. 验收标准
- 标题、正文、表格、图片和列表可位于同一阅读顺序。
- 重复顺序、重复 ID、悬空资源引用被拒绝。
- 无精确页码时可保留段落或节点定位而不伪造位置。

## 8. 测试要求
- `python -m pytest tests/test_document_parser.py`
- 新增的 Block 契约测试文件
- `python -m ruff check packages/document_parser/src tests`

## 9. 交付物
有序提取模型、验证逻辑、测试和 status。
