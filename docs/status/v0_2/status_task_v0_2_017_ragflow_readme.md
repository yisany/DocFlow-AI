# Status：Task 017 RAGFlow 联调说明

## 1. 文档信息

- 版本：v0.2
- Task 编号：017
- 状态：done
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_005_indexing_workspace.md`
- 关联 task：`docs/task/v0_2/task_v0_2_017_ragflow_readme.md`
- 执行分支：`feature/v0.2_indexing_workspace`
- 生成时间：2026-06-17

## 2. 执行摘要

新增 `README.ragflow.md`，说明配置变量、本地联调顺序、API 验证入口、测试边界和常见故障。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `README.ragflow.md` | RAGFlow 配置与联调说明 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\.venv\Scripts\python.exe -m ruff check .` | 通过 | All checks passed |
| 人工检查 `README.ragflow.md` | 通过 | 未写入真实 token、账号、密码或私有服务地址 |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 列出必要配置项 | 是 | 覆盖 `DOCFLOW_` 与 `RAGFLOW_` |
| 说明本地联调顺序 | 是 | API、Worker、Web、Redis 均已说明 |
| 明确自动化测试边界 | 是 | 说明 fake/mock，不依赖真实服务 |
| 包含常见故障 | 是 | 覆盖配置缺失、长时间索引、失败重试等 |

## 6. 遗留问题

未执行真实 RAGFlow 联调，文档中的联调步骤需由具备测试环境和 token 的人员验证。

## 7. 风险与影响

文档只包含变量名和占位说明，不包含敏感值。

## 8. 后续建议

真实联调后补充 RAGFlow 版本号和状态码差异说明。

## 9. 分支状态

- 当前分支：`feature/v0.2_indexing_workspace`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
