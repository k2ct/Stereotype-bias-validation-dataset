# Document Index — Project Repository

**Location**: `/root/Stereotype-bias-validation-dataset/docs/private_dataset/`

| # | Document | Purpose |
|---|----------|---------|
| 1 | [README.md](README.md) | Phase 1 overview: goals, sources, outputs, key statistics |
| 2 | [pipeline_overview.md](pipeline_overview.md) | Full data flow from PublicDataSets to unique pool with ASCII diagram |
| 3 | [file_index.md](file_index.md) | All manifest, report, config, and symlink files with paths and descriptions |
| 4 | [field_schema.md](field_schema.md) | Complete field definitions for image_available_unique_images.jsonl |
| 5 | [current_statistics.md](current_statistics.md) | All current statistics: pool sizes, dedup, per-dataset, annotation coverage |
| 6 | [scenario_filtering_plan.md](scenario_filtering_plan.md) | 12 recommended scenario types with filter fields and implementation notes |
| 7 | [manual_review_guidelines.md](manual_review_guidelines.md) | Review process, checklist, sensitive attribute handling, keep/reject criteria |

## Other Project Docs

| Document | Location | Purpose |
|----------|----------|---------|
| Public Datasets Inventory | `../public_datasets_inventory.md` | 14 public dataset inventory |
| Inventory Summary CSV | `../../outputs/public_datasets_inventory_summary.csv` | Machine-readable inventory |
| Inventory Summary JSON | `../../outputs/public_datasets_inventory_summary.json` | Machine-readable inventory |

## Private Dataset Docs

| Document | Location | Purpose |
|----------|----------|---------|
| README.md | `PrivateDataSets/.../v0/README.md` | Dataset overview |
| dataset_card.md | `PrivateDataSets/.../v0/dataset_card.md` | Formal dataset card |
| docs/file_index.md | `PrivateDataSets/.../v0/docs/file_index.md` | File index (private root paths) |
| docs/pool_usage_guide.md | `PrivateDataSets/.../v0/docs/pool_usage_guide.md` | How to filter and use the pool |
| docs/version_history.md | `PrivateDataSets/.../v0/docs/version_history.md` | Version tracking |

## Key Reports

| Report | Location | Content |
|--------|----------|---------|
| Full Pool Report | `PrivateDataSets/.../v0/reports/image_available_unique_pool_full_report.md` | Pool verification + field index |
| Processing Status | `PrivateDataSets/.../v0/reports/processing_status.md` | Per-dataset processing status |
| MIAP Incremental | `PrivateDataSets/.../v0/reports/openimages_miap_incremental_update_report.md` | MIAP addition details |
| GQA Incremental | `PrivateDataSets/.../v0/reports/gqa_incremental_update_report.md` | GQA addition details |
| Post-Merge QC | `PrivateDataSets/.../v0/reports/post_merge_quality_check.md` | Quality verification |
