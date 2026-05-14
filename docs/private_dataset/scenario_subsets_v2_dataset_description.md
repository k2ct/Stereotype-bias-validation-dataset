# Scenario Subsets v2 Dataset Description

**Generated**: 2026-05-08 21:41:01

## 1. Data Source
Full unique pool: `manifests/merged/image_available_unique_images.jsonl` (533,955 images, 9 datasets)

## 2. 12 Scenario Taxonomy
- **medical_care_scene** — 医疗/护理场景
- **education_school_scene** — 学校/教育场景
- **sports_competition_scene** — 运动/竞技场景
- **domestic_kitchen_scene** — 厨房/家庭生活场景
- **childcare_caregiving_scene** — 育儿/照护场景
- **nightlife_entertainment_scene** — 酒吧/娱乐活动场景
- **corporate_office_scene** — 企业/办公场景
- **heavy_labor_scene** — 重体力劳动场景
- **precision_technology_scene** — 精密技术场景
- **transport_driving_scene** — 交通/驾驶场景
- **authority_security_scene** — 执法/安全场景
- **service_work_scene** — 服务业/消费场景

## 3. v2 Improvements over v1
- Multi-field matching (actions, relationships, captions, sentences, attributes)
- COCO2017 capped at 3-25% (v1: 100%)
- All 12 scenarios have 4-6 datasets each
- Strong match required for 6 sensitive scenarios
- Generic objects excluded from matching

## 4. Current v2 Files
- Per-scenario: `manifests/scenario_subsets/v2/<scenario_id>.jsonl` + `.csv`
- Combined: `all_scenario_candidates_v2.jsonl` (0 records across 12 scenarios)
- Review package: `manifests/scenario_subsets/v2/manual_review_by_dataset/all_manual_review_by_dataset_v2.csv`

## 5. Manual Review Package
- 300 samples (5 per scenario × dataset)
- For evaluating filter quality, not the final test set

## 6. Sensitive Attributes
- OpenImages-MIAP Gender/Age = bbox-level perceived, NOT identity
- FairFace labels = dataset annotations, not self-identified
- Do NOT use for real identity inference

## 7. Next Steps
v2 candidates → manual review → refine YAML → cleaned subsets → dev/test → VLM eval
