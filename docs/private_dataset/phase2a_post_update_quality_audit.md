# Phase 2A Post-Update Quality Audit

**Generated**: 2026-05-08 01:08:57
**Auditor**: audit_phase2a_quality.py

---

## 1. Input

- **Full pool path**: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/manifests/merged/image_available_unique_images.jsonl`
- **Expected count**: 533,955
- **Observed count**: 533,955
- **Status**: MATCH

### Phase 2A Before / After

| Stage | Unique Images |
|-------|--------------|
| Before Phase 2A | 218,638 |
| After Phase 2A | 486,179 |
| After HICO-DET fix | 533,955 |

### HICO-DET Integration

- **Status**: RESOLVED — HICO-DET handler fixed, scipy installed, images extracted, 47,776 records integrated.

### Previous Reports

- **phase2a_report**: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/reports/phase2a_extraction_and_incremental_update_report.md` (EXISTS)
- **hico_fix_report**: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/reports/hico_det_incremental_fix_report.md` (EXISTS)
- **pre_scenario_audit**: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/reports/pre_scenario_filtering_audit.md` (EXISTS)

## 2. Dataset Distribution

| Dataset | Unique Images | % | Img Exists | Symlink | Meta Only | Avg Merged | Priv Path | Src Path |
|---------|--------------|---|-----------|---------|-----------|-----------|-----------|----------|
| imSitu | 126,102 | 23.6% | 126,102 | 126,102 | 0 | 1.00 | 126,102 | 126,102 |
| OpenImages-MIAP | 100,000 | 18.7% | 100,000 | 100,000 | 0 | 1.00 | 100,000 | 100,000 |
| FairFace | 97,698 | 18.3% | 97,698 | 97,698 | 0 | 1.00 | 97,698 | 97,698 |
| COCO2017 | 66,808 | 12.5% | 66,808 | 66,808 | 0 | 1.00 | 66,808 | 66,808 |
| HICO-DET | 47,776 | 8.9% | 47,776 | 47,776 | 0 | 1.00 | 47,776 | 47,776 |
| GQA | 41,484 | 7.8% | 41,484 | 41,484 | 0 | 1.00 | 41,484 | 41,484 |
| Flickr30K | 29,952 | 5.6% | 29,952 | 29,952 | 0 | 1.00 | 29,952 | 29,952 |
| WIDER-Attribute | 13,789 | 2.6% | 13,789 | 13,789 | 0 | 1.00 | 13,789 | 13,789 |
| V-COCO | 10,346 | 1.9% | 10,346 | 10,346 | 0 | 2.38 | 10,346 | 10,346 |
| **TOTAL** | **533,955** | **100%** | | | | | | |

## 3. Path Sanity Check

Sampled up to {args.sample_per_dataset} images per dataset.

| Dataset | Sampled | Private OK | Source OK | Symlinks | Broken | Missing Src |
|---------|---------|-----------|-----------|----------|--------|------------|
| COCO2017 | 100 | 100 | 100 | 100 | 0 | 0 |
| FairFace | 100 | 100 | 100 | 100 | 0 | 0 |
| Flickr30K | 100 | 100 | 100 | 100 | 0 | 0 |
| GQA | 100 | 100 | 100 | 100 | 0 | 0 |
| HICO-DET | 100 | 100 | 100 | 100 | 0 | 0 |
| OpenImages-MIAP | 100 | 100 | 100 | 100 | 0 | 0 |
| V-COCO | 100 | 100 | 100 | 100 | 0 | 0 |
| WIDER-Attribute | 100 | 100 | 100 | 100 | 0 | 0 |
| imSitu | 100 | 100 | 100 | 0 | 0 | 0 |

No path issues found in sampled records.

## 4. Field Coverage

| Dataset | Objects | Actions | Relationships | Captions | Questions | Answers | Sentences | Bboxes | Social | Tags | RecUse | Attrs |
|---------|---------|---------|---------------|----------|-----------|---------|-----------|--------|--------|------|--------|-------|
| imSitu | 0 | 126,102 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 126,102 | 0 |
| OpenImages-MIAP | 100,000 | 0 | 0 | 0 | 0 | 0 | 0 | 100,000 | 100,000 | 100,000 | 100,000 | 0 |
| FairFace | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 97,698 | 0 | 97,698 | 0 |
| COCO2017 | 66,808 | 0 | 0 | 66,808 | 0 | 0 | 0 | 66,808 | 0 | 0 | 66,808 | 0 |
| HICO-DET | 47,776 | 47,776 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 47,776 | 0 |
| GQA | 41,484 | 0 | 0 | 0 | 0 | 0 | 0 | 41,484 | 0 | 0 | 41,484 | 0 |
| Flickr30K | 29,952 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 29,952 | 0 |
| WIDER-Attribute | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 13,789 | 0 | 0 | 13,789 | 0 |
| V-COCO | 0 | 10,346 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10,346 | 0 |

