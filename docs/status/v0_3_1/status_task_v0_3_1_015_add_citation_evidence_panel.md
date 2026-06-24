# Status：Task 015 add_citation_evidence_panel

## 1. 文档信息

- 版本：v0.3.1
- Task 编号：015
- 状态：done
- 关联 baseline：`docs/baseline/v0_3_1_baseline.md`
- 关联 feature：`docs/feature/v0_3_1/feature_v0_3_1_005_chat_citation_workspace.md`
- 关联 task：`docs/task/v0_3_1/task_v0_3_1_015_add_citation_evidence_panel.md`
- 执行分支：`feature/v0.3.1_chat_citation_workspace`
- 生成时间：2026-06-24

## 2. 执行摘要

已新增 `CitationPanel` 和 `CitationCard`，并在父层增加 citation 上下文管理，实现消息内引用按钮与右侧证据面板的高亮联动。

## 3. 变更内容

| 类型 | 文件 | 说明 |
| --- | --- | --- |
| 新增 | `apps/web/src/components/chat/CitationPanel.vue` | 引用证据面板 |
| 新增 | `apps/web/src/components/chat/CitationCard.vue` | 单条引用卡片 |
| 修改 | `apps/web/src/components/chat/ChatMessageItem.vue` | 支持消息内引用按钮 |
| 修改 | `apps/web/src/App.vue` | 新增 citation source 和高亮状态管理 |

## 4. 测试结果

| 命令 | 结果 | 说明 |
| --- | --- | --- |
| `npm --prefix apps/web test` | 通过 | `Verified 63 web workspace workflow checks.` |
| `npm --prefix apps/web run build` | 通过 | `vue-tsc -b && vite build` 成功 |

## 5. 验收标准对照

| 验收标准 | 是否满足 | 说明 |
| --- | --- | --- |
| 回答完成后可在独立面板查看 citations | 是 | 右侧面板独立展示 |
| 面板展示文档、章节、片段等关键信息 | 是 | 组件对关键字段做降级展示 |
| citations 为空或字段缺失时页面不报错 | 是 | 空面板使用统一空态 |
| 回答内容与证据卡片之间存在联动 | 是 | 消息内 citation chip 与右侧卡片共享高亮状态 |
| 不修改后端协议 | 是 | 继续使用现有 citations 字段 |

## 6. 遗留问题

- 当前证据面板展示的是当前选中或最近带引用消息的 citations，后续如需支持跨消息并排对照，可再扩展 citation source 切换逻辑。

## 7. 风险与影响

新增 citation 上下文状态后，消息更新和会话切换时需要同步重置引用高亮；当前已通过 `syncCitationContext` 统一兜底。

## 8. 后续建议

v0.3.1 的 5 个 feature 已全部完成，可统一回写 baseline / feature / task / mapping 状态并进入版本级收口。

## 9. 分支状态

- 当前分支：`feature/v0.3.1_chat_citation_workspace`
- 是否已合并 dev：否
- 是否删除分支：否
- 是否需要用户手动验证：是
