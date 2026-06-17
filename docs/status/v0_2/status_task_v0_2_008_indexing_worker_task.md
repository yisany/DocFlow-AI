# Status：Task 008 文档入库 Worker 流程

## 1. 文档信息

- 版本：v0.2
- Task 编号：008
- 状态：done
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_003_document_indexing_workflow.md`
- 关联 task：`docs/task/v0_2/task_v0_2_008_indexing_worker_task.md`
- 执行分支：`feature/v0.2_document_indexing_workflow`
- 生成时间：2026-06-17

## 2. 执行摘要

新增文档入库 Worker 处理函数和 Celery 任务，支持创建本地入库记录、上传 Markdown 产物、保存远端文档 ID 并触发 RAGFlow 解析。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/worker/src/docflow_worker/tasks/indexing.py` | 新增 `process_document_indexing` 和 `index_document_task` |
| 新增 | `tests/test_indexing_worker.py` | 覆盖提交成功和远端失败 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `.\.venv\Scripts\python.exe -m pytest tests/test_indexing_workflow.py tests/test_indexing_worker.py -q` | 通过 | 13 passed |
| `$env:LLM_ENABLE='False'; .\.venv\Scripts\python.exe -m pytest -q` | 通过 | 210 passed, 1 warning |
| `.\.venv\Scripts\python.exe -m ruff check .` | 通过 | All checks passed |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 成功提交后保存外部文档 ID | 是 | `ragflow_document_id` 保存为假客户端返回值 |
| 上传使用 Markdown 产物 | 是 | 测试验证上传文件名为 `manual.md` |
| 触发 RAGFlow 解析 | 是 | 调用 `start_parsing(dataset_id)` |
| 远端错误标记失败 | 是 | 记录状态变为 `failed` |
| 测试不访问真实网络 | 是 | 使用假 RAGFlow 客户端 |

## 6. 遗留问题

暂无已知遗留问题。

## 7. 风险与影响

Worker 任务目前未暴露 API 入口，需 Feature 005 接入用户操作。

## 8. 后续建议

Feature 005 应通过 API 编排该入库任务。

## 9. 分支状态

- 当前分支：`feature/v0.2_document_indexing_workflow`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