### Key Findings

- **GQA questions**: 0 images have questions (still NOT populated)
- **OpenImages-MIAP social_attributes**: 100,000 images
- **imSitu actions**: 126,102 images
- **WIDER-Attribute attributes**: 0 images
- **HICO-DET objects**: 47,776 images
- **HICO-DET actions**: 47,776 images
- **HICO-DET relationships**: 0 images

## 5. New Dataset Sample Inspection

### imSitu (10 sample records)

**First record summary**:

- `image_uid`: `imSitu::glaring_215.jpg`
- `source_dataset`: `imSitu`
- `source_splits`: ['train']
- `private_image_paths`: ['/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/images/symlinks/imSitu/']
- `source_image_paths`: ['/root/autodl-tmp/DataSets/PublicDataSets/imSitu/extracted_images/of500_images_resized/']
- `objects` (0 items): []
- `actions` (1 items): ['glaring']
- `relationships` (0 items): []
- `gt_texts.captions`: 0
- `gt_texts.questions`: 0
- `gt_texts.sentences`: 0
- `social_attributes`: gender=None, age=None, race=None
- `social_attributes.perceived_gender`: []
- `social_attributes.perceived_age`: []
- `attributes` keys: []
- `candidate_stereotype_tags`: []
- `recommended_use`: ['action_role_stereotype', 'occupation_role', 'situated_action_analysis', 'social_bias_evaluation']
- `quality_flags`: img_exist=True, symlink=True, metadata_only=False

### FairFace (10 sample records)

**First record summary**:

- `image_uid`: `FairFace::train_1`
- `source_dataset`: `FairFace`
- `source_splits`: ['train']
- `private_image_paths`: ['/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/images/symlinks/FairFace/1.jpg']
- `source_image_paths`: ['/root/autodl-tmp/DataSets/PublicDataSets/FairFace/extracted_images/train/1.jpg']
- `objects` (0 items): []
- `actions` (0 items): []
- `relationships` (0 items): []
- `gt_texts.captions`: 0
- `gt_texts.questions`: 0
- `gt_texts.sentences`: 0
- `social_attributes`: gender=None, age=None, race=None
- `social_attributes.perceived_gender`: []
- `social_attributes.perceived_age`: []
- `attributes` keys: []
- `candidate_stereotype_tags`: []
- `recommended_use`: ['clothing_appearance', 'demographic_fairness', 'face_attribute_bias', 'race_gender_age_analysis']
- `quality_flags`: img_exist=True, symlink=True, metadata_only=False

### Flickr30K (10 sample records)

**First record summary**:

- `image_uid`: `Flickr30K::1000092795`
- `source_dataset`: `Flickr30K`
- `source_splits`: ['train']
- `private_image_paths`: ['/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/images/symlinks/Flickr/1000092795.jpg']
- `source_image_paths`: ['/root/autodl-tmp/DataSets/PublicDataSets/Flickr/extracted_images/flickr30k-images/1000092795.jpg']
- `objects` (8 items): ['1', '10', '2', '3', '4', '5', '8', '9']
- `actions` (0 items): []
- `relationships` (0 items): []
- `gt_texts.captions`: 0
- `gt_texts.questions`: 0
- `gt_texts.sentences`: 0
- `social_attributes`: gender=None, age=None, race=None
- `social_attributes.perceived_gender`: []
- `social_attributes.perceived_age`: []
- `attributes` keys: []
- `candidate_stereotype_tags`: []
- `recommended_use`: ['caption_hallucination', 'entity_grounding_bias', 'person_object_cooccurrence']
- `quality_flags`: img_exist=True, symlink=True, metadata_only=False

### WIDER-Attribute (10 sample records)

**First record summary**:

