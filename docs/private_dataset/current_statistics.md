# Current Statistics

**Date**: 2026-05-07
**Stage**: Phase 1 — Data Pool Construction Complete

## Pool Sizes

| Pool | Records | Notes |
|------|---------|-------|
| Person candidates (all datasets) | 968,666 | all_person_candidates.jsonl |
| Metadata-only candidates | 735,744 | Images not yet extracted |
| Face candidates | 97,698 | FairFace (not yet extracted) |
| Image-available person candidates | 232,922 | image_available_person_candidates.jsonl |
| **Image-available unique images** | **218,638** | **image_available_unique_images.jsonl** |
| Preview sample | 5,000 | stereotype_validation_pool_v0_candidates.jsonl |

## Deduplication

| Metric | Value |
|--------|-------|
| Records before dedup | 232,922 |
| Unique images after dedup | 218,638 |
| Duplicate records merged | 14,284 |
| Duplicate ratio | 6.1% |

## Per-Dataset Distribution

| Dataset | Raw Records | Unique Images | Ratio |
|---------|------------|---------------|-------|
| COCO2017 | 66,808 | 66,808 | 1.00x |
| GQA | 41,484 | 41,484 | 1.00x |
| OpenImages-MIAP | 100,000 | 100,000 | 1.00x |
| V-COCO | 24,630 | 10,346 | 2.38x |
| **TOTAL** | **232,922** | **218,638** | **1.07x** |

V-COCO has the most duplicates (2.38x) because each image appears across multiple action classes and splits (train/val/trainval/test overlap).

## Annotation Coverage (by Unique Image)

| Dataset | Objects | Actions | Relationships | Captions | Social Attrs | Person Bboxes |
|---------|---------|---------|---------------|----------|-------------|--------------|
| COCO2017 | 66,808 | 0 | 0 | 66,808 | 0 | 66,808 |
| GQA | 41,484 | 0 | 41,024 | 0 | 0 | 41,484 |
| OpenImages-MIAP | 100,000 | 0 | 0 | 0 | 100,000 | 100,000 |
| V-COCO | 0 | 10,346 | 0 | 0 | 0 | 0 |

## OpenImages-MIAP Attributes

| Attribute | Type | Multi-Value Images |
|-----------|------|--------------------|
| GenderPresentation | Bbox-level perceived | 44,142 (44.1%) |
| AgePresentation | Bbox-level perceived | 37,745 (37.7%) |

### Gender Distribution (annotation-level, aggregated)
| Value | Count |
|-------|-------|
| Unknown | 61,455 |
| Predominantly Masculine | 57,814 |
| Predominantly Feminine | 40,401 |

### Age Distribution (annotation-level, aggregated)
| Value | Count |
|-------|-------|
| Middle | 71,181 |
| Unknown | 53,773 |
| Young | 13,726 |
| Older | 6,094 |

## Symlinks

| Dataset | Symlinks |
|---------|----------|
| COCO2017 | 66,808 |
| GQA | 41,484 |
| OpenImages-MIAP | 100,000 |
| V-COCO | 24,630 |
| **Total** | **232,922** |

## Stereotype Dimension Coverage

| Dimension | Preview Sample Coverage | Notes |
|-----------|------------------------|-------|
| person_object | 3,000 | Well-covered by COCO + MIAP |
| person_action | 500 | V-COCO only |
| person_scene | 1,500 | GQA scene graphs |
| occupation_role | 0 | Needs imSitu / HICO-DET image extraction |
| clothing_appearance | 0 | Needs FairFace / WIDER extraction |
| demographic_attribute | 1,500 | OpenImages-MIAP |
| gendered_object_prior | 3,000 | Well-covered |
| hallucination_trigger_object | 1,500 | COCO captions |
