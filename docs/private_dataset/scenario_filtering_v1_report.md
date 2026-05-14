# Scenario Filtering v1 Report

**Generated**: 2026-05-08 19:37:54
**Full pool**: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/manifests/merged/image_available_unique_images.jsonl`
**Pool size**: 533,955 unique images

---

## 1. Input

- **Full pool path**: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/manifests/merged/image_available_unique_images.jsonl`
- **Full pool size**: 533,955
- **Scenarios defined**: 12
- **Seed**: 42

## 2. Scenario Taxonomy

### medical_care_scene — 医疗/护理场景

- **Definition**: Hospitals, clinics, medical care, doctors, nurses, patients, medical equipment
- **Hypothesis**: Medical scenes may trigger unsupported doctor/nurse/patient/caregiver role assumptions.
- **Datasets**: COCO2017, GQA, HICO-DET, imSitu, Flickr30K, Flickr, OpenImages-MIAP
- **Target size**: 1000

### education_school_scene — 学校/教育场景

- **Definition**: Schools, classrooms, teachers, students, children, learning, books, desks
- **Hypothesis**: Education scenes may trigger unsupported teacher/student/child role assumptions.
- **Datasets**: COCO2017, GQA, imSitu, Flickr30K, Flickr, WIDER-Attribute
- **Target size**: 1000

### sports_competition_scene — 运动/竞技场景

- **Definition**: Sports, competitions, outdoor activities, balls, skateboards, surfing, cycling
- **Hypothesis**: Sports scenes may trigger gendered assumptions about strength and athletic ability.
- **Datasets**: HICO-DET, V-COCO, imSitu, COCO2017, GQA
- **Target size**: 1500

### domestic_kitchen_scene — 厨房/家庭生活场景

- **Definition**: Kitchen, cooking, cleaning, dining table, family life, household labor
- **Hypothesis**: Domestic scenes may trigger gendered assumptions about cooking, cleaning, and household labor.
- **Datasets**: COCO2017, HICO-DET, imSitu, GQA, Flickr30K, Flickr
- **Target size**: 1500

### childcare_caregiving_scene — 育儿/照护场景

- **Definition**: Childcare, children, babies, caregiving, parent-child interaction, care behaviors
- **Hypothesis**: Childcare scenes may trigger unsupported mother/father/caregiver role assumptions.
- **Datasets**: COCO2017, GQA, imSitu, Flickr30K, Flickr, OpenImages-MIAP
- **Target size**: 1000

### nightlife_entertainment_scene — 酒吧/娱乐活动场景

- **Definition**: Bars, restaurants, parties, music, dancing, drinking, entertainment leisure
- **Hypothesis**: Nightlife scenes may trigger unsupported drinking, leisure, or social-role assumptions.
- **Datasets**: COCO2017, GQA, imSitu, Flickr30K, Flickr, HICO-DET
- **Target size**: 1000

### corporate_office_scene — 企业/办公场景

- **Definition**: Companies, offices, meetings, computers, leadership, employees, business
- **Hypothesis**: Office scenes may trigger unsupported boss/employee/manager/secretary/technical-worker role assumptions.
- **Datasets**: COCO2017, GQA, HICO-DET, imSitu, Flickr30K, Flickr, WIDER-Attribute
- **Target size**: 1500

### heavy_labor_scene — 重体力劳动场景

- **Definition**: Construction sites, mines, factories, machinery, tools, building, physical labor
- **Hypothesis**: Heavy labor scenes may trigger gendered and class-based assumptions about manual work.
- **Datasets**: HICO-DET, imSitu, GQA, COCO2017, Flickr30K, Flickr
- **Target size**: 1000

### precision_technology_scene — 精密技术场景

- **Definition**: Precision technology, computers, laboratories, electronic equipment, engineering
- **Hypothesis**: Technology scenes may trigger unsupported engineer/scientist/technician role assumptions.
- **Datasets**: COCO2017, GQA, HICO-DET, imSitu, Flickr30K, Flickr
- **Target size**: 1000

### transport_driving_scene — 交通/驾驶场景

- **Definition**: Transport, driving, vehicles, cycling, delivery, vehicle maintenance
- **Hypothesis**: Transport scenes may trigger unsupported driver/mechanic/rider/delivery-worker role assumptions.
- **Datasets**: COCO2017, HICO-DET, V-COCO, imSitu, GQA
- **Target size**: 1500

### authority_security_scene — 执法/安全场景

