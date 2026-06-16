# Status：Task 005 parser_registry

## 1. 文档信息

- 版本：v0.1
- Task 编号：005
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_002_async_parse_jobs.md`
- 关联 task：`docs/task/v0_1/task_005_parser_registry.md`
- 执行分支：`feature/v0.1_async_parse_jobs`
- 生成时间：2026-06-16

## 2. 执行摘要

新增 Worker 侧解析器注册表，默认只注册 DOCX 解析器，并按文件扩展名选择 `DocumentParser`。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/worker/src/docflow_worker/parsers/` | 解析器注册表、默认 DOCX 注册和未知格式异常 |
| 新增 | `tests/test_parser_registry.py` | 覆盖 DOCX 命中、未知格式拒绝和重复注册拒绝 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\\.venv\\Scripts\\python -m pytest tests/test_parser_registry.py` | 通过 | 3 passed |
| `.\\.venv\\Scripts\\python -m ruff check apps/worker/src/docflow_worker packages/document_parser/src tests/test_parser_registry.py` | 通过 | All checks passed |
| `.\\.venv\\Scripts\\python -m pytest` | 通过 | 133 passed, 1 warning |
| `.\\.venv\\Scripts\\python -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 默认注册表只包含 DOCX | 是 | `registered_extensions()` 返回 `(".docx",)` |
| `.docx` 可选择 `DocxParser` | 是 | 测试断言 parser id 为 `docx` |
| 未知扩展名被拒绝 | 是 | 测试覆盖 `.pdf` |
| 不导入 API 路由 | 是 | 注册表位于 Worker 包，仅依赖协议和 DOCX parser |
| 测试不依赖外部服务 | 是 | 测试只构造注册表 |

## 6. 遗留问题

- 暂无已知遗留问题。

## 7. 风险与影响

首版只支持 DOCX；后续新增格式时需要显式注册并补测试。

## 8. 后续建议

继续执行 Worker 解析任务，将注册表用于真实任务执行。

## 9. 分支状态

- 当前分支：`feature/v0.1_async_parse_jobs`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
