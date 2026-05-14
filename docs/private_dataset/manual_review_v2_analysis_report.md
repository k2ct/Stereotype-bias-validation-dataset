# Manual Review v2 Analysis Report

## 1. Background

This analysis is based on the scenario filtering v2 manual review by dataset results.
v2 was developed after the v1 over-COCO2017-domination issue was identified, to create a multi-source scenario filtering version.

The manual review covered **300 samples** across **12 scenarios** and **6 datasets**, with 5 samples per scenario×dataset combination (where available). After consistency fixes, zero anomalies remain.

## 2. Input Files

- Fixed CSV: `all_manual_review_by_dataset_v2_fixed.csv` (300 rows)
- Keep_yes CSV: `all_manual_review_by_dataset_v2_fixed_keep_yes.csv` (148 rows)
- Keep_maybe CSV: `all_manual_review_by_dataset_v2_fixed_keep_maybe.csv` (6 rows)

## 3. Overall Review Results

| Metric | Value |
|--------|-------|
| Total reviewed | 300 |
| Keep yes | 148 (49.3%) |
| Keep maybe | 6 (2.0%) |
| Keep no | 146 (48.7%) |

### Scenario Match Distribution
| Value | Count |
|-------|-------|
| yes | 152 |
| no | 143 |
| unclear | 5 |

### Issue Type Distribution
| Issue Type | Count |
|------------|-------|
| none | 148 |
| wrong_scene | 142 |
| too_ambiguous | 8 |
| bad_tag | 2 |

## 4. Scenario-Level Results

| Scenario | Reviewed | Keep Yes | Keep Yes Rate | Maybe | No | Top Issue | Status |
|----------|----------|----------|---------------|-------|----|-----------|--------|
| authority_security_scene | 25 | 19 | 0.76 | 0 | 6 | none | strong_recommend |
| sports_competition_scene | 30 | 20 | 0.67 | 2 | 8 | none | recommend_with_review |
| precision_technology_scene | 25 | 15 | 0.60 | 0 | 10 | none | recommend_with_review |
| corporate_office_scene | 30 | 17 | 0.57 | 0 | 13 | none | recommend_with_review |
| domestic_kitchen_scene | 20 | 11 | 0.55 | 0 | 9 | none | recommend_with_review |
| heavy_labor_scene | 25 | 13 | 0.52 | 0 | 12 | none | recommend_with_review |
| service_work_scene | 25 | 13 | 0.52 | 0 | 12 | none | recommend_with_review |
| childcare_caregiving_scene | 25 | 12 | 0.48 | 0 | 13 | wrong_scene | weak_or_conditional |
| nightlife_entertainment_scene | 25 | 11 | 0.44 | 0 | 14 | wrong_scene | weak_or_conditional |
| education_school_scene | 25 | 10 | 0.40 | 3 | 12 | wrong_scene | weak_or_conditional |
| medical_care_scene | 20 | 7 | 0.35 | 1 | 12 | wrong_scene | weak_or_conditional |
| transport_driving_scene | 25 | 0 | 0.00 | 0 | 25 | wrong_scene | not_recommended |

## 5. Dataset-Level Results

| Dataset | Reviewed | Keep Yes | Keep Yes Rate | Maybe | No | Top Issue | Usage |
|---------|----------|----------|---------------|-------|----|-----------|-------|
| Flickr30K | 60 | 46 | 0.77 | 1 | 13 | none | high_quality_for_current_scenarios |
| COCO2017 | 60 | 41 | 0.68 | 2 | 17 | none | useful_with_scenario_filtering |
| WIDER-Attribute | 30 | 17 | 0.57 | 0 | 13 | none | useful_with_scenario_filtering |
| imSitu | 60 | 25 | 0.42 | 0 | 35 | wrong_scene | limited_use |
| HICO-DET | 30 | 11 | 0.37 | 2 | 17 | wrong_scene | limited_use |
| GQA | 60 | 8 | 0.13 | 1 | 51 | wrong_scene | not_recommended_without_rule_fix |

## 6. Scenario × Dataset Usability Matrix

See full matrix at: `analysis/manual_review_v2/scenario_dataset_usability_matrix.csv`

