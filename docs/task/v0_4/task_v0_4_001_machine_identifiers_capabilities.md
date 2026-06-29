# Task 001：机器标识与受控 Capability

## 1. 文档信息
- 版本：v0.4
- Task 编号：001
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_001_classification_routing_contract.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_001_machine_identifiers_capabilities.md`

## 2. 分支要求
创建或切换到 `feature/v0.4_classification_routing_contract`；完成后停留在该分支，不合并、不发布、不删除分支。

## 3. 任务目标
建立 document_type、profile、parser_id 的共享校验，以及 ExtractionCapability、UserAction 等受控枚举。

## 4. 修改范围
- `packages/document_parser/`：新增格式无关标识与能力类型。
- `packages/shared/`：仅放置跨 API/Worker/Web 稳定共享的枚举。
- `tests/`：新增命名和能力校验测试。

## 5. 不允许修改范围
- 不实现分类、路由、Parser 或数据库迁移。
- 不静默转换大小写、驼峰或分隔符。

## 6. 实施步骤
1. 搜索现有 parser_id、profile 和状态枚举使用点。
2. 实现 snake_case/kebab-case 共享校验。
3. 定义细粒度 ExtractionCapability 与 UserAction。
4. 增加未知值、混合命名和自由字符串拒绝测试。
5. 更新公共导出并生成 status。

## 7. 验收标准
- `job_guide`、`job-guide`、`pdf-ocr` 分别在正确字段合法。
- camelCase、混合分隔符和未知 Capability 被明确拒绝。
- API 与 Worker 可复用同一类型，不产生重复枚举。

## 8. 测试要求
- `python -m pytest tests/test_document_parser.py`
- 新增的标识与 Capability 测试文件
- `python -m ruff check packages/document_parser/src packages/shared/src tests`

## 9. 交付物
共享类型、校验测试及对应 status 文档。
