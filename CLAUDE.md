@AGENTS.md

## Claude Code

- 默认使用中文回复，除非用户明确要求其他语言。
- 修改文件前先说明 3 到 6 条计划，并列出预计修改的目标文件。
- 不要跳过本仓库的文档驱动流程；执行明确 task 前，先阅读对应 task、feature、baseline、mapping、相关 status，以及 README.md、docs/architecture/overview.md 和 docs/文档驱动开发规范.md。
- 保持 Codex 与 Claude Code 的规则来源一致；项目通用规则优先维护在 AGENTS.md，本文件只放 Claude Code 专属补充。
- 不要提交或输出 .env、Token、API Key、私钥、真实文档内容或 storage/ 中的用户数据。
- 行为变更必须补充或更新测试；无法运行验证时，明确说明未执行的命令和原因。
