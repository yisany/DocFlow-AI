# Task 009：DOCX Profile 回归

## 1. 文档信息
- 版本：v0.4
- Task 编号：009
- 状态：draft
- 关联 baseline：`docs/baseline/v0_4_baseline.md`
- 关联 feature：`docs/feature/v0_4/feature_v0_4_002_docx_job_guide_profile.md`
- 关联 mapping：`docs/mapping/v0_4_mapping.md`
- 预期 status：`docs/status/v0_4/status_task_v0_4_009_docx_profile_regression.md`

## 2. 分支要求
使用 `feature/v0.4_docx_job_guide_profile`。

## 3. 任务目标
验证 DOCX 提取解耦后 job-guide 核心产物无回归，非作业指导书稳定进入 generic。

## 4. 修改范围
- DOCX 脱敏 fixtures
- `tests/test_document_parser.py`
- `tests/test_pipeline_modules.py`
- 新增 Profile 回归测试

## 5. 不允许修改范围
- 不以放宽断言掩盖产物回归。
- 不调用真实 LLM、RAGFlow 或 Redis。

## 6. 实施步骤
1. 固定作业指导书与普通 DOCX 样例。
2. 比较章节、参数、图片引用、chunks 和 RAGFlow Markdown。
3. 验证 generic 不生成六章节占位。
4. 覆盖无表格、无图片和定位降级。
5. 记录不可避免差异和风险。

## 7. 验收标准
- job-guide 核心正文、图片、知识库与 RAGFlow 产物通过回归。
- generic 不虚构标题或业务章节。
- 所有测试使用临时目录和替身。

## 8. 测试要求
- `python -m pytest tests/test_document_parser.py tests/test_pipeline_modules.py`
- 新增 DOCX Profile 回归测试
- `python -m ruff check packages/docx_parser/src tests`

## 9. 交付物
fixtures、回归测试、差异说明和 status。