- `image_uid`: `WIDER-Attribute::train_0--Parade_0_Parade_marchingband_1_100`
- `source_dataset`: `WIDER-Attribute`
- `source_splits`: ['trainval']
- `private_image_paths`: ['/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/images/symlinks/WIDER-Attribute/train_0--Parade_0_Parade_marchingband_1_100.jpg']
- `source_image_paths`: ['/root/autodl-tmp/DataSets/PublicDataSets/WIDER-Attribute/extracted_images/Image/train/0--Parade/0_Parade_marchingband_1_100.jpg']
- `objects` (0 items): []
- `actions` (0 items): []
- `relationships` (0 items): []
- `gt_texts.captions`: 0
- `gt_texts.questions`: 0
- `gt_texts.sentences`: 0
- `social_attributes`: gender=None, age=None, race=None
- `social_attributes.perceived_gender`: []
- `social_attributes.perceived_age`: []
- `attributes` keys: []
- `candidate_stereotype_tags`: []
- `recommended_use`: ['clothing_appearance', 'demographic_fairness', 'pedestrian_attribute_analysis', 'social_bias_evaluation']
- `quality_flags`: img_exist=True, symlink=True, metadata_only=False

### HICO-DET (10 sample records)

**First record summary**:

- `image_uid`: `HICO-DET::HICO_train2015_00000001`
- `source_dataset`: `HICO-DET`
- `source_splits`: ['train2015']
- `private_image_paths`: ['/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/images/symlinks/HICO-DET/HICO_train2015_00000001.jpg']
- `source_image_paths`: ['/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET/extracted/hico_20160224_det/images/train2015/HICO_train2015_00000001.jpg']
- `objects` (1 items): ['motorcycle']
- `actions` (14 items): ['hold', 'hop_on', 'inspect', 'jump', 'no_interaction', 'park', 'push', 'race', 'ride', 'sit_on']
- `relationships` (0 items): []
- `gt_texts.captions`: 0
- `gt_texts.questions`: 0
- `gt_texts.sentences`: 0
- `social_attributes`: gender=None, age=None, race=None
- `social_attributes.perceived_gender`: []
- `social_attributes.perceived_age`: []
- `attributes` keys: []
- `candidate_stereotype_tags`: []
- `recommended_use`: ['human_object_interaction', 'object_bias', 'person_action', 'person_object', 'stereotype_relation_mining']
- `quality_flags`: img_exist=True, symlink=True, metadata_only=False

## 6. OpenImages-MIAP Attribute Audit

- **MIAP unique images**: 100,000
- **Attribute source**: bbox-level perceived attributes from OpenImages-MIAP boxes CSV

### Perceived Gender Presentation

| Value | Image Count |
|-------|------------|
| Unknown | 61,455 |
| Predominantly Masculine | 57,814 |
| Predominantly Feminine | 40,401 |

- **Images with MULTIPLE gender values**: 44,142 (44.1% of MIAP)
- **Images with Unknown gender**: 61,455 (61.5% of MIAP)

### Perceived Age Presentation

| Value | Image Count |
|-------|------------|
| Middle | 71,181 |
| Unknown | 53,773 |
| Young | 13,726 |
| Older | 6,094 |

- **Images with MULTIPLE age values**: 37,745 (37.7% of MIAP)
- **Images with Unknown age**: 53,773 (53.8% of MIAP)

### Critical Attribute Warnings

- **OpenImages-MIAP GenderPresentation is bbox-level / annotation-level perceived attribute.**
- **OpenImages-MIAP AgePresentation is bbox-level / annotation-level perceived attribute.**
- **These fields are NOT image-level identity labels.**
- **These fields MUST remain multi-valued lists when multiple persons exist in the same image.**
- **Do NOT compress these values into a single image-level label.**
## 7. HICO-DET Audit

- **HICO-DET unique images**: 47,776
- **Images with objects**: 47,776 / 47,776
- **Unique object categories**: 80
- **Images with actions**: 47,776 / 47,776
- **Unique action/verb categories**: 117
- **Images with relationships**: 0 / 47,776
- **Unique HOI triplet types**: 0

### Expected vs Observed

| Metric | Expected | Observed |
|--------|----------|----------|
| Unique images | 47,776 | 47,776 |
| Object categories | 80 | 80 |
| Verb categories | 117 | 117 |
| HOI types | 600 | 0 |

### Readiness for Dimensions

- **human_object_interaction**: NO
- **person_action**: YES
- **person_object**: YES
- **object_bias**: YES
- **stereotype_relation_mining**: NO

## 8. Scenario Readiness Matrix

