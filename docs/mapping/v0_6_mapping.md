# v0.6 Baseline Mapping

## 1. 文档信息

- 版本：v0.6
- 状态：ready
- baseline：`docs/baseline/v0_6_baseline.md`
- 最后更新：2026-07-02

## 2. Feature 映射

| Feature | Feature 文档 | 状态 | 前置依赖 |
| --- | --- | --- | --- |
| Feature 001 | `docs/feature/v0_6/feature_v0_6_001_complex_extraction_contract.md` | ready | v0.5 done |
| Feature 002 | `docs/feature/v0_6/feature_v0_6_002_pdf_extractor.md` | draft | Feature 001 |
| Feature 003 | `docs/feature/v0_6/feature_v0_6_003_pptx_extractor.md` | draft | Feature 001 |
| Feature 004 | `docs/feature/v0_6/feature_v0_6_004_xlsx_extractor.md` | draft | Feature 001 |
| Feature 005 | `docs/feature/v0_6/feature_v0_6_005_image_ocr_extractor.md` | draft | Feature 001 |
| Feature 006 | `docs/feature/v0_6/feature_v0_6_006_complex_format_acceptance.md` | draft | Feature 002–005 |

## 3. Task 映射

| Task | Feature | Task 文档 | 预期 Status | 状态 |
| --- | --- | --- | --- | --- |
| Task 001 | Feature 001 | `docs/task/v0_6/task_v0_6_001_complex_extraction_contract.md` | `docs/status/v0_6/status_task_v0_6_001_complex_extraction_contract.md` | ready |

后续 Task 必须在 `docs/task/v0_6/` 内继续按 `002` 递增，并在对应 Feature 进入 `ready` 时补充。

## 4. 推荐执行顺序

Task 001 → Feature 001 验收 → Feature 002 → Feature 003 → Feature 004 → Feature 005 → Feature 006。

## 5. 当前完成情况

| 类型 | 总数 | ready | draft | done |
| --- | --- | --- | --- | --- |
| Feature | 6 | 1 | 5 | 0 |
| Task | 1 | 1 | 0 | 0 |
