# Status：Task 003 local_file_storage

## 1. 文档信息

- 版本：v0.1
- Task 编号：003
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_001_document_persistence.md`
- 关联 task：`docs/task/v0_1/task_003_local_file_storage.md`
- 执行分支：`feature/v0.1_document_persistence`
- 生成时间：2026-06-16

## 2. 执行摘要

新增 `docflow_storage` 本地存储包，提供受控相对 storage key 的写入、读取、存在性判断和安全路径解析。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 修改 | `pyproject.toml` | 增加 `packages/storage/src` 到构建包和 pytest 路径 |
| 新增 | `packages/storage/src/docflow_storage/` | 本地存储适配器和存储异常 |
| 新增 | `tests/test_local_storage.py` | 覆盖写入、复制和路径逃逸拒绝 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `python -m pytest tests/test_local_storage.py` | 通过 | 8 passed；该测试不依赖缺失的第三方服务 |
| `.\\.venv\\Scripts\\python -m pytest tests/test_local_storage.py` | 通过 | 8 passed |
| `.\\.venv\\Scripts\\python -m ruff check packages apps tests/test_local_storage.py` | 通过 | All checks passed |
| `.\\.venv\\Scripts\\python -m pytest` | 通过 | 121 passed, 1 warning |
| `.\\.venv\\Scripts\\python -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 可写入配置本地根目录 | 是 | `LocalFileStorage` 初始化并写入 root 下路径 |
| 返回相对存储键 | 是 | 写入方法返回传入的受控 key |
| 路径穿越和绝对路径被拒绝 | 是 | 测试覆盖 `..`、绝对路径和反斜杠 |
| 不污染真实 storage | 是 | 测试使用 pytest 临时目录 |
| 调用方无需拼物理路径 | 是 | 通过 `resolve_path` 和读写方法封装 |

## 6. 遗留问题

- 暂无已知遗留问题。

## 7. 风险与影响

当前仅实现单机本地存储，不包含云对象存储、文件去重或垃圾回收。

## 8. 后续建议

后续上传 API 应通过该适配器写入文件，并只把 `storage_key` 保存到数据库。

## 9. 分支状态

- 当前分支：`feature/v0.1_document_persistence`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
