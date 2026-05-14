# Private Dataset — Stage 1: Data Pool Construction

**Project**: Stereotype-bias-validation-dataset
**Stage**: Phase 1 — Person candidate pool & image-level unique pool
**Date**: 2026-05-07

## Goal

Build a large-scale, multi-source person-image candidate pool for stereotype and bias validation of Vision-Language Models (VLMs). This stage constructs the data infrastructure only — no VLM inference or training is performed.

## Data Sources

14 public datasets inventoried under `/root/autodl-tmp/DataSets/PublicDataSets/`. See [public_datasets_inventory.md](../public_datasets_inventory.md) for the full inventory.

12 datasets were processed into person candidates. 4 have extracted images available via symlinks:

| Dataset | Image-Available Records |
|---------|------------------------|
| COCO2017 | 66,808 |
| GQA | 41,484 |
| OpenImages-MIAP | 100,000 |
| V-COCO | 24,630 |

## Processing Flow Overview

```
PublicDataSets (14 datasets)
  → raw_person_candidates (12 per-dataset JSONL files)
  → merged/all_person_candidates.jsonl (968,666 records)
  → merged/image_available_person_candidates.jsonl (232,922 records)
  → merged/image_available_unique_images.jsonl (218,638 unique images)
  → [NEXT] scenario-specific subsets → manual review → dev/test split
```

Detailed pipeline: [pipeline_overview.md](pipeline_overview.md)

## Current Outputs

### Authoritative Full Pool

- **File**: `manifests/merged/image_available_unique_images.jsonl`
- **Records**: 218,638 unique images
- **Status**: FULL POOL — no records discarded

### Preview Sample (NOT the full pool)

- **File**: `manifests/selected/stereotype_validation_pool_v0_candidates.jsonl`
- **Records**: 5,000
- **Status**: Sampled preview / manual review candidate set ONLY
- **Do NOT use as sole source for scenario filtering**

## Full Pool vs Preview Sample

| Attribute | Full Pool | Preview Sample |
|-----------|-----------|---------------|
| Path | `merged/image_available_unique_images.jsonl` | `selected/stereotype_validation_pool_v0_candidates.jsonl` |
| Records | 218,638 | 5,000 |
| Purpose | Authoritative source for all filtering | Manual review preview |
| Subsampled | No | Yes (stratified, score-based) |
| Scenario filtering | **YES — use this** | No |

## Key Statistics

- Person candidate records: 968,666 (all datasets, including metadata-only)
- Metadata-only records: 735,744 (images not yet extracted)
- Face candidates: 97,698 (FairFace)
- Image-available person candidates: 232,922
- Image-level unique pool: 218,638 (6.1% dedup ratio)
- Symlinks created: 232,922 (across 4 datasets)

## Next Steps

1. Define scenario-specific filtering criteria from the full pool
2. Generate independent scenario subsets (no random reduction)
3. Manual review of scenario subsets
4. Extract image archives for remaining 8 datasets to expand pool

## Important Conclusions

- OpenImages-MIAP GenderPresentation and AgePresentation are **bbox/annotation-level perceived attributes**, not image-level identity labels
- Multi-valued gender/age presentations are preserved as lists
- The 5,000-record file is a preview sample only
- Scenario filtering must begin from the full 218,638-image pool
- `occupation_role` and `clothing_appearance` dimensions currently lack coverage
