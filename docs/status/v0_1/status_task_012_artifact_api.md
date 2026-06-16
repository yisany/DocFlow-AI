# Status：Task 012 artifact_api

## 1. 文档信息

- 版本：v0.1
- Task 编号：012
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_003_document_management_api.md`
- 关联 task：`docs/task/v0_1/task_012_artifact_api.md`
- 执行分支：`feature/v0.1_document_management_api`
- 生成时间：2026-06-16

## 2. 执行摘要

实现文档产物列表和受控产物下载接口，下载只读取数据库登记且存储适配器可解析的文件。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/api/src/docflow_api/services/artifacts.py` | 产物列表与文件读取服务 |
| 新增 | `apps/api/src/docflow_api/routes/documents.py` | 产物列表和下载路由 |
| 新增 | `tests/test_artifact_api.py` | 列表、Markdown 下载和文件缺失测试 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\\.venv\\Scripts\\python -m pytest tests/test_artifact_api.py` | 通过 | 3 passed |
| `.\\.venv\\Scripts\\python -m ruff check apps/api/src/docflow_api tests/test_artifact_api.py` | 通过 | All checks passed |
| `.\\.venv\\Scripts\\python -m pytest` | 通过 | 147 passed, 1 warning |
| `.\\.venv\\Scripts\\python -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 列表只返回登记产物 | 是 | 从 `ParseArtifact` 查询 |
| 下载限制在存储根目录 | 是 | 使用 `LocalFileStorage.resolve_path` |
| Markdown 可预览 | 是 | 返回登记的 `text/markdown` |
| 文件缺失明确错误 | 是 | 返回 `artifact_file_not_found` |
| 不依赖外部服务 | 是 | 临时数据库和临时 storage |

## 6. 遗留问题

- 暂无已知遗留问题。

## 7. 风险与影响

下载当前一次性读取文件内容；后续大文件下载可改为流式响应。

## 8. 后续建议

Web 预览 Markdown 时可直接请求下载接口并按媒体类型渲染。

## 9. 分支状态

- 当前分支：`feature/v0.1_document_management_api`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
