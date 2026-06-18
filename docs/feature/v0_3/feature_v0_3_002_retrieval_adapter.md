# Feature 002：检索适配与引用归一化

## 1. 文档信息

- 版本：v0.3
- Feature 编号：002
- 状态：ready
- 关联 baseline：`docs/baseline/v0_3_baseline.md`
- 关联 mapping：`docs/mapping/v0_3_mapping.md`
- 推荐分支：`feature/v0.3_retrieval_adapter`

## 2. 功能目标

在 `packages/ragflow_client` 和 API 服务层之间建立知识库检索适配能力，将外部检索结果转换为 DocFlow 内部可持久化、可展示的上下文和引用结构。

## 3. 背景与问题

v0.2 已建立 RAGFlow 客户端和文档入库链路，但问答场景需要按问题检索知识库内容。若 API 或回答编排直接消费 RAGFlow 原始响应，外部字段变化会扩散到会话、引用和 Web 展示层。

## 4. 功能范围

- 扩展 RAGFlow 客户端协议，增加知识库检索所需的最小方法。
- 定义检索请求、检索命中、归一化引用和上下文片段模型。
- 将 RAGFlow 原始命中转换为 DocFlow 内部字段。
- 对空结果、远端错误、超时和无效响应提供明确错误边界。
- 提供假客户端或假传输层测试，不访问真实 RAGFlow 服务。

## 5. 非目标范围

- 不实现 LLM 回答生成。
- 不定义 SSE 事件协议。
- 不实现 Web 引用展示。
- 不实现多知识库自动路由。
- 不承诺检索质量指标或召回率。

## 6. 设计方案

RAGFlow 原始 HTTP 细节继续封装在 `packages/ragflow_client` 内。API 层增加一个检索服务，将会话绑定的知识库、用户问题和检索配置转换为客户端调用，并输出回答编排可消费的标准结构。

建议最小数据流：

```text
conversation knowledge base
  -> retrieval request
  -> ragflow client search method
  -> normalized retrieval chunks
  -> normalized citations
```

引用归一化应尽量携带文档名、章节名、片段内容、外部文档 ID、chunk ID、score 和排序；缺失字段允许为空，但不应阻断整体回答流程。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| `packages/ragflow_client/` | 修改 | 增加检索请求、响应和客户端方法 |
| `apps/api/src/docflow_api/services/` | 新增或修改 | 增加检索适配服务 |
| `packages/shared/` | 新增或修改 | 如需共享检索和引用领域类型 |
| `tests/` | 新增或修改 | 覆盖检索转换、错误处理和空结果 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 004 | `docs/task/v0_3/task_v0_3_004_ragflow_retrieval_client.md` | 扩展 RAGFlow 检索客户端协议和模型 | ready |
| Task 005 | `docs/task/v0_3/task_v0_3_005_retrieval_normalization.md` | 实现检索命中到上下文和引用的归一化服务 | ready |
| Task 006 | `docs/task/v0_3/task_v0_3_006_retrieval_tests.md` | 使用假客户端覆盖成功、空结果和错误场景 | ready |

## 9. 依赖关系

- 前置 Feature：依赖 v0.2 RAGFlow 客户端与知识库配置。
- 并行关系：可与 Feature 001 的模型评审并行，但引用持久化依赖 Feature 001。
- 后续 Feature：Feature 003、Feature 004。

## 10. 验收标准

- 上层回答编排不需要解析 RAGFlow 原始响应。
- 检索结果可转换为上下文片段和引用记录。
- 空检索结果和检索失败有明确返回或异常语义。
- 单元测试不访问真实网络服务。
- RAGFlow Token 不出现在日志、测试断言或 Web 代码中。

## 11. 风险与限制

- RAGFlow 检索 API 字段可能随版本变化，需要在 task 中记录基于的接口假设。
- 引用粒度受 RAGFlow 切片策略限制，首版只保证尽量可定位。
- 检索配置过多会扩大范围，首版应保留少量必要参数。

## 12. 后续建议

完成后进入 Feature 003，将归一化上下文交给回答编排和 LLM 适配层使用。
