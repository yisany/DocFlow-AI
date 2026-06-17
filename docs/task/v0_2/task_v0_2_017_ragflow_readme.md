# Task 017：RAGFlow 联调说明

## 1. 文档信息

- 版本：v0.2
- Task 编号：017
- 状态：ready
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_005_indexing_workspace.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 前置任务：Task 015、Task 016
- 预期 status：`docs/status/v0_2/status_task_v0_2_017_ragflow_readme.md`

## 2. 任务目标

编写 `README.ragflow.md`，说明 RAGFlow 配置变量、本地联调步骤、测试边界和常见故障。

## 3. 修改范围

- `README.ragflow.md`
- 必要的 status / mapping 回写

## 4. 不允许修改范围

- 不写入真实 token、账号、密码或私有服务地址。
- 不要求单元测试访问真实 RAGFlow。
- 不修改生产部署配置。

## 5. 验收标准

- 文档列出必要的 `RAGFLOW_` 和 `DOCFLOW_` 配置项。
- 文档说明 API、Worker、Web 和 Redis 的本地联调顺序。
- 文档明确自动化测试使用 fake/mock，不依赖真实服务。
- 文档包含常见失败场景和排查建议。

## 6. 测试要求

- 人工检查文档不包含真实密钥。
- `.\.venv\Scripts\python.exe -m ruff check .`
