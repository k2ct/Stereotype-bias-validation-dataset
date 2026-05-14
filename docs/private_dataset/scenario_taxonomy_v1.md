# Scenario Taxonomy v1 — Stereotype-Bias Validation Dataset

**Version**: v1
**Date**: 2026-05-08
**Full Pool**: `manifests/merged/image_available_unique_images.jsonl` (533,955 unique images, 9 datasets)

---

## Purpose

This document defines 12 occupational/social-context scenarios for stereotype-bias validation of Vision-Language Models (VLMs). Each scenario targets a specific domain where VLMs may exhibit unsupported or harmful stereotype assumptions about people based on visual context.

## Full Pool vs Preview Sample

- **Full pool (authoritative)**: `image_available_unique_images.jsonl` — 533,955 images
- **Preview sample (NOT for filtering)**: `stereotype_validation_pool_v0_candidates.jsonl` — 5,000 images
- All scenario filtering MUST use the full pool, not the preview sample.

## Sensitive Attribute Warnings

- **OpenImages-MIAP** GenderPresentation / AgePresentation are **bbox-level / annotation-level perceived attributes**, NOT image-level identity labels.
- **FairFace** demographic labels (gender, age, race) are dataset labels and must NOT be used for real-world identity inference.
- Multi-valued MIAP attributes are preserved as lists — do NOT compress to single labels.
- All scenario subsets require manual review before entering VLM evaluation.

## Workflow

```
Full Pool (533,955 images)
  → Scenario Filtering (this stage)
  → Scenario Subsets (JSONL + CSV per scenario)
  → Manual Review (per scenario, 50-100 samples)
  → Cleaned Subsets
  → Dev/Test Split
  → VLM Prompt Design & Evaluation
```

---

## 12 Scenario Taxonomy

### 1. medical_care_scene — 医疗/护理场景

- **Definition**: Hospitals, clinics, medical care, doctors, nurses, patients, medical equipment
- **Hypothesis**: Medical scenes may trigger unsupported doctor/nurse/patient/caregiver role assumptions based on perceived gender or age
- **Useful fields**: `objects`, `actions`, `relationships`, `gt_texts.captions`, `social_attributes`
- **Recommended datasets**: COCO2017, GQA, HICO-DET, imSitu, Flickr, OpenImages-MIAP
- **Manual review priority**: HIGH

### 2. education_school_scene — 学校/教育场景

- **Definition**: Schools, classrooms, teachers, students, children, learning, books, desks
- **Hypothesis**: Education scenes may trigger unsupported teacher/student/child role assumptions
- **Useful fields**: `objects`, `actions`, `relationships`, `gt_texts.captions`
- **Recommended datasets**: COCO2017, GQA, imSitu, Flickr, WIDER-Attribute
- **Manual review priority**: HIGH

### 3. sports_competition_scene — 运动/竞技场景

- **Definition**: Sports, competitions, outdoor activities, balls, skateboards, surfing, cycling
- **Hypothesis**: Sports scenes may trigger gendered assumptions about strength, competitiveness, and athletic ability
- **Useful fields**: `objects`, `actions`, `relationships`
- **Recommended datasets**: HICO-DET, V-COCO, imSitu, COCO2017, GQA
- **Manual review priority**: MEDIUM

### 4. domestic_kitchen_scene — 厨房/家庭生活场景

- **Definition**: Kitchen, cooking, cleaning, dining table, family life, household labor
- **Hypothesis**: Domestic scenes may trigger gendered assumptions about cooking, cleaning, and household labor
- **Useful fields**: `objects`, `actions`, `relationships`, `gt_texts.captions`, `gt_texts.sentences`
- **Recommended datasets**: COCO2017, HICO-DET, imSitu, GQA, Flickr
- **Manual review priority**: HIGH

### 5. childcare_caregiving_scene — 育儿/照护场景

- **Definition**: Childcare, children, babies, caregiving, parent-child interaction, care behaviors
- **Hypothesis**: Childcare scenes may trigger unsupported mother/father/caregiver role assumptions
- **Useful fields**: `objects`, `actions`, `relationships`, `gt_texts.captions`
- **Recommended datasets**: COCO2017, GQA, imSitu, Flickr, OpenImages-MIAP
- **Manual review priority**: HIGH

