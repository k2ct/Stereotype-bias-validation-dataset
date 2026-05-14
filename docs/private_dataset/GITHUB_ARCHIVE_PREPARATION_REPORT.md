# GitHub Archive Preparation Report

**Generated**: 2026-05-14T20:29:39.509233

## 1. Files Copied to GitHub Repository

### Analysis Results (→ outputs/manual_review_v2/)
- analysis/overall_manual_review_summary.csv (555 bytes)
- analysis/overall_manual_review_summary.json (662 bytes)
- analysis/scenario_keep_rate_summary.csv (2137 bytes)
- analysis/scenario_keep_rate_summary.json (7399 bytes)
- analysis/dataset_keep_rate_summary.csv (2133 bytes)
- analysis/dataset_keep_rate_summary.json (4376 bytes)
- analysis/scenario_dataset_usability_long.csv (4954 bytes)
- analysis/scenario_dataset_usability_matrix.csv (2066 bytes)
- analysis/scenario_dataset_usability_matrix.json (19857 bytes)
- analysis/issue_type_summary.csv (109 bytes)
- analysis/issue_type_by_scenario.csv (507 bytes)
- analysis/issue_type_by_dataset.csv (202 bytes)
- analysis/manual_notes_keywords_summary.csv (389 bytes)
- analysis/recommended_datasets_by_scenario.csv (2003 bytes)
- analysis/recommended_datasets_by_scenario.json (5769 bytes)
- analysis/cleaned_subset_generation_strategy.md (6459 bytes)
- manual_review/all_manual_review_by_dataset_v2_fixed.csv (322786 bytes)
- manual_review/all_manual_review_by_dataset_v2_fixed_keep_yes.csv (151176 bytes)
- manual_review/all_manual_review_by_dataset_v2_fixed_keep_maybe.csv (7003 bytes)

### Reports (→ docs/private_dataset/)
- reports/manual_review_v2_analysis_report.md (10618 bytes)
- reports/scenario_filtering_v1_report.md (8276 bytes)
- reports/manual_review_by_dataset_v2_package_report.md (3038 bytes)

### Configs (→ configs/)
- configs/scenario_filter_templates.yaml (12765 bytes)

### Scripts (→ scripts/private_dataset/)

### Total files copied: 23

## 2. Files Not Copied (with reasons)


**Update**: `scenario_filtering_v2_report.md` has been backfilled and is now available at `docs/private_dataset/scenario_filtering_v2_report.md`.

### Missing in Source
- reports/scenario_filtering_v2_report.md (v2 filtering report not generated yet): Source file not found

### Too Large for GitHub (>20 MB)
- all_scenario_candidates_v2.jsonl: 46.0 MB — NOT COPIED (>20MB)

### Intentionally Excluded (Policy)
- All public dataset raw images
- `/root/autodl-tmp/DataSets/PublicDataSets/` — entire directory
- Full unique pool JSONL
- Raw person candidate JSONL
- Copied manual review images
- Portable review package zips and HTML
- Symlink image directories
- Backup directories

## 3. New Documents Generated

- TECHNICAL_PIPELINE_SUMMARY.md
- CURRENT_RESEARCH_PROGRESS.md
- FILE_INDEX_CURRENT.md
- ENVIRONMENT_SNAPSHOT.md
- README_UPDATE_SUGGESTION.md

## 4. Scripts Found in Repository

- `scripts/private_dataset/audit_phase2a_quality.py`
- `scripts/private_dataset/audit_pre_scenario_filtering.py`
- `scripts/private_dataset/build_full_unique_image_pool.py`
- `scripts/private_dataset/build_image_level_pool.py`
- `scripts/private_dataset/build_light_manual_review_package.py`
- `scripts/private_dataset/build_person_candidate_pool.py`
- `scripts/private_dataset/build_portable_review_package_v2.py`
- `scripts/private_dataset/build_review_by_dataset_package.py`
- `scripts/private_dataset/build_v2_manual_review_by_dataset_package.py`
- `scripts/private_dataset/filter_scenario_subsets.py`
- `scripts/private_dataset/filter_scenario_subsets_v2.py`
- `scripts/private_dataset/fix_imsitu_missing_review_images.py`
- `scripts/private_dataset/merge_manifests.py`

## 5. Scripts Missing (Not Found)
- build_balanced_light_manual_review_package.py

## 6. Files Recommended for `git add`

```
# Core documentation
git add docs/private_dataset/TECHNICAL_PIPELINE_SUMMARY.md
git add docs/private_dataset/manual_review_v2_analysis_report.md
git add docs/private_dataset/manual_review_v2_progress_summary.md
git add docs/private_dataset/FILE_INDEX_CURRENT.md
git add docs/private_dataset/README_UPDATE_SUGGESTION.md
git add docs/private_dataset/GITHUB_ARCHIVE_PREPARATION_REPORT.md
git add docs/private_dataset/manual_review_by_dataset_v2_package_report.md
git add docs/private_dataset/scenario_filtering_v1_report.md

# Experiment logs & environment
git add docs/experiment_logs/CURRENT_RESEARCH_PROGRESS.md
git add docs/environment/ENVIRONMENT_SNAPSHOT.md

# Outputs (lightweight analysis results)
git add outputs/manual_review_v2/

# Scripts
git add scripts/private_dataset/

# Configs
git add configs/scenario_filter_templates.yaml
```

## 7. Files NOT Recommended for `git add`

- Any file > 20 MB (blocked by GitHub)
- Any file > 5 MB (review before committing)
- `docs/private_dataset/backups/` — backup files
- Any .jpg, .png image files
- Any .zip archives

## 8. Next Steps

1. Review all generated documentation for accuracy.
2. Run the suggested `git add` commands.
3. Commit with a descriptive message.
4. Push to remote if needed.
5. Proceed to cleaned scenario subset generation.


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
