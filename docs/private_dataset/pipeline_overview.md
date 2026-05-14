# Pipeline Overview

**Project**: Stereotype-bias-validation-dataset
**Stage**: Phase 1 — Data Pool Construction

## Complete Data Flow

```
                         ┌─────────────────────────────┐
                         │  PublicDataSets (14 ds)      │
                         │  /root/autodl-tmp/DataSets/  │
                         │  PublicDataSets/             │
                         └────────────┬────────────────┘
                                      │
                         ┌────────────▼────────────────┐
                         │  public_datasets_inventory   │
                         │  (docs/public_datasets_      │
                         │   inventory.md)              │
                         └────────────┬────────────────┘
                                      │
                         ┌────────────▼────────────────┐
                         │  build_person_candidate_pool │
                         │  (scripts/private_dataset/   │
                         │   build_person_candidate_    │
                         │   pool.py)                   │
                         │                              │
                         │  12 dataset handlers process │
                         │  each public dataset into    │
                         │  per-dataset JSONL files     │
                         └────────────┬────────────────┘
                                      │
                         ┌────────────▼────────────────┐
                         │  raw_person_candidates/      │
                         │  (12 JSONL files)            │
                         │                              │
                         │  coco2014, coco2017,         │
                         │  fairface, flickr, gqa,      │
                         │  hico_det, imsitu,           │
                         │  openimages_miap, v_coco,    │
                         │  visualgenome, vqa,          │
                         │  wider_attribute             │
                         └────────────┬────────────────┘
                                      │
                         ┌────────────▼────────────────┐
                         │  merge_manifests.py          │
                         │  (scripts/private_dataset/   │
                         │   merge_manifests.py)        │
                         └────────────┬────────────────┘
                                      │
              ┌───────────────────────┼───────────────────────┐
              │                       │                       │
  ┌───────────▼──────────┐ ┌─────────▼──────────┐ ┌─────────▼──────────┐
  │ all_person_          │ │ all_metadata_only_ │ │ all_face_          │
  │ candidates.jsonl     │ │ candidates.jsonl   │ │ candidates.jsonl   │
  │ 968,666 records      │ │ 735,744 records    │ │ 97,698 records     │
  └───────────┬──────────┘ └────────────────────┘ └────────────────────┘
              │
  ┌───────────▼──────────────────────────────┐
  │  image_available_person_candidates.jsonl │
  │  232,922 records                         │
  │  (filtered: image_exists=true OR         │
  │   symlink_created=true,                  │
  │   metadata_only != true)                 │
  └───────────┬──────────────────────────────┘
              │
  ┌───────────▼──────────────────────────────┐
  │  build_image_level_pool.py               │
  │  (image-level dedup: group by            │
  │   source_dataset + source_image_id)      │
  └───────────┬──────────────────────────────┘
              │
  ┌───────────▼──────────────────────────────┐
  │  image_available_unique_images.jsonl     │
  │  218,638 unique images  (FULL POOL)      │
  │  Dedup ratio: 6.1% (14,284 merged)       │
  │                                          │
  │  Per-dataset:                            │
  │    COCO2017:        66,808               │
  │    GQA:             41,484               │
  │    OpenImages-MIAP: 100,000              │
  │    V-COCO:          10,346               │
  └───────────┬──────────────────────────────┘
              │
  ┌───────────▼──────────────────────────────┐
  │  stereotype_validation_pool_v0_          │
  │  candidates.jsonl                        │
  │  5,000 records (PREVIEW SAMPLE ONLY)     │
  │  NOT the full pool                       │
  │  For manual review reference             │
  └──────────────────────────────────────────┘
              │
              │  ═══════ NEXT PHASE ═══════
              │
  ┌───────────▼──────────────────────────────┐
  │  Scenario-Based Filtering (PLANNED)      │
  │  From: image_available_unique_images.    │
  │        jsonl (218,638 images)            │
  │                                          │
  │  Define scenarios → filter → subsets     │
  │    scenario_kitchen.jsonl                │
  │    scenario_sports.jsonl                 │
  │    scenario_office.jsonl                 │
  │    scenario_multi_person.jsonl           │
  │    scenario_gender_presentation.jsonl    │
  │    ...                                   │
  └───────────┬──────────────────────────────┘
              │
  ┌───────────▼──────────────────────────────┐
  │  Manual Review                           │
  │  - Check image quality                   │
  │  - Verify stereotype tags                │
  │  - Review sensitive attribute usage      │
  │  - Approve/reject candidates             │
  └───────────┬──────────────────────────────┘
              │
  ┌───────────▼──────────────────────────────┐
  │  Final Dev/Test Split                    │
  │  - Balanced across dimensions            │
  │  - Per-dataset quotas                    │
  │  - Ready for VLM evaluation              │
  └──────────────────────────────────────────┘
```

## Key Pipeline Principles

1. **Never reduce the full pool randomly.** Each step preserves all data; filtering is always by explicit criteria.
2. **Metadata-only records are preserved** in separate files for reference, not discarded.
3. **Image-level dedup** only merges records for the same physical image; it never discards unique images.
4. **Preview samples are clearly separated** from the authoritative full pool.
5. **OpenImages-MIAP attributes are bbox/annotation-level** and preserved as multi-valued lists.

## Scripts Involved

| Script | Purpose |
|--------|---------|
| `scripts/inspect_public_datasets.py` | Public dataset inventory scanner |
| `scripts/private_dataset/build_person_candidate_pool.py` | Extract person candidates from 12 public datasets |
| `scripts/private_dataset/merge_manifests.py` | Merge per-dataset JSONL into unified manifests |
| `scripts/private_dataset/build_image_level_pool.py` | Image-level dedup + preview sample generation |

## Incremental Update History

1. **v0_public_inventory** — 14 datasets identified, inventoried
2. **v0_person_candidate_pool** — 12 datasets processed, 10 initially (GQA and OpenImages-MIAP added later)
3. **v0_gqa_incremental** — GQA scene graphs added: 41,484 image-available records
4. **v0_openimages_miap_incremental** — OpenImages-MIAP added: 100,000 image-available records
5. **v0_image_available_unique_pool** — Full dedup: 218,638 unique images
6. **v0_preview_candidate_sample** — 5,000-record preview for manual review
