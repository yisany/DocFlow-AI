# Status：Task v0.3.1 016 Vue Router 页面职责下沉

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：016
- 状态：done
- 关联需求：`C:/Users/yisany/Downloads/docflow-ai-codex-ui-package/docs/requirements/frontend-workbench-requirements.md`
- 关联原型：`docs/prototypes/docflow-ai-prototype-topnav-compactqa.html`
- 执行分支：`feature/v0.3.1_ui_prototype_topnav`
- 生成时间：2026-06-25

## 2. 执行摘要

本次基于顶部导航原型引入 `vue-router@4`，将工作台总览、文档解析、知识库发布和知识库问答改为真实路由，并将原先集中在 `App.vue` 的业务状态和接口调用下沉到各页面组件。`App.vue` 现在只保留 Provider、AppShell、页面标题和 `RouterView`。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/web/src/router/index.ts` | 定义 `/`、`/documents`、`/publishing`、`/chat` 四个主路由 |
| 新增 | `apps/web/src/utils/display.ts` | 抽取状态文案、色调、格式化和引用 key 生成 |
| 修改 | `apps/web/src/App.vue` | 收敛为应用壳层，不再持有业务状态 |
| 修改 | `apps/web/src/pages/*.vue` | 页面自行加载数据和处理业务动作 |
| 修改 | `apps/web/src/components/layout/*` | 顶部导航使用真实路由，右上角保留全局上传 |
| 修改 | `apps/web/scripts/verify-workspace.mjs` | 调整为校验路由架构和页面级职责 |
| 修改 | `apps/web/package.json` / `package-lock.json` | 新增 `vue-router@4` |
| 修改 | `apps/web/src/styles.css` | 对齐顶部导航原型宽度、圆角和紧凑问答密度 |
| 修改 | `apps/web/src/components/dashboard/*` | 收口总览指标、最近文档、待办面板的圆角、渐变、间距 |
| 修改 | `apps/web/src/components/chat/*` | 收口会话列表、消息引用 chip、引用证据卡片的紧凑密度 |
| 修改 | `apps/web/src/components/publishing/*` | 收口发布中心可发布文档和入库记录面板样式 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `npm --prefix apps/web test` | 通过 | `Verified 71 web workspace workflow checks.` |
| `npm --prefix apps/web run build` | 通过 | 首次沙箱内因 esbuild 子进程 `spawn EPERM` 失败；提升权限重跑后 Vite 构建成功 |
| `npm --prefix apps/web test` | 通过 | UI 样式收口后重跑，`Verified 71 web workspace workflow checks.` |
| `npm --prefix apps/web run build` | 通过 | UI 样式收口后重跑，`vue-tsc -b && vite build` 成功 |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 总览理解文档处理、入库和问答状态 | 是 | 总览页自行聚合文档和会话数据 |
| 总览进入解析、发布和问答 | 是 | 使用 Vue Router 跳转 |
| 上传 DOCX 并看到状态变化 | 是 | `/documents?upload=1` 触发全局上传入口 |
| 发起解析、查看状态、处理失败 | 是 | 文档页保留解析创建、轮询和重试 |
| 预览 Markdown 并下载产物 | 是 | 文档页保留 artifact 读取和下载 |
| 查看可发布文档并提交入库 | 是 | 发布页保留入库提交 |
| 查看入库状态、失败原因、详情并重试 | 是 | 发布页保留记录、详情抽屉、同步、重试 |
| 入库完成后进入问答 | 是 | 入库记录 ready 状态可跳转问答 |
| 创建或选择会话，发送问题并查看回答 | 是 | 问答页保留会话和 SSE 逻辑 |
| 查看回答引用来源和证据片段 | 是 | 问答页保留引用面板和引用卡片 |
| 空态、加载态、失败态和成功态明确 | 是 | 页面级 `ErrorNotice`、`LoadingBlock`、`EmptyState`、成功消息 |
| 页面围绕业务流程组织 | 是 | 顶部导航四页和总览流程卡围绕上传到引用追溯组织 |

## 6. 遗留问题

- 项目没有 `lint` 脚本，本次未运行 lint。
- PowerShell profile 中 `fnm` 初始化仍会输出权限错误，但没有阻断 `npm test` 和提升权限后的 `npm run build`。

## 7. 风险与影响

- 业务状态从 `App.vue` 下沉到页面后，跨页共享依赖通过路由 query 传递；未引入全局状态库。
- 总览页全局入库统计仍基于当前可用文档状态聚合，缺失专门后端统计接口时不虚构数据。

## 8. 分支状态

- 当前分支：`feature/v0.3.1_ui_prototype_topnav`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
