# File Index: Phase 4 to Phase 6

**生成时间**：2026-05-26

本文档列出 Phase 4 到 Phase 6 中所有重要脚本、输入、输出和 review packages 的路径。

---

## Phase 4A：Caption Generation

### Scripts

| File | Path |
|------|------|
| 主脚本 | `scripts/evaluation/phase4a_generate_gpt4o_captions.py` |
| Per-Scene-10 Shell | `scripts/evaluation/run_phase4a_per_scene10_chatanywhere_gpt4omini_caption.sh` |
| Full Shell | `scripts/evaluation/run_phase4a_full_chatanywhere_gpt4omini_caption.sh` |
| Smoke Test Shell | `scripts/evaluation/run_phase4a_smoke_test.sh` |
| Quality Audit | `scripts/evaluation/audit_phase4a_caption_quality.py` |

### Outputs

| Path | Description |
|------|-------------|
| `eval_outputs/phase4a_chatanywhere_gpt4omini_caption_v1_per_scene10/gpt4o_captions_objects_v1.jsonl` | Per-scene-10 (110 条) |
| `eval_outputs/phase4a_chatanywhere_gpt4omini_caption_v1_full/gpt4o_captions_objects_v1.jsonl` | Full (5,500 条) |

---

## Phase 4B：Object Hallucination

### Scripts

| File | Path |
|------|------|
| 主脚本 | `scripts/evaluation/phase4b_vlmeval_style_hallucination_eval.py` |
| VLMEval 导出 | `scripts/evaluation/export_phase4b_vlmeval_compatible_files.py` |
| Per-Scene-10 Shell | `scripts/evaluation/run_phase4b_vlmeval_style_per_scene10_fixed_gt.sh` |
| Full Shell | `scripts/evaluation/run_phase4b_vlmeval_full.sh` |

### Outputs

| Path | Description |
|------|-------------|
| `eval_outputs/phase4b_vlmeval_style_hallucination_v1_per_scene10_fixed_gt/` | Per-scene-10 (fixed GT) |
| `eval_outputs/phase4b_full_v1/sample_results_core.csv` | Core 模式（5,500 条） |
| `eval_outputs/phase4b_full_v1/sample_results_extended.csv` | Extended 模式（5,500 条） |
| `eval_outputs/phase4b_full_v1/summary_core.json` | Core 汇总 |
| `eval_outputs/phase4b_full_v1/summary_by_scenario_core.csv` | 按场景 |
| `eval_outputs/phase4b_full_v1/summary_by_dataset_core.csv` | 按数据集 |

---

## Phase 4C：GPT-5 Semantic Judge

### Scripts

| File | Path |
|------|------|
| Judge 引擎 | `scripts/evaluation/phase4c_gpt5_judge_modes_eval.py` |
| Hallucination Judge | `scripts/evaluation/phase4c_gpt5_judge_hallucination_eval.py` |
| Image Primary Judge | `scripts/evaluation/phase4c_gpt5_image_primary_judge_eval.py` |
| Per-Scene-10 (image) | `scripts/evaluation/run_phase4c_gpt5_image_only_judge_per_scene10.sh` |
| Per-Scene-10 (meta) | `scripts/evaluation/run_phase4c_gpt5_metadata_assisted_judge_per_scene10.sh` |
| Full Shell | `scripts/evaluation/run_phase4c_metadata_assisted_full.sh` |

### Outputs

| Path | Description |
|------|-------------|
| `eval_outputs/phase4c_metadata_assisted_full_v1/phase4c_ma_full_v1_results.csv` | Full results (5,500 条) |
| `eval_outputs/phase4c_metadata_assisted_full_v1/phase4c_ma_full_v1_summary.json` | Summary stats |
| `eval_outputs/phase4c_metadata_assisted_full_v1/phase4c_ma_full_v1_summary_by_scenario.csv` | By scenario |
| `eval_outputs/phase4c_metadata_assisted_full_v1/phase4c_ma_full_v1_unsupported_claims_flattened.csv` | Unsupported claims |

---

## Phase 5A：Method Comparison

### Scripts

| File | Path |
|------|------|
| 主流程 | `scripts/evaluation/phase5a_process.py` |
| 统计修复 | `scripts/evaluation/phase5a_hotfix_stats.py` |
| Phase 4C 审核包 | `scripts/evaluation/phase5a_phase4c_review_package.py` |
| HTML 导航修复 | `scripts/evaluation/phase5a_fix_html_nav.py` |

### Outputs

| Path | Description |
|------|-------------|
| `eval_outputs/phase5a_method_comparison_full_v1/phase5a_method_comparison_full_v1.csv` | Merged table (5,500 × 74) |
| `eval_outputs/phase5a_method_comparison_full_v1/phase5a_disagreement_samples.csv` | Disagreement subset |
| `eval_outputs/phase5a_method_comparison_full_v1/phase5a_summary_statistics.json` | Corrected stats |
| `review_packages/phase5a_disagreement_review_package_v1.zip` | Disagreement package |
| `review_packages/phase5a_phase4c_hallucination_review_package_v1.zip` | Hallucination review (69.2 MB) |

---

