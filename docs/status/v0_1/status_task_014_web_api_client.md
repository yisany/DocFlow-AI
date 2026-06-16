# Status：Task 014 web_api_client

## 1. 文档信息

- 版本：v0.1
- Task 编号：014
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 feature：`docs/feature/v0_1/feature_v0_1_004_web_document_workspace.md`
- 关联 task：`docs/task/v0_1/task_014_web_api_client.md`
- 执行分支：`feature/v0.1_web_document_workspace`
- 生成时间：2026-06-16

## 2. 执行摘要

新增 Web API 类型与客户端，统一通过 `/api` 访问文档、解析任务、产物和上传接口，并将后端错误 envelope 转换为前端稳定错误对象。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/web/src/api/types.ts` | 定义分页、文档、版本、任务、产物、上传进度和错误类型 |
| 新增 | `apps/web/src/api/client.ts` | 封装 `/api` 请求、上传进度、下载 URL 和错误转换 |
| 新增 | `apps/web/package-lock.json` | 锁定前端依赖安装结果 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `fnm use 22; npm run build` | 通过 | `vue-tsc -b && vite build` 通过 |
| `npm test` | 未执行 | `apps/web/package.json` 未定义测试脚本 |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 所有 API 调用使用 `/api` 前缀 | 是 | 客户端集中定义 `API_PREFIX = '/api'` |
| TypeScript 类型匹配公开响应 | 是 | 覆盖 Feature 003 文档、任务和产物契约 |
| 错误响应统一转换 | 是 | `DocFlowApiError` 读取 `detail.error.code/message` |
| 上传支持进度回调 | 是 | 使用 `XMLHttpRequest.upload.onprogress` |
| 测试不依赖真实后端 | 是 | 本轮仅运行静态构建，未连接外部服务 |

## 6. 遗留问题

- 暂无 API client 单元测试；当前项目未配置前端测试脚本。

## 7. 风险与影响

Web 下载入口依赖后端保持 `/api/artifacts/{artifact_id}/download` 契约稳定。

## 8. 后续建议

Feature 005 可补充 Web 流程测试，覆盖 API client 成功与错误响应。

## 9. 分支状态

- 当前分支：`feature/v0.1_web_document_workspace`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是