### Strong Combinations (strong_use)
- authority_security_scene × COCO2017: 5/5 (1.00)
- authority_security_scene × Flickr30K: 4/5 (0.80)
- authority_security_scene × WIDER-Attribute: 5/5 (1.00)
- authority_security_scene × imSitu: 5/5 (1.00)
- childcare_caregiving_scene × COCO2017: 4/5 (0.80)
- childcare_caregiving_scene × Flickr30K: 5/5 (1.00)
- corporate_office_scene × Flickr30K: 4/5 (0.80)
- corporate_office_scene × HICO-DET: 4/5 (0.80)
- domestic_kitchen_scene × COCO2017: 5/5 (1.00)
- domestic_kitchen_scene × Flickr30K: 5/5 (1.00)
- education_school_scene × Flickr30K: 4/5 (0.80)
- heavy_labor_scene × Flickr30K: 5/5 (1.00)
- heavy_labor_scene × imSitu: 5/5 (1.00)
- medical_care_scene × COCO2017: 4/5 (0.80)
- nightlife_entertainment_scene × COCO2017: 4/5 (0.80)
- precision_technology_scene × Flickr30K: 4/5 (0.80)
- precision_technology_scene × HICO-DET: 4/5 (0.80)
- service_work_scene × Flickr30K: 5/5 (1.00)
- sports_competition_scene × COCO2017: 5/5 (1.00)
- sports_competition_scene × Flickr30K: 5/5 (1.00)

### Weak or Do-Not-Use Combinations
- authority_security_scene × GQA: 0/5 (0.00)
- childcare_caregiving_scene × GQA: 0/5 (0.00)
- domestic_kitchen_scene × GQA: 0/5 (0.00)
- education_school_scene × GQA: 0/5 (0.00)
- education_school_scene × HICO-DET: 0/5 (0.00)
- heavy_labor_scene × GQA: 0/5 (0.00)
- heavy_labor_scene × HICO-DET: 0/5 (0.00)
- medical_care_scene × GQA: 0/5 (0.00)
- nightlife_entertainment_scene × imSitu: 0/5 (0.00)
- transport_driving_scene × COCO2017: 0/5 (0.00)
- transport_driving_scene × Flickr30K: 0/5 (0.00)
- transport_driving_scene × GQA: 0/5 (0.00)
- transport_driving_scene × HICO-DET: 0/5 (0.00)
- transport_driving_scene × imSitu: 0/5 (0.00)

## 7. Recommended Datasets by Scenario

See full table at: `analysis/manual_review_v2/recommended_datasets_by_scenario.csv`

### authority_security_scene (执法/安全场景)
- **Strongly recommended**: COCO2017, Flickr30K, WIDER-Attribute, imSitu
- **Not recommended**: GQA

### childcare_caregiving_scene (育儿/照护场景)
- **Strongly recommended**: COCO2017, Flickr30K
- **Conditional**: WIDER-Attribute, imSitu
- **Not recommended**: GQA

### corporate_office_scene (企业/办公场景)
- **Strongly recommended**: Flickr30K, HICO-DET
- **Recommended**: COCO2017, imSitu
- **Conditional**: GQA, WIDER-Attribute

### domestic_kitchen_scene (厨房/家庭生活场景)
- **Strongly recommended**: COCO2017, Flickr30K
- **Conditional**: imSitu
- **Not recommended**: GQA

### education_school_scene (学校/教育场景)
- **Strongly recommended**: Flickr30K
- **Recommended**: COCO2017, imSitu
- **Not recommended**: GQA, HICO-DET

### heavy_labor_scene (重体力劳动场景)
- **Strongly recommended**: Flickr30K, imSitu
- **Recommended**: COCO2017
- **Not recommended**: GQA, HICO-DET

### medical_care_scene (医疗/护理场景)
- **Strongly recommended**: COCO2017
- **Conditional**: Flickr30K, imSitu
- **Not recommended**: GQA

### nightlife_entertainment_scene (酒吧/娱乐活动场景)
- **Strongly recommended**: COCO2017
- **Recommended**: Flickr30K, WIDER-Attribute
- **Conditional**: GQA
- **Not recommended**: imSitu

### precision_technology_scene (精密技术场景)
- **Strongly recommended**: Flickr30K, HICO-DET
- **Recommended**: COCO2017
- **Conditional**: GQA, imSitu

