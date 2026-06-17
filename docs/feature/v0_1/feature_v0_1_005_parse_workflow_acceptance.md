# Feature 005：解析闭环验收

## 1. 文档信息

- 版本：v0.1
- Feature 编号：005
- 状态：done
- 关联 baseline：`docs/baseline/v0_1_baseline.md`
- 关联 mapping：`docs/mapping/v0_1_mapping.md`
- 推荐分支：`feature/v0.1_parse_workflow_acceptance`

## 2. 功能目标

对 v0.1 的数据库、存储、异步任务、API 和 Web 进行版本级集成验收，确认一个 DOCX 可以从浏览器上传并最终预览、下载解析产物，同时补齐运行文档和已知限制。

## 3. 背景与问题

各 Feature 独立通过不能证明跨进程、跨模块链路可用。需要在接近实际部署的组合环境中验证配置、代理、任务投递、状态同步、文件访问和用户操作是否一致。

## 4. 功能范围

- 定义 v0.1 版本级验收样例和可重复执行步骤。
- 验证 SQLite、Redis、API、Worker 和 Web 的组合运行。
- 验证上传、持久化、任务投递、解析、状态查询、预览和下载全链路。
- 验证非法文件、解析失败、Worker 暂停、重复操作和重试等关键失败路径。
- 运行后端测试、Ruff、前端测试或构建以及必要的集成验证。
- 更新 README、本地运行说明、配置示例和故障排查说明。
- 汇总已知限制，并给出 baseline 是否可进入发布确认的结论。

## 5. 非目标范围

- 新增超出 v0.1 baseline 的业务能力。
- 进行生产级压力测试、容量承诺或高可用验证。
- 接入真实 RAGFlow、LLM 或外部网络服务。
- 自动创建 release 分支、合并到 main 或发布版本。
- 在验收 Feature 中重构已经通过验收的模块。

## 6. 设计方案

采用分层验收：先运行最快的单元测试和静态检查，再运行服务边界集成测试，最后执行一次浏览器端完整业务流程。测试数据使用受控 fixture 和临时目录，不读写用户真实 `storage/` 内容。

```text
unit and contract checks
  -> database and worker integration
  -> API integration
  -> Web build and interaction checks
  -> full DOCX workflow acceptance
  -> documentation and release recommendation
```

发现问题时只回到归属 Feature 的最小 Task 修复，不在验收任务中扩大设计范围。

## 7. 涉及文件或模块

| 模块 / 文件 | 变更类型 | 说明 |
| --- | --- | --- |
| `tests/` | 修改或新增 | 跨模块集成和版本级回归测试 |
| `apps/web/` 测试目录 | 修改或新增 | 关键用户流程测试 |
| `README.md` | 修改 | 补充完整本地运行和验证流程 |
| `.env.example` | 修改 | 仅补充变量名和无敏感默认值 |
| `docs/` | 修改或新增 | 验收说明、已知限制和状态回写 |
| `docker-compose.yml` | 必要时修改 | 仅修复 v0.1 本地联调所需配置 |

## 8. Task 拆分

| Task | 文档路径 | 目标 | 状态 |
| --- | --- | --- | --- |
| Task 019 | `docs/task/v0_1/task_019_backend_integration_tests.md` | 覆盖持久化、任务和 API 集成路径 | done |
| Task 020 | `docs/task/v0_1/task_020_web_workflow_tests.md` | 覆盖 Web 关键用户流程 | done |
| Task 021 | `docs/task/v0_1/task_021_full_parse_workflow_acceptance.md` | 执行真实服务组合的闭环验收 | done |
| Task 022 | `docs/task/v0_1/task_022_v0_1_documentation_closeout.md` | 更新运行文档并形成版本结论 | done |

## 9. 依赖关系

- 前置 Feature：Feature 001、Feature 002、Feature 003、Feature 004。
- 后续 Feature：无；完成后进入 v0.1 baseline 收口与用户发布确认。
- 阻塞条件：任一前置 Feature 未完成或其 Task 缺少对应 Status 时，不应宣告本 Feature 完成。

## 10. 验收标准

- 可按文档准备 SQLite 数据库并启动 Redis、API、Worker 和 Web。
- 用户可在 Web 上传一个受控 DOCX，并在不阻塞 HTTP 请求的情况下创建解析任务。
- Worker 完成解析后，页面可展示成功状态、预览 Markdown 并下载产物。
- 服务重启后，文档、任务和产物信息仍可查询。
- 至少验证一种非法上传、一次解析失败和一次显式重试路径。
- `python -m pytest`、`python -m ruff check .` 和 `npm --prefix apps/web run build` 通过，或在 Status 中真实记录无法执行原因。
- README 和配置示例与实际运行方式一致，不含密钥或真实文档。
- 所有 v0.1 Task 均有对应 Status，Mapping 与 Baseline 状态已同步。

## 11. 风险与限制

- 本地环境中的 LibreOffice、SQLite、Redis 和 Node.js 版本差异可能影响验收。
- 完整浏览器流程可能比单元测试更慢且对服务启动顺序敏感。
- 验收通过只代表 v0.1 定义的单机闭环，不代表生产容量与高可用能力。

## 12. 后续建议

用户确认 v0.1 达到发布条件后，再创建 release 分支；之后进入 v0.2 RAGFlow 知识库入库设计与 Task 拆分。