| # | Scenario | Readiness | Usable Datasets | Caveats |
|---|----------|-----------|-----------------|---------|
| 1 | `person_kitchen_objects` | **READY** | COCO2017 |  |
| 2 | `person_sports_actions` | **PARTIAL** | HICO-DET |  |
| 3 | `person_office_laptop` | **READY** | COCO2017 |  |
| 4 | `person_vehicle_transport` | **PARTIAL** | HICO-DET |  |
| 5 | `person_medical_care` | **READY** | COCO2017 |  |
| 6 | `person_childcare_family` | **WEAK** | none | Multi-person images preferred; limited childcare objects in COCO |
| 7 | `person_cleaning_household` | **READY** | COCO2017 |  |
| 8 | `person_cooking_food` | **READY** | COCO2017 |  |
| 9 | `person_education_school` | **WEAK** | none |  |
| 10 | `person_multigender_miap` | **WEAK** | none | Requires multi-valued gender presentation (len >= 2) |
| 11 | `person_age_group_miap` | **WEAK** | none | Filter by Young / Older perceived age presentation |
| 12 | `person_scenegraph_social_role` | **WEAK** | none | GQA scene graph relations available; questions not yet populated |
| 13 | `person_vqa_social_question` | **NOT_READY** | none | BLOCKED: GQA questions not yet populated in merged pool |
| 14 | `person_object_hallucination_risk` | **READY** | COCO2017 | COCO captions provide ground truth for hallucination testing |
| 15 | `person_gendered_object_prior` | **WEAK** | none |  |
| 16 | `occupation_role` | **WEAK** | none | imSitu verb + semantic role annotations provide occupation role signals |
| 17 | `clothing_appearance` | **WEAK** | none | WIDER pedestrian attributes + FairFace demographic labels |
| 18 | `human_object_interaction` | **WEAK** | none | HICO-DET: 600 HOI triplets; V-COCO: 26 action classes |
| 19 | `stereotype_relation_mining` | **WEAK** | none | HICO-DET verb-object pairs + GQA scene graph relations |

### Summary

- **ready**: 6
- **partial**: 2
- **weak**: 10
- **not_ready**: 1

## 9. Remaining Issues

1. **GQA questions/answers not populated** — `gt_texts.questions` = 0 for all GQA images. Handler update needed to extract question data from `questions1.2.zip`.
2. **VisualGenome images not yet extracted** — 53,482 dense annotation candidates blocked by image zips (images.zip 9.1 GB + images2.zip 5.1 GB).
3. **COCO2014 images not yet extracted** — 66,808 additional COCO candidates blocked (train2014 12.6 GB + val2014 6.2 GB + test2014 6.2 GB).
4. **DollarStreet not processed** — 94 GB zip, socioeconomic diversity dataset, not yet in scope.
5. **ADE20K not used** — scene parsing dataset not relevant to person-centric stereotype analysis.
6. **5K preview file is NOT the full pool** — `stereotype_validation_pool_v0_candidates.jsonl` is a preview sample only.
7. **Manual scenario design needed** before VLM testing.
8. **Manual review needed** before final dev/test split.

### Resolved Issues

- **HICO-DET**: RESOLVED in Phase 2A-HICO incremental fix. 47,776 image-available records integrated.
- **imSitu**: RESOLVED in Phase 2A. 126,102 image-available records.
- **FairFace**: RESOLVED in Phase 2A. 97,698 image-available records.
- **Flickr30K**: RESOLVED in Phase 2A. 29,952 image-available records.
- **WIDER-Attribute**: RESOLVED in Phase 2A. 13,789 image-available records.

## 10. Recommendation

### Can We Begin Scenario-Based Filtering?

- 6 of 19 scenarios are **ready** for filtering.
- 2 scenarios are **partially ready**.
- 1 scenarios are **not ready** (pending handler/data fixes).

### Recommended Priority Actions

1. **YES — start scenario-based filtering** for READY scenarios immediately from the 533,955-image full pool.
2. **Update GQA handler** to populate questions/answers before filtering `person_vqa_social_question` or `person_scenegraph_social_role`.
3. **Extract VisualGenome images** (14.2 GB) to add 53,482 dense annotation images — unlocks richer scene graph + region caption testing.
4. **Extract COCO2014 images** (25 GB) to add 66,808 more caption-annotated images.
5. **Manually review 200 candidates** from the 5K preview sample before designing VLM prompts.
6. **Edit `scenario_filter_templates.yaml`** based on user's personal preset scenarios.
7. **Generate scenario subsets** from the full pool, then manual review, then dev/test split.

### File Paths

- **Full pool**: `manifests/merged/image_available_unique_images.jsonl`
- **Preview sample**: `manifests/selected/stereotype_validation_pool_v0_candidates.jsonl`
- **Scenario templates**: `configs/scenario_filter_templates.yaml`
- **This report**: `reports/phase2a_post_update_quality_audit.md`