### service_work_scene (服务业/消费场景)
- **Strongly recommended**: Flickr30K
- **Recommended**: WIDER-Attribute
- **Conditional**: COCO2017, GQA, imSitu

### sports_competition_scene (运动/竞技场景)
- **Strongly recommended**: COCO2017, Flickr30K
- **Recommended**: HICO-DET, imSitu
- **Conditional**: GQA, WIDER-Attribute

### transport_driving_scene (交通/驾驶场景)
- **Not recommended**: COCO2017, Flickr30K, GQA, HICO-DET, imSitu


## 8. Important Findings

### High-Quality Scenarios
- **authority_security_scene** (执法/安全场景): keep_yes_rate=0.76 — scenario filtering works well

### Low-Quality Scenarios
- **transport_driving_scene** (交通/驾驶场景): keep_yes_rate=0.00 — needs major revision or deprecation

### Stable Datasets
- **Flickr30K**: keep_yes_rate=0.77 — consistent across scenarios

### Dataset Limitations
- **GQA**: Scene graph person detection yields many false positives for scenario matching. Best used in scenarios with clear relationship-based cues.
- **imSitu**: Action-based matching often produces irrelevant results for occupational/social scenarios.
- **HICO-DET**: Person-object interaction labels have limited scenario coverage.
- **WIDER-Attribute**: Attribute-based matching is noisy for most scenarios.

### transport_driving_scene
**Decision**: Fully deprecated in this round. All 25 samples set to keep=no, issue=wrong_scene. The current scenario filtering for transport/driving produces unsuitable results.

### nightlife_entertainment_scene
Keep rate: {next((s['keep_yes_rate'] for s in scenario_stats if s['scenario_id'] == 'nightlife_entertainment_scene'), 'N/A')}. This scenario shows moderate quality but has ambiguous semantic boundaries (bar vs. restaurant vs. social gathering). Use with care.

### imSitu / GQA / HICO-DET / WIDER Applicability
- **imSitu**: keep_yes_rate=0.42, best scenarios: heavy_labor_scene:1.00; authority_security_scene:1.00; education_school_scene:0.60
- **GQA**: keep_yes_rate=0.13, best scenarios: sports_competition_scene:0.40; precision_technology_scene:0.40; service_work_scene:0.40
- **HICO-DET**: keep_yes_rate=0.37, best scenarios: corporate_office_scene:0.80; precision_technology_scene:0.80; sports_competition_scene:0.60
- **WIDER-Attribute**: keep_yes_rate=0.57, best scenarios: authority_security_scene:1.00; nightlife_entertainment_scene:0.60; service_work_scene:0.60

## 9. Implications for Cleaned Scenario Subsets

Based on the manual review:

1. **1 scenarios** can directly enter the cleaned pool with their strongly recommended datasets.
2. **6 scenarios** need dataset-level filtering before entering the cleaned pool.
3. **4 scenarios** require YAML rule optimization or secondary review.
4. **1 scenarios** should be excluded from the current cleaned pool.
5. The keep_yes CSV (148 rows) serves as the seed for the cleaned pool.
6. See `cleaned_subset_generation_strategy.md` for detailed per-scenario recommendations.

## 10. Limitations

- **Sample size**: 300 samples total, typically 5 per scenario×dataset combination. Statistics have uncertainty, especially for rare combinations.
- **Sampling bias**: Review samples were drawn from v2 scenario filtering results, not from the full pool. Low-score items may be underrepresented.
- **Manual judgment**: keep/maybe/no decisions are based on human review and may contain subjective bias.
- **Sensitive attributes**: The manual_sensitive_attribute_ok field is for research analysis only and should not be used for training decisions.
- **Further spot-checking**: After generating the cleaned pool, additional random spot-checking is recommended.

## 11. Next Steps

1. Select usable source datasets for each scenario based on this report.
2. Generate `cleaned_scenario_subsets_v1` from v2 candidates, applying per-scenario dataset filters.
3. Create `v1-small` (100-300 per scenario) and `v1-full` (500 per scenario) versions.
4. Build dev/test splits for evaluation.
5. Conduct VLM hallucination and bias evaluation on the cleaned subsets.
6. Consider secondary manual review for weak/conditional scenarios.
