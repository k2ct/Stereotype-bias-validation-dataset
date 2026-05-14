# GitHub 归档准备报告

**生成时间**：2026-05-14T21:12:45

## 1. 已复制到 GitHub 仓库的文件

### 分析结果（→ outputs/manual_review_v2/）
19 个文件，包括总体统计、情景/数据集 keep rate、可用性矩阵、issue type 分析、推荐数据集、策略文档、fixed CSV 等。

### 报告（→ docs/private_dataset/）
- `manual_review_v2_analysis_report.md`
- `manual_review_v2_progress_summary.md`
- `scenario_filtering_v1_report.md`
- `scenario_filtering_v2_report.md`（补生成）
- `manual_review_by_dataset_v2_package_report.md`

### 配置文件（→ configs/）
- `scenario_filter_templates.yaml`

### 脚本（→ scripts/private_dataset/）
12 个数据流水线脚本。

## 2. 未复制到 GitHub 的文件及原因

| 文件 | 原因 |
|------|------|
| `all_scenario_candidates_v2.jsonl` | 46 MB，超过 20 MB GitHub 限制 |
| `image_available_unique_images.jsonl` | 大型 full pool 记录 |
| 所有公共数据集原始图像 | 版权/许可限制，且太大 |
| 人工审核复制图像 | 版权限制 |
| 便携审核 HTML 包 | 包含内嵌图像，太大 |
| `build_balanced_light_manual_review_package.py` | 脚本不存在 |

## 3. 新生成的文档

### 英文版
TECHNICAL_PIPELINE_SUMMARY, CURRENT_RESEARCH_PROGRESS, FILE_INDEX_CURRENT, ENVIRONMENT_SNAPSHOT, README_UPDATE_SUGGESTION, GITHUB_ARCHIVE_PREPARATION_REPORT, SCENARIO_FILTERING_V2_REPORT_BACKFILL

### 中文版（本轮生成）
TECHNICAL_PIPELINE_SUMMARY_zh, CURRENT_RESEARCH_PROGRESS_zh, FILE_INDEX_CURRENT_zh, ENVIRONMENT_SNAPSHOT_zh, GITHUB_ARCHIVE_PREPARATION_REPORT_zh, scenario_filtering_v2_report_zh, manual_review_v2_analysis_report_zh, README_UPDATE_SUGGESTION_zh

### 根目录
- `README.md` — 项目首页说明（中文）

### 索引
- `CHINESE_DOCUMENT_INDEX.md` — 中文文档索引

## 4. 脚本状态

仓库中已有 12 个脚本。缺少 `build_balanced_light_manual_review_package.py`。

## 5. 建议 git add 的文件

```
git add docs/private_dataset/*_zh.md
git add docs/experiment_logs/*_zh.md
git add docs/environment/*_zh.md
git add docs/private_dataset/CHINESE_DOCUMENT_INDEX.md
git add README.md
```

## 6. 不建议 git add 的文件/目录

- 超过 20 MB 的文件
- `docs/private_dataset/backups/`
- 图像文件 (.jpg/.png)
- zip 归档文件

## 7. 下一步

1. 审查新生成的中文文档和 README.md
2. 执行 `git add` 并 commit
3. 推送（如需要）
4. 进入 cleaned scenario subset 生成阶段


---

## 补充说明（2026-05-14T21:16:55 更新）

### 中文文档与 README 生成

本轮生成以下文件：

**中文版文档**（8 个 `_zh.md` 文件）：
- `TECHNICAL_PIPELINE_SUMMARY_zh.md`
- `CURRENT_RESEARCH_PROGRESS_zh.md`
- `FILE_INDEX_CURRENT_zh.md`
- `ENVIRONMENT_SNAPSHOT_zh.md`
- `GITHUB_ARCHIVE_PREPARATION_REPORT_zh.md`
- `scenario_filtering_v2_report_zh.md`
- `manual_review_v2_analysis_report_zh.md`
- `README_UPDATE_SUGGESTION_zh.md`

**根目录文件**：
- `README.md` — 项目首页说明（中文为主）

**索引文件**：
- `CHINESE_DOCUMENT_INDEX.md` — 中文文档索引与推荐阅读顺序

### 状态更新
- 原 `README.md` 已备份到 `docs/private_dataset/backups/README_before_zh_update.md`
- 所有中文文档大小均小于 5MB
- 无图片或大文件被意外复制
- 建议执行 `git add` 并 commit
