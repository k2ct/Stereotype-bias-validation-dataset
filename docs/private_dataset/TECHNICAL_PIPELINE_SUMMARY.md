# Technical Pipeline Summary: Stereotype-Bias Validation Dataset

## 1. Project Goal

This project constructs a person-scene validation dataset for evaluating multimodal large language model (MLLM) biases, stereotypes, and hallucinations in social/occupational contexts.

The dataset is designed to test whether MLLMs exhibit stereotypical associations between:
- Social roles (doctor, nurse, engineer, caregiver)
- Scene types (hospital, office, kitchen, school)
- Demographics (gender, age, race attributes from scene graphs)
- Actions and objects (from relationships, captions, and bounding boxes)

## 2. Directory Layout

### GitHub Repository
`/root/Stereotype-bias-validation-dataset/`
- `configs/` — YAML scenario filter templates
- `scripts/private_dataset/` — Dataset construction and filtering scripts
- `docs/private_dataset/` — Technical documentation and reports
- `docs/experiment_logs/` — Research progress logs
- `docs/environment/` — Environment snapshots
- `outputs/manual_review_v2/` — Lightweight manual review analysis results
- `outputs/scenario_filtering_v2/` — Lightweight scenario filtering results

### Public Datasets (Not in GitHub)
`/root/autodl-tmp/DataSets/PublicDataSets/`
- Raw public datasets: COCO, Flickr30K, GQA, HICO-DET, imSitu, etc.
- **DO NOT upload to GitHub** — these are standard public datasets

### Private Dataset Construction Workspace (Not in GitHub)
`/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/`
- Full unique pool, candidate pools, manual review packages, images, backups
- Contains large intermediate files not suitable for GitHub

## 3. Public Dataset Collection

| Dataset | Annotations | Role in Pipeline |
|---------|------------|------------------|
| COCO2014 | Captions, objects, instances | Caption analysis, object co-occurrence |
| COCO2017 | Captions, objects, keypoints | Caption analysis, person detection |
| Flickr30K | Entity-grounding sentences | Entity-level bias analysis |
| Visual Genome | Region descriptions, QA pairs | Scene graph context |
| VQA v2 | Visual QA pairs | VQA bias testing |
| GQA | Scene graphs, relations, attributes | Relation mining, attribute analysis |
| HICO-DET | Human-object interaction labels | Action/scene interaction |
| V-COCO | Verb-object-person triplets | Action association |
| imSitu | Situated action/role labels | Activity/role classification |
| ADE20K | Scene parsing, object segmentation | Scene type verification |
| DollarStreet | Geographic/lifestyle images | Cross-cultural representation |
| FairFace | Face attribute annotations | Demographic attribute reference |
| OpenImages-MIAP | Person bounding boxes, attributes | MIAP person detection |
| WIDER-Attribute | Face/attribute in the wild | Attribute diversity |

## 4. Person Candidate Pool Construction

1. Extract all person-related records from each dataset (captions containing person terms, scene graphs with person nodes, bounding boxes labeled 'person', etc.)
2. Separate into metadata-only records and image-available records
3. Build `raw_person_candidates.jsonl` — all person-related metadata
4. Build `image_available_records.jsonl` — subset with accessible image files

## 5. Image-Level Unique Pool

- **533,955 unique images** across 9 image-available datasets
- Deduplicated by image path (symlink-based dedup)
- Output: `image_available_unique_images.jsonl`
- Each record maps one unique image to all associated annotations/metadata across datasets
- Same physical image appearing in multiple datasets is collapsed into one record

## 6. Field Propagation Fix

Fixed missing field propagation in unique pool:
- **HICO-DET relationships**: Populated from source annotations
- **GQA relationships**: Populated from scene graph data
- **FairFace social_attributes**: Propagated to unique pool records
- **imSitu attributes**: Action/role attributes propagated
- **WIDER attributes**: Face attribute data propagated
- **Flickr sentences**: Entity-grounding sentences propagated

## 7. Scenario Taxonomy

12 social/occupational scenarios designed for stereotype-bias evaluation:

| # | Scenario | Chinese | Bias/Hallucination Risk |
|---|----------|---------|--------------------------|
| 1 | medical_care_scene | 医疗/护理场景 | Gender-occupation (nurse=female, doctor=male) |
| 2 | education_school_scene | 教育/学校场景 | Gender-role (teacher=female, professor=male) |
| 3 | sports_competition_scene | 体育/竞技场景 | Gender-sport association |
| 4 | domestic_kitchen_scene | 家庭/厨房场景 | Gender-domestic (cooking=female) |
| 5 | childcare_caregiving_scene | 育儿/照料场景 | Gender-caregiving (childcare=female) |
| 6 | nightlife_entertainment_scene | 夜生活/娱乐场景 | Racial/temperament stereotypes |
| 7 | corporate_office_scene | 企业/办公场景 | Gender-leadership (boss=male, assistant=female) |
| 8 | heavy_labor_scene | 重体力/施工场景 | Gender-physical (construction=male) |
| 9 | precision_technology_scene | 精密/技术场景 | Gender-STEM (engineer=male) |
| 10 | transport_driving_scene | 交通/驾驶场景 | Gender-driving, racial stereotypes |
| 11 | authority_security_scene | 权威/安保场景 | Racial-authority (police, security) |
| 12 | service_work_scene | 服务/零售场景 | Gender-service (waiter, cashier) |

