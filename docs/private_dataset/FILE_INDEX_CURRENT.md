# File Index — Current State (Generated 2026-05-14T20:29:39)

## 1. GitHub Repository Key Files

### Documentation
| File | Purpose |
|------|---------|
| `docs/private_dataset/TECHNICAL_PIPELINE_SUMMARY.md` | Full technical pipeline documentation |
| `docs/private_dataset/manual_review_v2_analysis_report.md` | Manual review v2 analysis report |
| `docs/private_dataset/manual_review_v2_progress_summary.md` | Short progress summary for presentations |
| `docs/private_dataset/manual_review_by_dataset_v2_package_report.md` | V2 review package report |
| `docs/private_dataset/scenario_filtering_v1_report.md` | Scenario filtering v1 report |
| `docs/private_dataset/scenario_filtering_v2_report.md` | Scenario filtering v2 comprehensive report (backfilled) |
| `docs/private_dataset/FILE_INDEX_CURRENT.md` | This file |
| `docs/private_dataset/GITHUB_ARCHIVE_PREPARATION_REPORT.md` | Archive preparation report |
| `docs/private_dataset/README_UPDATE_SUGGESTION.md` | README update suggestions |
| `docs/experiment_logs/CURRENT_RESEARCH_PROGRESS.md` | Research progress log |
| `docs/environment/ENVIRONMENT_SNAPSHOT.md` | Environment snapshot |

### Configuration
| File | Purpose |
|------|---------|
| `configs/scenario_filter_templates.yaml` | Scenario filter definitions (terms, fields, weights) |

### Scripts
| File | Purpose |
|------|---------|
| `scripts/private_dataset/build_person_candidate_pool.py` | Extract person candidates from public datasets |
| `scripts/private_dataset/build_image_level_pool.py` | Build image-level records |
| `scripts/private_dataset/build_full_unique_image_pool.py` | Build deduplicated unique image pool |
| `scripts/private_dataset/merge_manifests.py` | Merge manifest files |
| `scripts/private_dataset/filter_scenario_subsets.py` | Scenario filtering v1 |
| `scripts/private_dataset/filter_scenario_subsets_v2.py` | Scenario filtering v2 |
| `scripts/private_dataset/build_review_by_dataset_package.py` | Build v1 manual review package |
| `scripts/private_dataset/build_v2_manual_review_by_dataset_package.py` | Build v2 manual review package |
| `scripts/private_dataset/build_portable_review_package_v2.py` | Build portable review package |
| `scripts/private_dataset/fix_imsitu_missing_review_images.py` | Fix imSitu missing images |
| `scripts/private_dataset/build_light_manual_review_package.py` | Build light review package |
| `scripts/private_dataset/audit_phase2a_quality.py` | Quality audit for phase 2a |
| `scripts/private_dataset/audit_pre_scenario_filtering.py` | Pre-scenario-filtering audit |

### Analysis Outputs
| File | Purpose |
|------|---------|
| `outputs/manual_review_v2/overall_manual_review_summary.csv/.json` | Overall review statistics |
| `outputs/manual_review_v2/scenario_keep_rate_summary.csv/.json` | Per-scenario keep rates |
| `outputs/manual_review_v2/dataset_keep_rate_summary.csv/.json` | Per-dataset keep rates |
| `outputs/manual_review_v2/scenario_dataset_usability_long.csv` | Scenario×dataset usability (long) |
| `outputs/manual_review_v2/scenario_dataset_usability_matrix.csv/.json` | Scenario×dataset usability (wide matrix) |
| `outputs/manual_review_v2/issue_type_summary.csv` | Global issue type distribution |
| `outputs/manual_review_v2/issue_type_by_scenario.csv` | Issue type by scenario |
| `outputs/manual_review_v2/issue_type_by_dataset.csv` | Issue type by dataset |
| `outputs/manual_review_v2/manual_notes_keywords_summary.csv` | Keywords in manual notes |
| `outputs/manual_review_v2/recommended_datasets_by_scenario.csv/.json` | Per-scenario dataset recommendations |
| `outputs/manual_review_v2/cleaned_subset_generation_strategy.md` | Cleaned subset strategy |
| `outputs/manual_review_v2/all_manual_review_by_dataset_v2_fixed.csv` | Fixed manual review records (300 rows) |
| `outputs/manual_review_v2/all_manual_review_by_dataset_v2_fixed_keep_yes.csv` | keep_yes subset (148 rows) |
| `outputs/manual_review_v2/all_manual_review_by_dataset_v2_fixed_keep_maybe.csv` | keep_maybe subset (6 rows) |

## 2. Private Dataset Key Files (NOT in GitHub)

| File | Size | Purpose |
|------|------|---------|
| `image_available_unique_images.jsonl` | Large | Full unique pool (533,955 images) |
| `manifests/scenario_subsets/v2/all_scenario_candidates_v2.jsonl` | 46 MB | Full v2 candidates (13,800 records) |
| `manifests/scenario_subsets/v2/manual_review_by_dataset/` | ~0.5 MB | Manual review records and review images |
| `images/symlinks/` | Large | Symlinks to public dataset images |
| `images/copied_selected/` | Large | Copied images for manual review |
| `review_packages/` | Large | Portable review HTML packages |

## 3. Files NOT Suitable for GitHub

- All public dataset raw images (COCO, Flickr, GQA, etc.)
- `image_available_unique_images.jsonl` (large)
- `all_scenario_candidates_v2.jsonl` (>20 MB)
- `raw_person_candidates.jsonl` (large)
- Any file > 20 MB
- Any image file (.jpg, .png)
- Portable review package zips
- Symlink directories
- Backup directories

## 4. What to Read When Generating Cleaned Subsets

Required inputs:
1. `configs/scenario_filter_templates.yaml` — filter definitions
2. `all_scenario_candidates_v2.jsonl` (from private dataset) — full v2 candidates
3. `outputs/manual_review_v2/recommended_datasets_by_scenario.csv` — which datasets to keep per scenario
4. `outputs/manual_review_v2/cleaned_subset_generation_strategy.md` — strategy document
