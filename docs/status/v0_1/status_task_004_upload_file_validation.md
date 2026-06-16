# Status：Task 004 upload_file_validation

## 1. 文档信息

- 版本：v0.1
- Task 编号：004
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_001_document_persistence.md`
- 关联 task：`docs/task/v0_1/task_004_upload_file_validation.md`
- 执行分支：`feature/v0.1_document_persistence`
- 生成时间：2026-06-16

## 2. 执行摘要

新增 DOCX 上传校验函数和异常，覆盖扩展名、文件大小、空文件名、路径分隔符和路径穿越输入。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `apps/api/src/docflow_api/config.py` | 增加 `max_upload_bytes` 安全默认值 |
| 新增 | `apps/api/src/docflow_api/upload_validation.py` | 上传文件名和大小校验 |
| 新增 | `tests/test_upload_validation.py` | 覆盖合法与非法上传输入 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `python -m pytest tests/test_upload_validation.py` | 失败 | 系统 Python 缺少项目依赖，改用项目虚拟环境验证 |
| `.\\.venv\\Scripts\\python -m pytest tests/test_upload_validation.py` | 通过 | 15 passed |
| `.\\.venv\\Scripts\\python -m ruff check apps/api/src/docflow_api packages/shared/src/docflow_shared tests/test_upload_validation.py` | 通过 | All checks passed |
| `.\\.venv\\Scripts\\python -m pytest` | 通过 | 121 passed, 1 warning |
| `.\\.venv\\Scripts\\python -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 合法 `.docx` 可通过 | 是 | 测试覆盖大小写扩展名 |
| 非 DOCX、超限、危险文件名被拒绝 | 是 | 测试覆盖 pdf/doc、超限、路径分隔符和 `..` |
| 不依赖外部服务 | 是 | 校验为纯函数 |
| 后续上传 API 可复用 | 是 | 暴露 `validate_docx_upload` 和明确异常 |
| 不写真实 storage | 是 | 校验不做文件写入 |

## 6. 遗留问题

- 暂无已知遗留问题。

## 7. 风险与影响

当前校验基于文件名和调用方提供的大小，后续 HTTP 上传 API 仍需在读取流时强制限制字节数。

## 8. 后续建议

Task 009 实现上传 API 时，应复用该校验并把异常映射为统一错误响应。

## 9. 分支状态

- 当前分支：`feature/v0.1_document_persistence`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