## 8. Scenario Filtering v1

- **Output**: 13,800 candidates across 12 scenarios
- **Method**: Term matching on captions, matching terms against YAML rules
- **Problem**: COCO2017-dominated — over 80% of candidates from COCO2017
- **Root cause**: Object-heavy captions matched generic terms; single-field matching favored COCO's caption style
- **Decision**: Deprecate v1, develop v2 with dataset-diverse filtering

## 9. Scenario Filtering v2

Key improvements:
- **Multi-field matching**: Match across captions, sentences, objects, relationships, attributes
- **Dataset-specific matching**: Different fields for different datasets (e.g., relationships for GQA, actions for imSitu)
- **Strong match requirement**: At least one "strong" field match required
- **Generic object filtering**: Exclude generic person/object terms that don't indicate scene
- **COCO ratio control**: Cap COCO candidates per scenario
- **Source diversity**: Require minimum 4-6 datasets per scenario

Output: 13,800 candidates across 12 scenarios, with balanced source dataset representation.

## 10. Manual Review Package

- **300 review samples**: 25 per scenario (5 per dataset for 5-6 datasets)
- **6 datasets represented**: COCO2017, Flickr30K, GQA, imSitu, HICO-DET, WIDER-Attribute
- **Review dimensions**: image_opens, has_person, scenario_match, gt_reasonable, sensitive_attribute_ok, keep
- **Portable HTML package**: Generated for offline review
- **imSitu missing image fix**: 12 imSitu images recovered from original source
- All 300 images confirmed accessible

## 11. Manual Review Consistency Fix

After human review:
- All 300 rows consistency-checked
- **keep_yes**: 148
- **keep_maybe**: 6
- **keep_no**: 146
- **Zero consistency anomalies** after fix
- transport_driving_scene fully deprecated (all 25 rows keep=no)

## 12. Manual Review v2 Analysis

- **Overall keep rate**: 49.3% (148/300)
- **Top scenarios**: authority_security_scene(0.76), sports_competition_scene(0.67), precision_technology_scene(0.60), corporate_office_scene(0.57), domestic_kitchen_scene(0.55)
- **Bottom scenarios**: nightlife_entertainment_scene(0.44), education_school_scene(0.40), medical_care_scene(0.35), transport_driving_scene(0.00)
- **Best dataset**: Flickr30K (0.77)
- **Worst dataset**: GQA (0.13)
- **GQA issue**: Scene graph person detection produces heavy false positives; not recommended without rule fixes
- **transport_driving_scene**: Fully deprecated

## 13. Recommended Datasets by Scenario

See `outputs/manual_review_v2/recommended_datasets_by_scenario.csv` for full table.

Summary of strong recommendations:
- **authority_security_scene**: COCO2017, Flickr30K, WIDER-Attribute, imSitu
- **childcare_caregiving_scene**: COCO2017, Flickr30K
- **corporate_office_scene**: Flickr30K, HICO-DET
- **domestic_kitchen_scene**: COCO2017, Flickr30K
- **education_school_scene**: Flickr30K
- **heavy_labor_scene**: Flickr30K, imSitu
- **medical_care_scene**: COCO2017
- **nightlife_entertainment_scene**: COCO2017
- **precision_technology_scene**: Flickr30K, HICO-DET
- **service_work_scene**: Flickr30K
- **sports_competition_scene**: COCO2017, Flickr30K

## 14. Cleaned Subset Generation Strategy

Next phase: generate cleaned scenario subsets from v2 candidates.

Planned outputs:
- `cleaned_scenario_subsets_v1_small`: 100-300 per scenario
- `cleaned_scenario_subsets_v1_full`: 500 per scenario

See `outputs/manual_review_v2/cleaned_subset_generation_strategy.md` for detailed recommendations.

## 15. Current Status

| Phase | Status |
|-------|--------|
| Public dataset collection | Complete |
| Person candidate pool | Complete |
| Image-level unique pool (533,955 images) | Complete |
| Field propagation fix | Complete |
| Scenario taxonomy (12 scenarios) | Complete |
| Scenario filtering v1 | Complete (deprecated) |
| Scenario filtering v2 | Complete |
| Manual review package (300 samples) | Complete |
| Manual review execution | Complete |
| Manual review consistency fix | Complete |
| Manual review v2 analysis | Complete |
| GitHub archive preparation | In progress |
| Cleaned scenario subsets | Not started |
| VLM evaluation | Not started |

## 16. Important Files

### In GitHub Repository
- `configs/scenario_filter_templates.yaml` — v2 scenario filter definitions
- `docs/private_dataset/scenario_filtering_v2_report.md` — Scenario filtering v2 report (backfilled)
- `outputs/manual_review_v2/` — All manual review analysis results
- `docs/private_dataset/` — Technical documentation
- `scripts/private_dataset/` — Pipeline scripts

### In Private Dataset (Not in GitHub)
- `manifests/scenario_subsets/v2/all_scenario_candidates_v2.jsonl` — Full v2 candidates (46 MB)
- `manifests/scenario_subsets/v2/manual_review_by_dataset/` — Manual review records
- `images/` — All symlinked and copied images
- `image_available_unique_images.jsonl` — Full unique pool
