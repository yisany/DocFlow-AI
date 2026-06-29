# Task 008：Job Guide Profile Processor

## 1. 文档信息
- 版本：v0.4
- Task 编号：008
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_002_docx_job_guide_profile.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_008_job_guide_profile_processor.md`

## 2. 分支要求
使用 `feature/v0.4_docx_job_guide_profile`。

## 3. 任务目标
将现有作业指导书固定章节、Prompt 和语义增强迁入独立 JobGuideProcessor。

## 4. 修改范围
- `packages/docx_parser/src/docx_parser/pipeline/processors/`
- `packages/docx_parser/src/docx_parser/prompts/`
- Processor 注册与测试

## 5. 不允许修改范围
- 不改变 job-guide 章节语义和关键产物契约。
- 不让 Parser 重新承担业务类型判断。

## 6. 实施步骤
1. 从结构解析和 LLM 重组中抽离 job-guide 专属逻辑。
2. 注册 ProfileCapability 和 processor_version。
3. 使用 Block 顺序与来源定位绑定图片、表格和章节。
4. 保持离线规则路径与可选 LLM 路径。
5. 增加专属 Processor 测试。

## 7. 验收标准
- profile 真正选择 Processor，不只是元数据标签。
- 规则与 Prompt 不泄漏到 generic。
- 关键步骤、标准、安全提示和引用保留。

## 8. 测试要求
- `python -m pytest tests/test_pipeline_modules.py tests/test_document_parser.py`
- `python -m ruff check packages/docx_parser/src tests`

## 9. 交付物
JobGuideProcessor、注册、测试和 status。
