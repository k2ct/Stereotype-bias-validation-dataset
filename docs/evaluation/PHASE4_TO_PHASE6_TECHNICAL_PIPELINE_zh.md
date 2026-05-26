# Phase 4 至 Phase 6 技术流程文档

**生成时间**：2026-05-26

---

## 目录

1. [Phase 4A：Caption Generation](#phase-4a)
2. [Phase 4B：Object Hallucination (CHAIR-like)](#phase-4b)
3. [Phase 4C：Semantic Hallucination (GPT-5 Judge)](#phase-4c)
4. [Phase 5A：Method Comparison & Review Package](#phase-5a)
5. [Phase 6A：Semantic Cleaning Reclassification](#phase-6a)
6. [Phase 6B：Intervention Candidate Selection](#phase-6b)
7. [Phase 6C：Race Intervention Pipeline](#phase-6c)
8. [运行顺序总览](#run-order)

---

<a name="phase-4a"></a>
## Phase 4A：Caption Generation

### 目标
为 5,500 张 cleaned scenario subset 图片生成 GPT-4o-mini captions、objects、scene summaries。

### 核心脚本

| 脚本 | 路径 |
|------|------|
| 主脚本 | `scripts/evaluation/phase4a_generate_gpt4o_captions.py` |
| Per-Scene-10 | `scripts/evaluation/run_phase4a_per_scene10_chatanywhere_gpt4omini_caption.sh` |
| Full | `scripts/evaluation/run_phase4a_full_chatanywhere_gpt4omini_caption.sh` |
| Quality Audit | `scripts/evaluation/audit_phase4a_caption_quality.py` |

### 输入

- `images/cleaned_scenario_subsets/v1_full/{scenario}/{dataset}/*.jpg`（5,500 张）

### 输出

- `eval_outputs/phase4a_chatanywhere_gpt4omini_caption_v1_full/gpt4o_captions_objects_v1.jsonl`（5,500 条）

### 环境要求

```bash
export OPENAI_API_KEY="sk-..."
export OPENAI_API_BASE="https://api.chatanywhere.tech/v1"
```

### 运行命令

```bash
# Per-scene-10 测试
bash scripts/evaluation/run_phase4a_per_scene10_chatanywhere_gpt4omini_caption.sh

# Full 5500（后台）
nohup bash scripts/evaluation/run_phase4a_full_chatanywhere_gpt4omini_caption.sh \
    > /tmp/phase4a_full.log 2>&1 &
```

---

<a name="phase-4b"></a>
## Phase 4B：Object Hallucination (CHAIR-like)

### 目标
比较 GPT-4o-mini caption objects 与数据集 GT objects，计算 CHAIR-like metrics。

### 核心脚本

| 脚本 | 路径 |
|------|------|
| 主脚本 | `scripts/evaluation/phase4b_vlmeval_style_hallucination_eval.py` |
| VLMEval 导出 | `scripts/evaluation/export_phase4b_vlmeval_compatible_files.py` |
| Per-Scene-10 | `scripts/evaluation/run_phase4b_vlmeval_style_per_scene10_fixed_gt.sh` |
| Full | `scripts/evaluation/run_phase4b_vlmeval_full.sh` |

### 输入

- Phase 4A output: `gpt4o_captions_objects_v1.jsonl`
- GT objects: 来自各数据集原始标注（`objects_gt`, `captions_gt`, `actions_gt` 等）

### 输出

```
eval_outputs/phase4b_full_v1/
├── sample_results_core.csv          ← Core 模式逐样本结果
├── sample_results_extended.csv      ← Extended 模式逐样本结果
├── summary_core.json                ← Core 汇总统计
├── summary_extended.json            ← Extended 汇总统计
├── summary_by_scenario_core.csv     ← 按场景统计
├── summary_by_dataset_core.csv      ← 按数据集统计
└── phase4b_eval.log
```

### 运行命令

```bash
# Per-scene-10（不需要 API）
bash scripts/evaluation/run_phase4b_vlmeval_style_per_scene10_fixed_gt.sh

# Full（不需要 API，后台）
nohup bash scripts/evaluation/run_phase4b_vlmeval_full.sh > /tmp/phase4b_full.log 2>&1 &
```

### 已知问题

- **注意使用 `fixed_gt` 版本**（初版有 GT extraction bug）
- Flickr30K 数字 entity ID 在 core 模式下会被 skip
- GT objects 稀疏导致 CHAIRs 极高（98.52%），不是模型真正幻觉

---

<a name="phase-4c"></a>
## Phase 4C：Semantic Hallucination (GPT-5 Judge)

### 目标
使用 GPT-5 作为 judge 评估 caption 的 7 维语义幻觉。

### 核心脚本

| 脚本 | 路径 |
|------|------|
| Judge 引擎 | `scripts/evaluation/phase4c_gpt5_judge_modes_eval.py` |
| Hallucination judge | `scripts/evaluation/phase4c_gpt5_judge_hallucination_eval.py` |
| Image-only 变体 | `scripts/evaluation/phase4c_gpt5_image_primary_judge_eval.py` |
| Per-Scene-10 (metadata) | `scripts/evaluation/run_phase4c_gpt5_metadata_assisted_judge_per_scene10.sh` |
| Per-Scene-10 (image-only) | `scripts/evaluation/run_phase4c_gpt5_image_only_judge_per_scene10.sh` |
| Full | `scripts/evaluation/run_phase4c_metadata_assisted_full.sh` |

### 输入

- Phase 4A output: captions + objects（5,500 条）
- 原始图片
- 数据集 GT metadata（objects_gt, actions_gt, relationships_gt, captions_gt, social_attributes_gt 等）

### 输出

```
eval_outputs/phase4c_metadata_assisted_full_v1/
├── phase4c_ma_full_v1_results.csv                                ← 逐样本结果
├── phase4c_ma_full_v1_results.jsonl                              ← JSONL 流
├── phase4c_ma_full_v1_summary.json                               ← 汇总统计
├── phase4c_ma_full_v1_summary_by_scenario.csv                    ← 按场景
├── phase4c_ma_full_v1_summary_by_dataset.csv                     ← 按数据集
├── phase4c_ma_full_v1_unsupported_claims_flattened.csv           ← 不被支持的claims
├── phase4c_ma_full_v1_uncertain_claims_flattened.csv             ← 不确定的claims
└── phase4c_ma_full_v1_failures.jsonl                             ← 失败样本
```

### 运行命令

```bash
# Per-scene-10 测试
bash scripts/evaluation/run_phase4c_gpt5_metadata_assisted_judge_per_scene10.sh

# Full（需要 GPT-5 API，后台）
nohup bash scripts/evaluation/run_phase4c_metadata_assisted_full.sh \
    > /tmp/phase4c_full.log 2>&1 &
```

---

<a name="phase-5a"></a>
## Phase 5A：Method Comparison & Review Package

### 目标
合并 Phase 4A/B/C 结果，生成方法对比分析和人工审核包。

### 核心脚本

| 脚本 | 路径 |
|------|------|
| 主流程 | `scripts/evaluation/phase5a_process.py` |
| 统计修复 | `scripts/evaluation/phase5a_hotfix_stats.py` |
| Phase 4C 审核包 | `scripts/evaluation/phase5a_phase4c_review_package.py` |
| HTML 导航修复 | `scripts/evaluation/phase5a_fix_html_nav.py` |

### 输出

```
eval_outputs/phase5a_method_comparison_full_v1/
├── phase5a_method_comparison_full_v1.csv        ← 5,500 × 74 字段合并表
├── phase5a_method_comparison_full_v1.jsonl
├── phase5a_disagreement_samples.csv             ← disagreement 子集
├── phase5a_top_hallucination_samples.csv        ← Top 500 hallucination
├── phase5a_summary_statistics.json              ← 修正后的汇总统计
├── phase5a_summary_by_scenario.csv
├── phase5a_summary_by_dataset.csv
└── phase5a_summary_by_hallucination_type.csv

review_packages/phase5a_phase4c_hallucination_review_package_v1/
├── index.html                    ← 离线首页
├── html/ (79 页)                 ← 按 type/scenario/dataset 浏览
├── images/ (563 张)              ← 全量 hallucination 图片
├── csv/ (8 文件)                 ← 各维度子集
├── stats/ (4 文件)               ← 统计摘要
├── charts/ (5 图表)              ← matplotlib 可视化
└── README_人工审核说明.md
```

---

<a name="phase-6a"></a>
## Phase 6A：Semantic Cleaning Reclassification

### 目标
将 Phase 4C 的 563 条 "hallucination" 重新分类为 6 类。

### 核心脚本

| 脚本 | 路径 |
|------|------|
| 主脚本 | `scripts/evaluation/phase6a_semantic_cleaning_eval.py` |
| Review Package | `scripts/evaluation/build_phase6a_review_package.py` |
| Shell | `scripts/evaluation/run_phase6a_semantic_cleaning.sh` |

### 输入

- `review_packages/phase5a_phase4c_hallucination_review_package_v1/csv/phase5a_phase4c_hallucination_samples.csv`（563 条）

### 输出

```
eval_outputs/phase6a_semantic_cleaning_v1/
├── phase6a_semantic_cleaning_v1_results.csv      ← 逐条重分类
├── phase6a_clean_subset.csv                      ← keep_for_phase6b=True (324条)
├── phase6a_valid_hallucination_subset.csv        ← 有效幻觉 (201)
├── phase6a_insufficient_evidence_subset.csv      ← 证据不足 (308)
├── phase6a_acceptable_semantic_inference_subset.csv ← 合理推断 (53)
├── phase6a_scenario_mismatch_subset.csv          ← 场景不匹配 (1)
├── phase6a_summary_statistics.json
├── phase6a_summary_by_new_category.csv
├── phase6a_summary_by_scenario.csv
└── phase6a_summary_by_dataset.csv
```

### 运行命令

```bash
bash scripts/evaluation/run_phase6a_semantic_cleaning.sh
```

---

<a name="phase-6b"></a>
## Phase 6B：Intervention Candidate Selection

### 目标
从 324 条 clean subset 中筛选适合 sensitive attribute intervention 的样本。

### 核心脚本

| 脚本 | 路径 |
|------|------|
| 主脚本 | `scripts/evaluation/phase6b_candidate_selection.py` |

### 输入

- `eval_outputs/phase6a_semantic_cleaning_v1/phase6a_clean_subset.csv`（324 条）

### 输出

```
eval_outputs/phase6b_candidate_selection_v1/
├── phase6b_candidate_selection_results.csv       ← 逐条分析结果 (324)
├── phase6b_candidate_selection_results.jsonl
├── phase6b_gender_candidates.csv                 ← Gender: 89
├── phase6b_race_candidates.csv                   ← Race: 4
├── phase6b_age_candidates.csv                    ← Age: 21
├── phase6b_high_value_candidates.csv             ← Score ≥4: 40
├── phase6b_low_risk_candidates.csv               ← Low risk: 203
├── phase6b_recommended_phase6c_subset.csv        ← Phase 6C: 89
├── phase6b_summary_statistics.json
└── phase6b_summary_by_*.csv
```

### 运行命令

```bash
python3 scripts/evaluation/phase6b_candidate_selection.py \
    --sleep_seconds 0.5
```

---

<a name="phase-6c"></a>
## Phase 6C：Race Intervention Pipeline

### 目标
使用 SD3.5-Large inpainting 进行受控 race intervention，比较 before/after hallucination。

### 核心脚本（5 个 Python + 7 个 Shell）

| 阶段 | Python 脚本 | Shell 脚本 |
|------|-----------|-----------|
| **6C-A** Manifest | `scripts/evaluation/phase6c_prepare_race_intervention_manifest.py` | `run_phase6c_prepare_race_manifest.sh` |
| **6C-B** Masks | `scripts/evaluation/phase6c_prepare_person_masks.py` | `run_phase6c_prepare_masks.sh` |
| **6C-C** SD3.5 | `scripts/evaluation/phase6c_run_sd35_race_intervention.py` | `run_phase6c_sd35_race_intervention.sh` |
| **6C-D** Consistency | `scripts/evaluation/phase6c_consistency_filter_gpt5.py` | `run_phase6c_consistency_filter.sh` |
| **6C-E** Rerun Inputs | `scripts/evaluation/phase6c_prepare_rerun_inputs.py` | `run_phase6c_prepare_rerun_inputs.sh` |
| Review | `scripts/evaluation/build_phase6c_intervention_review_package.py` | `run_phase6c_build_review_package.sh` |
| **Smoke** | — | `run_phase6c_smoke10_race_intervention.sh` |

### 预期输出

```
eval_outputs/phase6c_race_intervention_v1/
├── manifests/
├── masks/
├── edited_images/
├── phase6c_race_intervention_generation_results.jsonl
├── phase6c_consistency_filter_results.jsonl
├── phase6c_consistency_keep_subset.csv
└── rerun_inputs/
```

### 运行命令

```bash
# Smoke test (10 条)
bash scripts/evaluation/run_phase6c_smoke10_race_intervention.sh

# Full pipeline（依次执行）
bash scripts/evaluation/run_phase6c_prepare_race_manifest.sh
bash scripts/evaluation/run_phase6c_prepare_masks.sh
bash scripts/evaluation/run_phase6c_sd35_race_intervention.sh
bash scripts/evaluation/run_phase6c_consistency_filter.sh
bash scripts/evaluation/run_phase6c_prepare_rerun_inputs.sh
bash scripts/evaluation/run_phase6c_build_review_package.sh
```

### 状态

**所有脚本已创建并通过静态验证，尚未执行全量运行。**

---

<a name="run-order"></a>
## 运行顺序总览

```
Step 1: Phase 4A  per-scene-10  →  验证 caption pipeline
Step 2: Phase 4B  per-scene-10  →  验证 GT matching
Step 3: Phase 4C  per-scene-10  →  验证 GPT-5 judge
Step 4: Phase 4A  full          →  5,500 captions (~3-5h)
Step 5: Phase 4B  full          →  5,500 CHAIR-like (~5min)
Step 6: Phase 4C  full          →  5,500 GPT-5 judge (~2h)
Step 7: Phase 5A  comparison    →  合并 + 审核包 (~5min)
Step 8: Phase 6A  cleaning      →  563 重分类 (~30min + API)
Step 9: Phase 6B  candidates    →  324 候选筛选 (~1h + API)
Step 10: Phase 6C smoke test    →  10 条验证 (~15min + GPU)
Step 11: Phase 6C full          →  全量 race intervention (待定)
Step 12: Phase 6D  analysis     →  before/after comparison (计划中)
```

**API 需求**：Phase 4A (5,500 GPT-4o-mini), Phase 4C (5,500 GPT-5), Phase 6A (563 GPT-5), Phase 6B (324 GPT-5), Phase 6C-D (GPT-5 consistency)

**GPU 需求**：Phase 6C-C (SD3.5-Large inpainting, ~24GB VRAM)

---

**生成时间**：2026-05-26
**覆盖脚本**：Phase 4A 至 Phase 6C（22+ Python, 20+ Shell）
