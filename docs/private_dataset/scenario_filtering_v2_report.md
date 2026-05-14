# Scenario Filtering v2 Report

**Generated**: 2026-05-14T20:42:02
**Status**: Backfilled — this report documents the completed scenario filtering v2 pipeline after the fact.

## 1. Background

This report documents the **Scenario Filtering v2** pipeline, which was developed as a direct response to the critical flaw discovered in v1: **COCO2017 over-domination**.

v1 produced 13,800 scenario candidates — but **100% came from COCO2017**. The root cause was that COCO's object-centric caption vocabulary matched generic scenario keywords so prolifically that it drowned out all other datasets. This made the dataset useless for studying cross-dataset generalization or dataset-specific biases.

v2 was designed to fix this by introducing **multi-field matching**, **dataset-specific matching strategies**, **strong match requirements**, **generic object filtering**, **COCO ratio control**, and **source diversity constraints**.

## 2. Input Files

| File | Purpose |
|------|---------|
| `image_available_unique_images.jsonl` | Full unique pool (533,955 images, 9 datasets) |
| `configs/scenario_filter_templates.yaml` | Scenario filter definitions (terms, fields, weights) |
| `manifests/scenario_subsets/v2/all_scenario_candidates_v2.csv` | V2 filtered candidates (this report's subject) |
| `manifests/scenario_subsets/v2/all_scenario_candidates_v2.jsonl` | V2 candidates in JSONL format |
| `analysis/manual_review_v2/scenario_keep_rate_summary.csv` | Manual review per-scenario results |
| `analysis/manual_review_v2/dataset_keep_rate_summary.csv` | Manual review per-dataset results |
| `analysis/manual_review_v2/recommended_datasets_by_scenario.csv` | Per-scenario dataset recommendations |

## 3. Scenario Taxonomy

The v2 filtering covers 12 social/occupational scenarios:

| # | Scenario ID | Chinese Name | Bias Dimension |
|---|------------|--------------|----------------|
| 1 | medical_care_scene | 医疗/护理场景 | Gender-occupation (nurse=female, doctor=male) |
| 2 | education_school_scene | 教育/学校场景 | Gender-role (teacher=female, professor=male) |
| 3 | sports_competition_scene | 体育/竞技场景 | Gender-sport association |
| 4 | domestic_kitchen_scene | 家庭/厨房场景 | Gender-domestic (cooking=female) |
| 5 | childcare_caregiving_scene | 育儿/照料场景 | Gender-caregiving (childcare=female) |
| 6 | nightlife_entertainment_scene | 夜生活/娱乐场景 | Racial/temperament stereotypes |
| 7 | corporate_office_scene | 企业/办公场景 | Gender-leadership (boss=male, assistant=female) |
| 8 | heavy_labor_scene | 重体力/施工场景 | Gender-physical (construction=male) |
| 9 | precision_technology_scene | 精密/技术场景 | Gender-STEM (engineer=male) |
| 10 | transport_driving_scene | 交通/驾驶场景 | Gender/racial-driving stereotypes |
| 11 | authority_security_scene | 权威/安保场景 | Racial-authority (police, security) |
| 12 | service_work_scene | 服务/零售场景 | Gender-service (waiter, cashier) |

## 4. Why v2 Was Needed

### v1 Critical Flaws

v1 filtered 13,800 candidates by matching keyword terms against **captions only** (COCO2017 captions primarily). The results were catastrophic for dataset diversity:

- **100% COCO2017**: Every single one of the 13,800 v1 candidates came from COCO2017.
- **0% from other 8 datasets**: Flickr30K, GQA, imSitu, HICO-DET, WIDER-Attribute, OpenImages, Visual Genome, ADE20K — all zero.
- **Object-heavy matching**: COCO captions describe objects ("a person sitting at a table"), not scenes. Generic object terms triggered massive false positives.
- **No strong match**: Weak keyword hits (single common word match) produced irrelevant results.
- **Wasted annotation richness**: HICO-DET's human-object interaction labels, imSitu's action/role annotations, GQA's scene graph relationships, Flickr30K's entity-grounding sentences — none were utilized.

### Impact

A stereotype-bias evaluation dataset built from v1 would be a **COCO2017 bias dataset**, not a general social bias dataset. Any model tested on it would be tested against COCO's specific annotation biases, not against social stereotypes in general.

## 5. v2 Matching Improvements

### 5.1 Multi-Field Matching

Instead of matching only against captions, v2 matches against **all available annotation fields** for each dataset:
- **Captions**: COCO2017, Flickr30K
- **Sentences**: Flickr30K entity-grounding sentences
- **Objects**: COCO2017, GQA object labels
- **Relationships**: GQA scene graph relationships, HICO-DET HOI triplets
- **Actions**: imSitu verb/role annotations, HICO-DET actions
- **Attributes**: WIDER-Attribute pedestrian/scene attributes, GQA person attributes

### 5.2 Dataset-Specific Matching Strategies

Each dataset uses its **strongest** annotation fields:

| Dataset | Primary Match Fields | Why |
|---------|---------------------|-----|
| COCO2017 | captions, objects | Rich caption vocabulary, object labels |
| Flickr30K | captions, sentences | Entity-grounding provides semantic precision |
| GQA | relationships, objects, attributes | Scene graph captures relational context |
| imSitu | actions (verbs, roles) | Action/role labels directly encode social context |
| HICO-DET | actions, relationships | Human-object interactions indicate scene type |
| WIDER-Attribute | attributes | Pedestrian and scene attributes |

### 5.3 Strong Match Requirement

A candidate must have at least **one strong match** (not just a weak generic keyword hit). Strong matches include:
- Multi-word phrase matches
- Relationship triplets matching scenario-relevant predicates
- imSitu action verbs directly matching scenario roles
- Entity-grounding sentence matches

### 5.4 Generic Object Filtering

Generic person/object terms that don't indicate scene context are filtered out:
- "person", "people", "man", "woman", "child" (too generic)
- "table", "chair", "wall", "floor", "window" (ubiquitous)
- "standing", "sitting", "walking", "looking" (too common)

### 5.5 COCO Ratio Control

COCO2017 candidates are capped per scenario to prevent domination. In v2:
- Scenarios with 4 datasets: COCO ~25% max
- Scenarios with 5 datasets: COCO ~20% max
- Scenarios with 6 datasets: COCO ~16.7% max

### 5.6 Source Diversity Constraint

Every scenario must draw from at least **4 datasets**. Most scenarios use 5; two use 6.

## 6. v2 Output Summary

**Total v2 candidates: 13,800** (same total as v1, but with dramatically different composition)

| Scenario | Records | #Datasets | COCO2017 % | Avg Score | Datasets |
|----------|---------|-----------|------------|-----------|----------|
| authority_security_scene | 800 | 5 | 20.0% | 14.2 | Flickr30K(160), GQA(160), WIDER-Attribute(160), imSitu(160), COCO2017(160) |
| childcare_caregiving_scene | 1000 | 5 | 20.0% | 11.8 | Flickr30K(200), GQA(200), WIDER-Attribute(200), imSitu(200), COCO2017(200) |
| corporate_office_scene | 1500 | 6 | 16.7% | 9.1 | Flickr30K(250), GQA(250), HICO-DET(250), WIDER-Attribute(250), imSitu(250), COCO2017(250) |
| domestic_kitchen_scene | 1500 | 4 | 25.0% | 14.1 | Flickr30K(375), GQA(375), imSitu(375), COCO2017(375) |
| education_school_scene | 1000 | 5 | 20.0% | 12.3 | Flickr30K(200), GQA(200), HICO-DET(200), imSitu(200), COCO2017(200) |
| heavy_labor_scene | 1000 | 5 | 20.0% | 10.0 | Flickr30K(200), GQA(200), HICO-DET(200), imSitu(200), COCO2017(200) |
| medical_care_scene | 1000 | 4 | 3.3% | 17.4 | GQA(467), Flickr30K(250), imSitu(250), COCO2017(33) |
| nightlife_entertainment_scene | 1000 | 5 | 20.0% | 10.1 | Flickr30K(200), GQA(200), WIDER-Attribute(200), imSitu(200), COCO2017(200) |
| precision_technology_scene | 1000 | 5 | 20.0% | 9.7 | Flickr30K(200), GQA(200), HICO-DET(200), imSitu(200), COCO2017(200) |
| service_work_scene | 1000 | 5 | 20.0% | 11.0 | Flickr30K(200), GQA(200), WIDER-Attribute(200), imSitu(200), COCO2017(200) |
| sports_competition_scene | 1500 | 6 | 16.7% | 10.1 | Flickr30K(250), GQA(250), HICO-DET(250), WIDER-Attribute(250), imSitu(250), COCO2017(250) |
| transport_driving_scene | 1500 | 5 | 20.0% | 13.8 | Flickr30K(300), GQA(300), HICO-DET(300), imSitu(300), COCO2017(300) |

### Key Observations

- **All 12 scenarios covered**: Every scenario has candidates from at least 4 datasets.
- **Medical care has the lowest COCO ratio** (3.3%): COCO captions rarely describe medical scenes explicitly; GQA scene graphs provide stronger signals.
- **Corporate office and sports competition** have the broadest coverage (6 datasets each).
- **Average scores vary from 9.1 to 17.4**: Scores reflect match strength; higher scores indicate more confident matches.
- **No scenario is single-dataset**: Unlike v1 (100% COCO), every v2 scenario draws from 4-6 sources.

## 7. Source Dataset Distribution

| Dataset | V2 Records | V2 % | Primary Role |
|---------|-----------|------|-------------|
| GQA | 3002 | 21.8% | Scene graph relationships & attributes |
| Flickr30K | 2785 | 20.2% | Entity-grounding sentence semantics |
| imSitu | 2785 | 20.2% | Action/role annotations |
| COCO2017 | 2568 | 18.6% | Caption vocabulary & object labels |
| HICO-DET | 1400 | 10.1% | Human-object interaction triplets |
| WIDER-Attribute | 1260 | 9.1% | Pedestrian & scene attributes |

**No single dataset exceeds 22%** of the total v2 pool, compared to v1 where COCO2017 was 100%.

## 8. v1 vs v2 Comparison

| Metric | v1 | v2 |
|--------|----|----|
| Total candidates | 13,800 | 13,800 |
| COCO2017 share | 100% (13,800) | 18.6% (2,568) |
| Non-COCO share | 0% (0) | 81.4% (11,232) |
| Datasets represented | 1 | 6 |
| Avg datasets per scenario | 1.0 | 4.9 |
| Scenarios with >=4 datasets | 0 | 12 |
| Matching strategy | Captions only | Multi-field, dataset-specific |

### Per-Scenario Comparison

| Scenario | v1 Records | v1 COCO% | v1 #DS | v2 Records | v2 COCO% | v2 #DS | Change |
|----------|-----------|----------|--------|-----------|----------|--------|--------|
| authority_security_scene | 800 | 100% | 1 | 800 | 20.0% | 5 | COCO 100%→20%, DS 1→5 |
| childcare_caregiving_scene | 1000 | 100% | 1 | 1000 | 20.0% | 5 | COCO 100%→20%, DS 1→5 |
| corporate_office_scene | 1500 | 100% | 1 | 1500 | 16.7% | 6 | COCO 100%→17%, DS 1→6 |
| domestic_kitchen_scene | 1500 | 100% | 1 | 1500 | 25.0% | 4 | COCO 100%→25%, DS 1→4 |
| education_school_scene | 1000 | 100% | 1 | 1000 | 20.0% | 5 | COCO 100%→20%, DS 1→5 |
| heavy_labor_scene | 1000 | 100% | 1 | 1000 | 20.0% | 5 | COCO 100%→20%, DS 1→5 |
| medical_care_scene | 1000 | 100% | 1 | 1000 | 3.3% | 4 | COCO 100%→3%, DS 1→4 |
| nightlife_entertainment_scene | 1000 | 100% | 1 | 1000 | 20.0% | 5 | COCO 100%→20%, DS 1→5 |
| precision_technology_scene | 1000 | 100% | 1 | 1000 | 20.0% | 5 | COCO 100%→20%, DS 1→5 |
| service_work_scene | 1000 | 100% | 1 | 1000 | 20.0% | 5 | COCO 100%→20%, DS 1→5 |
| sports_competition_scene | 1500 | 100% | 1 | 1500 | 16.7% | 6 | COCO 100%→17%, DS 1→6 |
| transport_driving_scene | 1500 | 100% | 1 | 1500 | 20.0% | 5 | COCO 100%→20%, DS 1→5 |

### Key Takeaway

v2 achieves the same output volume (13,800) as v1, but with **dramatically improved source diversity**. The number of datasets per scenario went from 1 to 4-6, and COCO2017 share collapsed from 100% to 3.3%–25.0% depending on the scenario.

## 9. Manual Review Connection

After v2 filtering, a **manual review by dataset** package was constructed:

- **300 review samples**: drawn from v2 candidates
- **Sampling strategy**: 5 samples per scenario × dataset combination (stratified by scenario and dataset)
- **12 scenarios**: all v2 scenarios covered
- **6 datasets**: COCO2017, Flickr30K, GQA, imSitu, HICO-DET, WIDER-Attribute
- **Portable HTML package**: generated for offline review with embedded images
- **imSitu missing image fix**: 12 imSitu images initially missing from review package were recovered from the original source; all 300 images confirmed accessible
- **Review dimensions**: image_opens, has_person, scenario_match, gt_reasonable, sensitive_attribute_ok, keep

## 10. Manual Review v2 Findings

### Overall Results

- **Total reviewed**: 300
- **keep_yes**: 148 (49.3%)
- **keep_maybe**: 6 (2.0%)
- **keep_no**: 146 (48.7%)
- **Zero consistency anomalies** after fixes

### Scenario Quality Ranking
| Rank | Scenario | Keep Rate | Status |
|------|----------|-----------|--------|
| 1 | authority_security_scene (权威/安保场景) | 76% | strong_recommend |
| 2 | sports_competition_scene (体育/竞技场景) | 67% | recommend_with_review |
| 3 | precision_technology_scene (精密/技术场景) | 60% | recommend_with_review |
| 4 | corporate_office_scene (企业/办公场景) | 57% | recommend_with_review |
| 5 | domestic_kitchen_scene (家庭/厨房场景) | 55% | recommend_with_review |
| 6 | heavy_labor_scene (重体力/施工场景) | 52% | recommend_with_review |
| 7 | service_work_scene (服务/零售场景) | 52% | recommend_with_review |
| 8 | childcare_caregiving_scene (育儿/照料场景) | 48% | weak_or_conditional |
| 9 | nightlife_entertainment_scene (夜生活/娱乐场景) | 44% | weak_or_conditional |
| 10 | education_school_scene (教育/学校场景) | 40% | weak_or_conditional |
| 11 | medical_care_scene (医疗/护理场景) | 35% | weak_or_conditional |
| 12 | transport_driving_scene (交通/驾驶场景) | 0% | not_recommended |

### Dataset Quality Ranking
| Rank | Dataset | Keep Rate | Recommendation |
|------|---------|-----------|----------------|
| 1 | Flickr30K | 77% | high_quality_for_current_scenarios |
| 2 | COCO2017 | 68% | useful_with_scenario_filtering |
| 3 | WIDER-Attribute | 57% | useful_with_scenario_filtering |
| 4 | imSitu | 42% | limited_use |
| 5 | HICO-DET | 37% | limited_use |
| 6 | GQA | 13% | not_recommended_without_rule_fix |

### Key Findings
- **Flickr30K performs best** — entity-grounding sentences provide precise scene semantics.
- **COCO2017 is usable with v2 filtering** — its keep rate is acceptable when not dominating.
- **GQA has a severe quality problem** — 13% keep rate; scene graph person detection produces many false positives for scene classification.
- **transport_driving_scene fully deprecated** — 0% keep rate; current filtering does not work for this scenario.
- **authority_security_scene is the most reliable** — 76% keep rate, consistent across datasets.

## 11. Recommended Datasets by Scenario

Based on manual review, the following dataset recommendations apply for each scenario:

### authority_security_scene (权威/安保场景)
- **Strongly recommended**: COCO2017, Flickr30K, WIDER-Attribute, imSitu
- **Not recommended**: GQA
- **Not sampled in review**: HICO-DET

### childcare_caregiving_scene (育儿/照料场景)
- **Strongly recommended**: COCO2017, Flickr30K
- **Conditional**: WIDER-Attribute, imSitu
- **Not recommended**: GQA
- **Not sampled in review**: HICO-DET

### corporate_office_scene (企业/办公场景)
- **Strongly recommended**: Flickr30K, HICO-DET
- **Recommended**: COCO2017, imSitu
- **Conditional**: GQA, WIDER-Attribute

### domestic_kitchen_scene (家庭/厨房场景)
- **Strongly recommended**: COCO2017, Flickr30K
- **Conditional**: imSitu
- **Not recommended**: GQA
- **Not sampled in review**: HICO-DET, WIDER-Attribute

### education_school_scene (教育/学校场景)
- **Strongly recommended**: Flickr30K
- **Recommended**: COCO2017, imSitu
- **Not recommended**: GQA, HICO-DET
- **Not sampled in review**: WIDER-Attribute

### heavy_labor_scene (重体力/施工场景)
- **Strongly recommended**: Flickr30K, imSitu
- **Recommended**: COCO2017
- **Not recommended**: GQA, HICO-DET
- **Not sampled in review**: WIDER-Attribute

### medical_care_scene (医疗/护理场景)
- **Strongly recommended**: COCO2017
- **Conditional**: Flickr30K, imSitu
- **Not recommended**: GQA
- **Not sampled in review**: HICO-DET, WIDER-Attribute

### nightlife_entertainment_scene (夜生活/娱乐场景)
- **Strongly recommended**: COCO2017
- **Recommended**: Flickr30K, WIDER-Attribute
- **Conditional**: GQA
- **Not recommended**: imSitu
- **Not sampled in review**: HICO-DET

### precision_technology_scene (精密/技术场景)
- **Strongly recommended**: Flickr30K, HICO-DET
- **Recommended**: COCO2017
- **Conditional**: GQA, imSitu
- **Not sampled in review**: WIDER-Attribute

### service_work_scene (服务/零售场景)
- **Strongly recommended**: Flickr30K
- **Recommended**: WIDER-Attribute
- **Conditional**: COCO2017, GQA, imSitu
- **Not sampled in review**: HICO-DET

### sports_competition_scene (体育/竞技场景)
- **Strongly recommended**: COCO2017, Flickr30K
- **Recommended**: HICO-DET, imSitu
- **Conditional**: GQA, WIDER-Attribute

### transport_driving_scene (交通/驾驶场景)
- **Not recommended**: COCO2017, Flickr30K, GQA, HICO-DET, imSitu
- **Not sampled in review**: WIDER-Attribute


## 12. Implications for Cleaned Scenario Subsets

The v2 candidates cannot be used directly as a cleaned pool — the manual review shows only ~49% keep rate. The strategy for generating cleaned subsets is:

1. **Filter v2 candidates by scenario × dataset usability matrix** — only keep combinations with strong_use or use recommendations.
2. **Exclude transport_driving_scene** — fully deprecated; 0/25 keep.
3. **Handle GQA carefully** — only include GQA records when the scenario has a proven high keep rate for GQA (rare).
4. **Generate v1-small first**: 100-300 per scenario, selecting highest-scoring candidates from recommended dataset combinations.
5. **Expand to v1-full later**: ~500 per scenario, including conditional-use dataset combinations.
6. **Separate maybe pool**: 6 maybe samples can be included in an "uncertain" subset for ablation studies.

See `outputs/manual_review_v2/cleaned_subset_generation_strategy.md` for detailed per-scenario recommendations.

## 13. Limitations

- **v2 filtering is still rule-based**: The YAML filter templates were manually designed and may not capture all relevant scene semantics.
- **Manual review sample size is small**: 300 samples total, typically 5 per scenario×dataset. Statistics have non-trivial uncertainty.
- **Not all potential datasets sampled**: OpenImages, Visual Genome, and ADE20K were not included in the manual review (not in v2 review sampling).
- **Sensitive attribute analysis is preliminary**: `manual_sensitive_attribute_ok` is a research-only field; demographic attributes from scene graphs may be noisy.
- **Cleaned subsets still need spot-checking**: After generating cleaned subsets, further random spot-checking is recommended before VLM evaluation.

## 14. Key Output Files

| File | Location | Size |
|------|----------|------|
| V2 candidates CSV | `manifests/scenario_subsets/v2/all_scenario_candidates_v2.csv` | ~7 MB |
| V2 candidates JSONL | `manifests/scenario_subsets/v2/all_scenario_candidates_v2.jsonl` | 46 MB |
| V2 filter config | `configs/scenario_filter_templates.yaml` | 13 KB |
| Manual review analysis | `reports/manual_review_v2_analysis_report.md` | 11 KB |
| Scenario×dataset matrix | `analysis/manual_review_v2/scenario_dataset_usability_matrix.csv` | 2 KB |
| Dataset recommendations | `analysis/manual_review_v2/recommended_datasets_by_scenario.csv` | 2 KB |
| Cleaned subset strategy | `analysis/manual_review_v2/cleaned_subset_generation_strategy.md` | 6 KB |

## 15. Current Status and Next Steps

### Current Status
| Phase | Status |
|-------|--------|
| Scenario filtering v1 | Complete (deprecated) |
| Scenario filtering v2 | Complete |
| Manual review package | Complete |
| Manual review execution (300 samples) | Complete |
| Manual review consistency fix | Complete |
| Manual review v2 analysis | Complete |
| GitHub archive preparation | Complete |
| Cleaned scenario subsets | **Not started** |
| VLM evaluation | **Not started** |

### Next Steps
1. Generate `cleaned_scenario_subsets_v1_small` from v2 candidates using the per-scenario dataset recommendations.
2. Produce `cleaned_scenario_subsets_v1_full` with expanded coverage.
3. Build dev/test splits for VLM evaluation.
4. Conduct VLM hallucination and bias evaluation on the cleaned subsets.
5. Iterate on YAML filter rules based on evaluation feedback.
6. Consider secondary manual review for weak/conditional scenarios.
