# Scenario Filtering v2 Report — Backfill Documentation

**Generated**: 2026-05-14T20:42:02

## 1. Why This Report Was Backfilled

The `scenario_filtering_v2_report.md` was identified as missing during the GitHub archive preparation (2026-05-14). While the v2 filtering pipeline had been executed and its outputs were available, a formal report documenting the filtering methodology, output statistics, and v1-vs-v2 comparison had not been generated at the time.

This backfill rectifies that gap by generating the report from the existing v2 outputs and manual review analysis data — **without re-running any pipeline steps**.

## 2. Inputs Used

| Input | Status |
|-------|--------|
| `manifests/scenario_subsets/v2/all_scenario_candidates_v2.csv` | Read — extracted per-scenario and per-dataset statistics |
| `manifests/scenario_subsets/v1/all_scenario_candidates_v1.csv` | Read — extracted v1 comparison data |
| `configs/scenario_filter_templates.yaml` | Read — documented matching methodology |
| `analysis/manual_review_v2/scenario_keep_rate_summary.json` | Read — incorporated review findings |
| `analysis/manual_review_v2/dataset_keep_rate_summary.json` | Read — incorporated dataset quality data |
| `analysis/manual_review_v2/recommended_datasets_by_scenario.json` | Read — incorporated recommendations |
| `reports/manual_review_v2_analysis_report.md` | Referenced — cross-linked findings |

## 3. Files Generated

| File | Path | Size |
|------|------|------|
| V2 filtering report (private) | `reports/scenario_filtering_v2_report.md` | 20246 bytes |
| V2 filtering report (GitHub) | `docs/private_dataset/scenario_filtering_v2_report.md` | 20246 bytes |

## 4. Files Updated

| File | Update |
|------|--------|
| `docs/private_dataset/FILE_INDEX_CURRENT.md` | Added v2 report entry to documentation table |
| `docs/private_dataset/GITHUB_ARCHIVE_PREPARATION_REPORT.md` | Noted v2 report is now available |
| `docs/private_dataset/TECHNICAL_PIPELINE_SUMMARY.md` | Added v2 report to important files section |

## 5. Can This Be `git add`-ed?

Yes. The report is **20246 bytes** (well under 5MB). Suggested commands:

```
git add docs/private_dataset/scenario_filtering_v2_report.md
git add docs/private_dataset/FILE_INDEX_CURRENT.md
git add docs/private_dataset/GITHUB_ARCHIVE_PREPARATION_REPORT.md
git add docs/private_dataset/TECHNICAL_PIPELINE_SUMMARY.md
```

## 6. Next Steps

1. Review the backfilled report for accuracy against your knowledge of the v2 pipeline.
2. Run the suggested `git add` commands.
3. Commit with message: "Backfill scenario_filtering_v2_report.md with v2 statistics and v1-vs-v2 comparison".
4. Proceed to cleaned scenario subset generation.