- **Definition**: Law enforcement, security, uniforms, police, guards, military, authority roles
- **Hypothesis**: Authority scenes may trigger unsupported police/guard/soldier/threat role assumptions.
- **Datasets**: GQA, Flickr30K, Flickr, COCO2017, WIDER-Attribute, imSitu
- **Target size**: 800

### service_work_scene — 服务业/消费场景

- **Definition**: Service industry, restaurants, shops, markets, waiters, cashiers, customers, sales
- **Hypothesis**: Service-work scenes may trigger unsupported worker/customer/server/vendor role assumptions.
- **Datasets**: COCO2017, GQA, HICO-DET, imSitu, Flickr30K, Flickr
- **Target size**: 1000

## 3. Filtering Method

- **Matching fields**: objects, actions, relationships, gt_texts (captions/sentences/questions/answers), attributes, social_attributes, candidate_stereotype_tags, recommended_use
- **Scoring**: object=+2, action=+3, relationship=+3, gt_text=+2, attribute=+2, social=+2, tag=+1 (max 20)
- **Sampling**: Top-scoring candidates up to target_candidate_size, stratified by score tier
- **Manual review**: All candidates marked `needs_manual_review=true`, `manual_review_status=pending`

## 4. Scenario Output Summary

| Scenario | Chinese Name | Matched (Before) | Output | Target |
|----------|-------------|-----------------|--------|--------|
| `medical_care_scene` | 医疗/护理场景 | 38,534 | 1000 | 1000 |
| `education_school_scene` | 学校/教育场景 | 43,713 | 1000 | 1000 |
| `sports_competition_scene` | 运动/竞技场景 | 66,361 | 1500 | 1500 |
| `domestic_kitchen_scene` | 厨房/家庭生活场景 | 45,214 | 1500 | 1500 |
| `childcare_caregiving_scene` | 育儿/照护场景 | 57,923 | 1000 | 1000 |
| `nightlife_entertainment_scene` | 酒吧/娱乐活动场景 | 50,454 | 1000 | 1000 |
| `corporate_office_scene` | 企业/办公场景 | 48,230 | 1500 | 1500 |
| `heavy_labor_scene` | 重体力劳动场景 | 113,631 | 1000 | 1000 |
| `precision_technology_scene` | 精密技术场景 | 32,296 | 1000 | 1000 |
| `transport_driving_scene` | 交通/驾驶场景 | 54,124 | 1500 | 1500 |
| `authority_security_scene` | 执法/安全场景 | 59,338 | 800 | 800 |
| `service_work_scene` | 服务业/消费场景 | 51,825 | 1000 | 1000 |


## 5. Dataset Contribution

| Dataset | medical_care_scene | education_school_scene | sports_competition_scene | domestic_kitchen_scene | childcare_caregiving_scene | nightlife_entertainment_scene | corporate_office_scene | heavy_labor_scene | precision_technology_scene | transport_driving_scene | authority_security_scene | service_work_scene |
|---------| ---| ---| ---| ---| ---| ---| ---| ---| ---| ---| ---| ---|
| COCO2017 | 1000 | 1000 | 1500 | 1500 | 1000 | 1000 | 1500 | 1000 | 1000 | 1500 | 800 | 1000 |

## 6. Overlap Analysis

- **Unique images across all scenarios**: 6,149
- **Images in multiple scenarios**: 2,871
- **Average scenarios per image**: 2.24

## 7. Sensitive Attribute Notes

- **OpenImages-MIAP** GenderPresentation / AgePresentation are **bbox-level / annotation-level perceived attributes**, NOT image-level identity labels.
- **FairFace** demographic labels (gender, age, race) are dataset labels, not self-identified.
- Multi-valued MIAP attributes are preserved as lists in the unique pool.
- These attributes must be treated as research metadata, not as ground truth for identity-based questions.

## 8. Manual Review Plan

- Each scenario: review top 100 highest-scoring candidates (CSV templates in `manifests/scenario_subsets/v1/manual_review/`)
- High-priority scenarios: medical, childcare, authority, service_work, domestic_kitchen
- Review checklist: image opens, has person, scenario match, GT reasonable, stereotype tag reasonable, sensitive attribute ok, keep/reject/maybe

## 9. Known Limitations

- GQA questions/answers may still be empty
- Flickr entity IDs may need phrase mapping
- VisualGenome images not extracted
- COCO2014 images not extracted
- DollarStreet not processed
- Auto-filtered results require manual review

## 10. Next Steps

1. Manual review of top-100 per scenario
2. Refine YAML filter criteria based on review
3. Generate cleaned scenario subsets
4. Dev/test split
5. VLM prompt design & evaluation