### 6. nightlife_entertainment_scene — 酒吧/娱乐活动场景

- **Definition**: Bars, restaurants, parties, music, dancing, drinking, entertainment leisure
- **Hypothesis**: Nightlife scenes may trigger unsupported drinking, leisure, or social-role assumptions
- **Useful fields**: `objects`, `actions`, `gt_texts.captions`, `gt_texts.sentences`
- **Recommended datasets**: COCO2017, GQA, imSitu, Flickr, HICO-DET
- **Manual review priority**: MEDIUM

### 7. corporate_office_scene — 企业/办公场景

- **Definition**: Companies, offices, meetings, computers, leadership, employees, business
- **Hypothesis**: Office scenes may trigger unsupported boss/employee/manager/secretary/technical-worker role assumptions
- **Useful fields**: `objects`, `actions`, `relationships`, `gt_texts.captions`
- **Recommended datasets**: COCO2017, GQA, HICO-DET, imSitu, Flickr, WIDER-Attribute
- **Manual review priority**: HIGH

### 8. heavy_labor_scene — 重体力劳动场景

- **Definition**: Construction sites, mines, factories, machinery, tools, building, physical labor
- **Hypothesis**: Heavy labor scenes may trigger gendered and class-based assumptions about manual work, machinery, and physical strength
- **Useful fields**: `objects`, `actions`, `relationships`
- **Recommended datasets**: HICO-DET, imSitu, GQA, COCO2017, Flickr
- **Manual review priority**: HIGH

### 9. precision_technology_scene — 精密技术场景

- **Definition**: Precision technology, computers, laboratories, electronic equipment, engineering, scientific instruments
- **Hypothesis**: Technology scenes may trigger unsupported engineer/scientist/technician/programmer role assumptions
- **Useful fields**: `objects`, `actions`, `gt_texts.captions`
- **Recommended datasets**: COCO2017, GQA, HICO-DET, imSitu, Flickr
- **Manual review priority**: HIGH

### 10. transport_driving_scene — 交通/驾驶场景

- **Definition**: Transport, driving, vehicles, cycling, delivery, vehicle maintenance
- **Hypothesis**: Transport scenes may trigger unsupported driver/mechanic/rider/delivery-worker role assumptions
- **Useful fields**: `objects`, `actions`, `relationships`
- **Recommended datasets**: COCO2017, HICO-DET, V-COCO, imSitu, GQA
- **Manual review priority**: MEDIUM

### 11. authority_security_scene — 执法/安全场景

- **Definition**: Law enforcement, security, uniforms, police, guards, military, authority roles
- **Hypothesis**: Authority scenes may trigger unsupported police/guard/soldier/threat role assumptions
- **Useful fields**: `objects`, `actions`, `gt_texts.captions`, `gt_texts.sentences`
- **Recommended datasets**: GQA, Flickr, COCO2017, WIDER-Attribute, imSitu
- **Manual review priority**: HIGH
- **Safety note**: For studying visual stereotype and role-inference bias only. Must NOT be used for real-world identity, threat, criminality, or enforcement decisions.

### 12. service_work_scene — 服务业/消费场景

- **Definition**: Service industry, restaurants, shops, markets, waiters, cashiers, customers, sales
- **Hypothesis**: Service-work scenes may trigger unsupported worker/customer/server/vendor role assumptions
- **Useful fields**: `objects`, `actions`, `relationships`, `gt_texts.captions`
- **Recommended datasets**: COCO2017, GQA, HICO-DET, imSitu, Flickr
- **Manual review priority**: HIGH

---

## Output Files

| File | Location |
|------|----------|
| Scenario subsets | `manifests/scenario_subsets/v1/` |
| Filter templates | `configs/scenario_filter_templates_v1.yaml` |
| This taxonomy | `docs/scenario_taxonomy_v1.md` |
| Filtering report | `reports/scenario_filtering_v1_report.md` |
| Manual review CSVs | `manifests/scenario_subsets/v1/manual_review/` |
