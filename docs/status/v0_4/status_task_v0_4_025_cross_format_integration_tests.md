# Status：Task 025 跨格式集成测试

- 状态：done
- 执行分支：`feature/v0.4_multiformat_acceptance`
- 生成时间：2026-06-30

新增统一 API/Worker 集成测试，以临时 SQLite 和存储覆盖 DOCX、Markdown、TXT 的上传、分类、
路由、Profile、质量报告、标准产物登记和 Markdown 下载。DOCX fixture 在测试内生成，不包含
真实用户文档；所有路径均使用默认双注册表，不复制格式专属编排。

测试发现并修复 DOCX Writer 清理预先写入质量 JSON 的时序问题：数据库摘要仍先持久化，JSON
产物改为 Parser 完成后、Artifact 登记前写入。版本全量 364 项测试通过。