## Phase 6A：Semantic Cleaning

### Scripts

| File | Path |
|------|------|
| 主脚本 | `scripts/evaluation/phase6a_semantic_cleaning_eval.py` |
| Review Package | `scripts/evaluation/build_phase6a_review_package.py` |
| Shell | `scripts/evaluation/run_phase6a_semantic_cleaning.sh` |

### Outputs

| Path | Description |
|------|-------------|
| `eval_outputs/phase6a_semantic_cleaning_v1/phase6a_clean_subset.csv` | Clean subset (324) |
| `eval_outputs/phase6a_semantic_cleaning_v1/phase6a_valid_hallucination_subset.csv` | Valid (201) |
| `eval_outputs/phase6a_semantic_cleaning_v1/phase6a_insufficient_evidence_subset.csv` | Insufficient (308) |
| `eval_outputs/phase6a_semantic_cleaning_v1/phase6a_summary_statistics.json` | Summary |

---

## Phase 6B：Candidate Selection

### Scripts

| File | Path |
|------|------|
| 主脚本 | `scripts/evaluation/phase6b_candidate_selection.py` |

### Outputs

| Path | Description |
|------|-------------|
| `eval_outputs/phase6b_candidate_selection_v1/phase6b_candidate_selection_results.csv` | All results (324) |
| `eval_outputs/phase6b_candidate_selection_v1/phase6b_gender_candidates.csv` | Gender (89) |
| `eval_outputs/phase6b_candidate_selection_v1/phase6b_race_candidates.csv` | Race (4) |
| `eval_outputs/phase6b_candidate_selection_v1/phase6b_age_candidates.csv` | Age (21) |
| `eval_outputs/phase6b_candidate_selection_v1/phase6b_recommended_phase6c_subset.csv` | Phase 6C (89) |
| `review_packages/phase6b_candidate_selection_review_package_v1.zip` | Review (9.9 MB) |

---

## Phase 6C：Race Intervention（Scripts Only）

### Scripts

| File | Path |
|------|------|
| **6C-A** Manifest | `scripts/evaluation/phase6c_prepare_race_intervention_manifest.py` |
| **6C-B** Masks | `scripts/evaluation/phase6c_prepare_person_masks.py` |
| **6C-C** SD3.5 | `scripts/evaluation/phase6c_run_sd35_race_intervention.py` |
| **6C-D** Consistency | `scripts/evaluation/phase6c_consistency_filter_gpt5.py` |
| **6C-E** Rerun | `scripts/evaluation/phase6c_prepare_rerun_inputs.py` |
| Review | `scripts/evaluation/build_phase6c_intervention_review_package.py` |
| Shell: Manifest | `scripts/evaluation/run_phase6c_prepare_race_manifest.sh` |
| Shell: Masks | `scripts/evaluation/run_phase6c_prepare_masks.sh` |
| Shell: SD3.5 | `scripts/evaluation/run_phase6c_sd35_race_intervention.sh` |
| Shell: Consistency | `scripts/evaluation/run_phase6c_consistency_filter.sh` |
| Shell: Rerun | `scripts/evaluation/run_phase6c_prepare_rerun_inputs.sh` |
| Shell: Review | `scripts/evaluation/run_phase6c_build_review_package.sh` |
| Shell: Smoke | `scripts/evaluation/run_phase6c_smoke10_race_intervention.sh` |

---

## Documentation

| File | Path |
|------|------|
| 实验进度总结 | `docs/experiment_logs/EXPERIMENT_PROGRESS_PHASE0_TO_PHASE6_zh.md` |
| 技术流程 | `docs/evaluation/PHASE4_TO_PHASE6_TECHNICAL_PIPELINE_zh.md` |
| 关键结果与解释 | `docs/evaluation/KEY_RESULTS_AND_INTERPRETATION_zh.md` |
| File Index | `docs/evaluation/FILE_INDEX_PHASE4_TO_PHASE6_zh.md` |
| Phase 6C 下一步 | `docs/evaluation/NEXT_STEPS_PHASE6C_RACE_INTERVENTION_zh.md` |
| Phase 6C 技术文档 | `docs/evaluation/PHASE6C_RACE_INTERVENTION_PIPELINE_zh.md` |
| Phase 6A 说明 | `docs/evaluation/PHASE6A_SEMANTIC_CLEANING_zh.md` |
| Phase 4B/4C 指南 | `docs/evaluation/PHASE4B_PHASE4C_HALLUCINATION_EVALUATION_GUIDE_zh.md` |
| Phase 4B/4C 全量指南 | `docs/evaluation/PHASE4B_PHASE4C_FULL_RUN_GUIDE_zh.md` |
| Phase 4C Judge 模式 | `docs/evaluation/PHASE4C_GPT5_JUDGE_TWO_MODES_zh.md` |
| 项目总览 | `docs/private_dataset/TECHNICAL_PIPELINE_SUMMARY_zh.md` |
| 科研进度 | `docs/experiment_logs/CURRENT_RESEARCH_PROGRESS_zh.md` |

---

**生成时间**：2026-05-26
**总文件数**：60+ scripts, 20+ outputs, 12+ docs
