# Status：Task 021 Parse Quality Checker

- 状态：done
- 执行分支：`feature/v0.4_parse_quality_control`
- 生成时间：2026-06-30

新增版本化、确定性的 Parse Quality Checker，统计正文、标题、表格、媒体、定位和疑似乱码指标，
并输出 ok、warning、degraded、failed 四级报告。空输出判定 failed；缺定位、明显乱码和
Job Guide 缺标题按规则降级。可选能力缺失仅保留提示，不误判为内容质量问题。

质量控制相关后端 17 项测试通过，Ruff 通过；无外部模型或网络依赖。
