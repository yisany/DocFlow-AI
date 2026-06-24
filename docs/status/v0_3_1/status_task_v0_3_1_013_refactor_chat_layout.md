# Status：Task 013 refactor_chat_layout

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：013
- 状态：done
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_005_chat_citation_workspace.md`
- 关联 task：`docs/task/v0_3_1/task_v0_3_1_013_refactor_chat_layout.md`
- 执行分支：`feature/v0.3.1_chat_citation_workspace`
- 生成时间：2026-06-24

## 2. 执行摘要

已新增 `ChatWorkspace`、`ConversationList` 组件，将问答区升级为三栏工作台骨架，并把会话列表从 `App.vue` 内联模板中抽出。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/web/src/pages/ChatWorkspace.vue` | 问答工作台页面 |
| 新增 | `apps/web/src/components/chat/ConversationList.vue` | 会话列表组件 |
| 修改 | `apps/web/src/App.vue` | 问答视图切换为页面组件承接 |
| 修改 | `apps/web/scripts/verify-workspace.mjs` | 增加聊天工作区结构检查 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `npm --prefix apps/web test` | 通过 | `Verified 63 web workspace workflow checks.` |
| `npm --prefix apps/web run build` | 通过 | `vue-tsc -b && vite build` 成功 |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 问答页形成明确三栏结构 | 是 | 会话、消息、引用三栏已建立 |
| 会话列表更清晰，支持创建与切换 | 是 | 会话列表已独立组件化 |
| 消息区和引用区完成布局解耦 | 是 | 聊天页与引用面板分离 |
| 空会话和无消息状态提示明确 | 是 | 复用统一空态组件 |
| 不破坏原有会话与问答入口 | 是 | 继续沿用现有 API 与父层状态管理 |

## 6. 遗留问题

- 窄屏场景当前以纵向堆叠为主，后续如需要更细响应式交互，可再补 Drawer 级降级方案。

## 7. 风险与影响

问答页已脱离原始单列布局，后续引用交互和消息流优化都基于新的三栏结构继续演进。

## 8. 后续建议

继续执行 Task 014 和 Task 015，补齐消息项、输入区和引用证据面板联动。

## 9. 分支状态

- 当前分支：`feature/v0.3.1_chat_citation_workspace`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
