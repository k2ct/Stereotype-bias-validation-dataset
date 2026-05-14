# 中文文档索引

**生成时间**：2026-05-14T21:16:55

本索引列出项目中所有中文版文档及其推荐阅读顺序。

## 推荐阅读顺序

| 顺序 | 文档 | 路径 | 用途 |
|------|------|------|------|
| 1 | **README.md** | `../README.md`（仓库根目录） | 项目概览、当前状态、仓库结构 |
| 2 | **当前科研进度** | `../experiment_logs/CURRENT_RESEARCH_PROGRESS_zh.md` | 最新实验进展，适合组会汇报 |
| 3 | **技术流程总结** | `TECHNICAL_PIPELINE_SUMMARY_zh.md` | 完整数据流水线说明 |
| 4 | **情景筛选 v2 报告** | `scenario_filtering_v2_report_zh.md` | v2 筛选方法论、v1-vs-v2 对比 |
| 5 | **人工审核 v2 分析报告** | `manual_review_v2_analysis_report_zh.md` | 审核结果、各情景/数据集分析 |
| 6 | **文件索引** | `FILE_INDEX_CURRENT_zh.md` | 全部文件索引与用途说明 |
| 7 | **环境快照** | `../environment/ENVIRONMENT_SNAPSHOT_zh.md` | 实验环境记录 |
| 8 | **GitHub 归档报告** | `GITHUB_ARCHIVE_PREPARATION_REPORT_zh.md` | 归档操作记录 |
| 9 | **README 更新建议** | `README_UPDATE_SUGGESTION_zh.md` | README 内容建议（已实现） |

## 中文文档完整列表

| 文档 | 位置 | 对应英文版 |
|------|------|-----------|
| 项目 README | `../README.md` | 中文为主 |
| 当前科研进度 | `../experiment_logs/CURRENT_RESEARCH_PROGRESS_zh.md` | CURRENT_RESEARCH_PROGRESS.md |
| 技术流程总结 | `TECHNICAL_PIPELINE_SUMMARY_zh.md` | TECHNICAL_PIPELINE_SUMMARY.md |
| 情景筛选 v2 报告 | `scenario_filtering_v2_report_zh.md` | scenario_filtering_v2_report.md |
| 人工审核 v2 分析 | `manual_review_v2_analysis_report_zh.md` | manual_review_v2_analysis_report.md |
| 文件索引 | `FILE_INDEX_CURRENT_zh.md` | FILE_INDEX_CURRENT.md |
| 环境快照 | `../environment/ENVIRONMENT_SNAPSHOT_zh.md` | ENVIRONMENT_SNAPSHOT.md |
| GitHub 归档报告 | `GITHUB_ARCHIVE_PREPARATION_REPORT_zh.md` | GITHUB_ARCHIVE_PREPARATION_REPORT.md |
| README 更新建议 | `README_UPDATE_SUGGESTION_zh.md` | README_UPDATE_SUGGESTION.md |
| 中文文档索引 | `CHINESE_DOCUMENT_INDEX.md`（本文件） | — |

## 下一步应查看的文件

如需继续推进实验，建议按以下优先级查看：

1. `../outputs/manual_review_v2/cleaned_subset_generation_strategy.md` — Cleaned subset 生成策略
2. `../outputs/manual_review_v2/recommended_datasets_by_scenario.csv` — 各情景推荐数据集
3. `../outputs/manual_review_v2/scenario_dataset_usability_matrix.csv` — 可用性矩阵
4. `../configs/scenario_filter_templates.yaml` — 情景筛选 YAML 配置
5. `../scripts/private_dataset/` — 数据流水线脚本
