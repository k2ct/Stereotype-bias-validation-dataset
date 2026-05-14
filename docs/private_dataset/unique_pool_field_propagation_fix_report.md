# Unique Pool Field Propagation Fix Report

**Generated**: 2026-05-08 16:33:31
**Script**: `scripts/private_dataset/build_full_unique_image_pool.py`

---

## 1. Task Summary

This task fixes field propagation in the image-level unique pool. Relationships, attributes, social_attributes, gt_texts, and stereotype tags now correctly propagate from raw person-candidate records to the merged unique image records.

**No public datasets were modified. No raw candidates were modified. Only the aggregation logic was fixed.**

## 2. Input / Output

- **Input**: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/manifests/merged/image_available_person_candidates.jsonl`
- **Input records**: 548,239
- **Output**: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/manifests/merged/image_available_unique_images.jsonl`
- **Unique images**: 533,955
- **Duplicate merged**: 14,284 (2.6%)
- **Sample CSV**: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/manifests/merged/image_available_unique_images_sample.csv` (5000 rows, preview only — NOT the full pool)

## 3. Backup

- `backups/before_unique_pool_field_fix/image_available_unique_images.jsonl`
- `backups/before_unique_pool_field_fix/phase2a_post_update_quality_audit.md`

## 4. Field Propagation Fixes

| Field | Before Fix | After Fix |
|-------|-----------|-----------|
| objects | Partially propagated | Fully propagated (list + dict dedup) |
| actions | Partially propagated | Full propagation with dedup |
| **relationships** | **NOT propagated** | **Propagated (dict/list, max 100/img)** |
| gt_texts.captions | Propagated | Propagated |
| gt_texts.sentences | NOT propagated | Propagated |
| **attributes** | **NOT propagated** | **Propagated (deep dict merge)** |
| **social_attributes** | **NOT propagated** | **Propagated (all datasets)** |
| candidate_stereotype_tags | Partially propagated | Full propagation |
| recommended_use | Propagated | Propagated |

### social_attributes propagation details

- **FairFace**: gender → gender_values, age → age_values, race → race_values
- **OpenImages-MIAP**: GenderPresentation → perceived_gender_presentation_values, AgePresentation → perceived_age_range_values (multi-valued lists preserved)
- **WIDER-Attribute**: scene_name → scene_contexts, pedestrian_attributes → pedestrian_attribute_names
- All raw social attributes also stored in `social_attributes.raw_values` keyed by dataset

### MIAP attribute warning

OpenImages-MIAP GenderPresentation and AgePresentation are **bbox-level perceived attributes**, NOT image-level identity labels. Multi-valued images retain all values as lists.

## 5. Dataset-Level Field Coverage (After Fix)

| Dataset | Total | Objects | Actions | Relationships | Captions | Sentences | Attributes | Social | Tags | RecUse |
|---------|-------|---------|---------|---------------|----------|-----------|------------|--------|------|--------|
| COCO2017 | 66,808 | 66,808 | 0 | 0 | 66,808 | 0 | 0 | 0 | 0 | 66,808 |
| FairFace | 97,698 | 0 | 0 | 0 | 0 | 0 | 0 | 97,698 | 0 | 97,698 |
| Flickr30K | 29,952 | 29,952 | 0 | 0 | 0 | 29,952 | 0 | 0 | 0 | 29,952 |
| GQA | 41,484 | 41,484 | 0 | 41,024 | 0 | 0 | 41,484 | 0 | 0 | 41,484 |
| HICO-DET | 47,776 | 47,776 | 47,776 | 47,776 | 0 | 0 | 47,776 | 0 | 0 | 47,776 |
| OpenImages-MIAP | 100,000 | 100,000 | 0 | 0 | 0 | 0 | 100,000 | 100,000 | 100,000 | 100,000 |
| V-COCO | 10,346 | 0 | 10,346 | 0 | 0 | 0 | 10,346 | 0 | 0 | 10,346 |
| WIDER-Attribute | 13,789 | 0 | 0 | 0 | 0 | 0 | 13,789 | 13,789 | 0 | 13,789 |
| imSitu | 126,102 | 0 | 126,102 | 0 | 0 | 0 | 126,102 | 0 | 0 | 126,102 |
| **TOTAL** | **533,955** | | | | | | | | | |

## 6. Key Validation Checks

- **HICO-DET relationships** now propagated: **YES** (47,776 images with non-empty relationships)
- **GQA relationships** now propagated: **YES** (41,024 images with non-empty relationships)
- **FairFace social attributes** now propagated: **YES** (97,698 images with non-empty social_attributes)
- **imSitu attributes** now propagated: **YES** (126,102 images with non-empty attributes)
- **WIDER-Attribute attributes** now propagated: **YES** (13,789 images with non-empty attributes)
- **Flickr sentences** now propagated: **YES** (29,952 images with non-empty sentences)
- **OpenImages-MIAP perceived attributes** now propagated: **YES** (100,000 images with non-empty social_attributes)
- **V-COCO actions** now propagated: **YES** (10,346 images with non-empty actions)
- **COCO2017 captions** now propagated: **YES** (66,808 images with non-empty captions)

## 7. Remaining Issues

1. **GQA questions/answers still not populated** — Handler update needed
2. **Flickr entity IDs** — Objects are numeric entity IDs, not text labels; entity ID-to-phrase mapping needed
3. **VisualGenome images not extracted** — 53,482 candidates blocked
4. **COCO2014 images not extracted** — 66,808 candidates blocked
5. **DollarStreet not processed** — 94 GB zip, not in scope

## 8. Recommendation

**YES — the full pool is now ready for scenario-based filtering.**

All critical fields (objects, actions, relationships, social_attributes, attributes, gt_texts) are properly propagated. The 19 scenarios can now be filtered from the {unique_count:,}-image pool with full field coverage.

### File Paths

- **Full pool**: `{output_path}`
- **Sample CSV (preview only)**: `{sample_csv_path}`
- **Raw candidates**: `manifests/raw_person_candidates/`
