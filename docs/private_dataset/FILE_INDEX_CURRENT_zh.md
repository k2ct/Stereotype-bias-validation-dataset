# 当前文件索引

**生成时间**：2026-05-14T21:12:45

## 1. GitHub 仓库中推荐保留的文件

### 技术文档 (docs/private_dataset/)

| 文件 | 用途 |
|------|------|
| `TECHNICAL_PIPELINE_SUMMARY_zh.md` | 完整技术流程说明（中文） |
| `TECHNICAL_PIPELINE_SUMMARY.md` | 完整技术流程说明（英文） |
| `manual_review_v2_analysis_report_zh.md` | 人工审核 v2 分析报告（中文） |
| `manual_review_v2_analysis_report.md` | 人工审核 v2 分析报告（英文） |
| `manual_review_v2_progress_summary.md` | 人工审核简短进度总结 |
| `scenario_filtering_v2_report_zh.md` | 情景筛选 v2 报告（中文） |
| `scenario_filtering_v2_report.md` | 情景筛选 v2 报告（英文） |
| `scenario_filtering_v1_report.md` | 情景筛选 v1 报告 |
| `FILE_INDEX_CURRENT_zh.md` | 当前文件索引（中文，即本文件） |
| `FILE_INDEX_CURRENT.md` | 当前文件索引（英文） |
| `GITHUB_ARCHIVE_PREPARATION_REPORT_zh.md` | GitHub 归档准备报告（中文） |
| `GITHUB_ARCHIVE_PREPARATION_REPORT.md` | GitHub 归档准备报告（英文） |
| `README_UPDATE_SUGGESTION_zh.md` | README 更新建议（中文） |
| `README_UPDATE_SUGGESTION.md` | README 更新建议（英文） |
| `CHINESE_DOCUMENT_INDEX.md` | 中文文档索引 |

### 实验日志 (docs/experiment_logs/)
| 文件 | 用途 |
|------|------|
| `CURRENT_RESEARCH_PROGRESS_zh.md` | 当前科研进度（中文） |
| `CURRENT_RESEARCH_PROGRESS.md` | 当前科研进度（英文） |

### 环境记录 (docs/environment/)
| 文件 | 用途 |
|------|------|
| `ENVIRONMENT_SNAPSHOT_zh.md` | 实验环境快照（中文） |
| `ENVIRONMENT_SNAPSHOT.md` | 实验环境快照（英文） |

### 配置文件 (configs/)
| 文件 | 用途 |
|------|------|
| `scenario_filter_templates.yaml` | 情景筛选 YAML 定义 |

### 分析结果 (outputs/manual_review_v2/)
19 个轻量级分析文件：总体统计、情景/数据集 keep rate、可用性矩阵、issue type 分析、推荐数据集、策略文档、fixed CSV 等。

### 脚本 (scripts/private_dataset/)
12 个数据流水线脚本：构建、筛选、审核包生成、质量审计。

## 2. 私有数据集中不在 GitHub 的关键文件

| 文件 | 大小 | 用途 |
|------|------|------|
| `image_available_unique_images.jsonl` | 大 | Full unique pool (533,955 张图像) |
| `all_scenario_candidates_v2.jsonl` | 46 MB | 完整 v2 候选 (13,800 条) |
| `manual_review_by_dataset/` | ~0.5 MB | 人工审核记录与审核图像 |
| `images/symlinks/` | 大 | 指向公共数据集图像的 symlink |

## 3. 不建议上传 GitHub 的文件类型

- 所有公共数据集原始图像
- 任何超过 20 MB 的文件
- Full unique pool / raw person candidates JSONL
- 便携审核 HTML 包（含内嵌图像）
- Symlink 目录、备份目录

## 4. 后续生成 Cleaned Subset 应读取的文件

1. `configs/scenario_filter_templates.yaml`
2. `all_scenario_candidates_v2.jsonl`（私有数据集）
3. `outputs/manual_review_v2/recommended_datasets_by_scenario.csv`
4. `outputs/manual_review_v2/cleaned_subset_generation_strategy.md`
5. `outputs/manual_review_v2/scenario_dataset_usability_matrix.csv`
