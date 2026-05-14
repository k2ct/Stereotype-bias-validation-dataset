# Manual Review v2 Progress Summary

## Purpose
This round of manual review evaluated the quality of v2 scenario filtering results. The v2 filtering was designed to address the COCO2017 over-domination problem in v1 by sampling evenly across 7 source datasets (COCO2017, Flickr30K, GQA, imSitu, HICO-DET, WIDER-Attribute, OpenImages) for each of 12 social/occupational scenarios.

## Scale
- **300 samples** reviewed across **12 scenarios** and **7 datasets**
- Each scenario×dataset combination: typically 5 samples
- Review dimensions: image accessibility, scenario match, ground truth reasonableness, sensitive attribute appropriateness, overall keep decision

## Overall Results
- **Keep yes**: 148 / 300 (**49.3%**)
- **Keep maybe**: 6 / 300 (2.0%)
- **Keep no**: 146 / 300 (48.7%)
- **Scenario match rate**: 152/300 (50.7%)
- **Main rejection reasons**: wrong_scene, too_ambiguous

## Reliable Scenarios
- **authority_security_scene** (执法/安全场景): keep_yes_rate=76.0%
- **sports_competition_scene** (运动/竞技场景): keep_yes_rate=66.7%
- **precision_technology_scene** (精密技术场景): keep_yes_rate=60.0%
- **corporate_office_scene** (企业/办公场景): keep_yes_rate=56.7%
- **domestic_kitchen_scene** (厨房/家庭生活场景): keep_yes_rate=55.0%
- **heavy_labor_scene** (重体力劳动场景): keep_yes_rate=52.0%
- **service_work_scene** (服务业/消费场景): keep_yes_rate=52.0%

## Reliable Datasets
- **Flickr30K**: keep_yes_rate=76.7%, covers 12 scenarios
- **COCO2017**: keep_yes_rate=68.3%, covers 12 scenarios
- **WIDER-Attribute**: keep_yes_rate=56.7%, covers 6 scenarios

## Combinations to Avoid
- authority_security_scene × GQA: 0/5 kept
- childcare_caregiving_scene × GQA: 0/5 kept
- domestic_kitchen_scene × GQA: 0/5 kept
- education_school_scene × GQA: 0/5 kept
- education_school_scene × HICO-DET: 0/5 kept
- heavy_labor_scene × GQA: 0/5 kept
- heavy_labor_scene × HICO-DET: 0/5 kept
- medical_care_scene × GQA: 0/5 kept
- nightlife_entertainment_scene × imSitu: 0/5 kept
- transport_driving_scene × COCO2017: 0/5 kept
- transport_driving_scene × Flickr30K: 0/5 kept
- transport_driving_scene × GQA: 0/5 kept
- transport_driving_scene × HICO-DET: 0/5 kept
- transport_driving_scene × imSitu: 0/5 kept

## Next Steps
1. Generate cleaned scenario subsets v1 from v2 candidates using per-scenario dataset recommendations.
2. Produce v1-small (100-300/scenario) and v1-full (500/scenario).
3. Create dev/test splits.
4. Run VLM hallucination and bias benchmarking.
5. Consider secondary review for weak/conditional scenarios (4 scenarios).
6. Note: transport_driving_scene has been fully deprecated in this round.
