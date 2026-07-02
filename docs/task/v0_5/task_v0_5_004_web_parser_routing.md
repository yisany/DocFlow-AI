# Task 004：Web 双模式 Parser 路由

## 1. 文档信息

- 版本：v0.5
- Task 编号：004
- 状态：done
- 关联 baseline：`docs/baseline/v0_5_baseline.md`
- 关联 feature：`docs/feature/v0_5/feature_v0_5_001_doctype_parser_routing.md`
- 关联 mapping：`docs/mapping/v0_5_mapping.md`
- 预期 status：`docs/status/v0_5/status_task_v0_5_004_web_parser_routing.md`

## 2. 分支要求

在 `feature/v0.5_doctype_parser_routing` 执行，不自动合并。

## 3. 任务目标

解析记录面板只保留自动识别和指定 Parser，并按 DocType 过滤选项和展示 v2 快照。

## 4. 修改范围

- `apps/web/src/api/`
- `DocumentParseRecordsPanel.vue` 及相关页面和测试

## 5. 实施步骤

1. 更新 API TypeScript 类型。
2. 从文件名只读推导 DocType。
3. 实现两种模式和 Parser 选项过滤。
4. 展示 v2 路由详情。

## 6. 验收标准

- TXT/MD 只有通用 Parser，DOCX 支持通用和作业指导书。
- 请求不提交 DocType 或 Extractor。
- 不展示旧 Profile/override_mode。

## 7. 测试要求

- `npm --prefix apps/web test`
- `npm --prefix apps/web run build`
