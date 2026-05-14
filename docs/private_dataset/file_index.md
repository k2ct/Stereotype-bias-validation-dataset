# File Index

**Project**: Stereotype-bias-validation-dataset — Phase 1 outputs
**Private root**: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0`

## Raw Person Candidates (`manifests/raw_person_candidates/`)

Per-dataset person candidate JSONL files. Each record is a person annotation instance (bbox, action, face, etc.).

| File | Records | Image-Available | Metadata-Only |
|------|---------|-----------------|---------------|
| `coco2017_person_candidates.jsonl` | 66,808 | Yes (66,808) | No |
| `gqa_person_candidates.jsonl` | 41,484 | Yes (41,484) | No |
| `openimages_miap_person_candidates.jsonl` | 100,000 | Yes (100,000) | No |
| `v_coco_person_candidates.jsonl` | 639,880 | Yes (24,630 deduped) | No |
| `coco2014_person_candidates.jsonl` | 66,808 | No | Yes |
| `fairface_person_candidates.jsonl` | 97,698 | No | Yes |
| `flickr_person_candidates.jsonl` | 29,952 | No | Yes |
| `hico_det_person_candidates.jsonl` | 601 | No | Yes |
| `imsitu_person_candidates.jsonl` | 126,102 | No | Yes |
| `visualgenome_person_candidates.jsonl` | 53,482 | No | Yes |
| `vqa_person_candidates.jsonl` | 361,085 | No | Yes |
| `wider_attribute_person_candidates.jsonl` | 16 | No | Yes |

Note: V-COCO raw has 639,880 records (per action-instance); deduped to 24,630 unique images.

## Merged Manifests (`manifests/merged/`)

| File | Records | Full Pool? | Sample? | Use for VLM? | Purpose |
|------|---------|-----------|---------|-------------|---------|
| `all_person_candidates.jsonl` | 968,666 | Yes | No | Partial (232K have images) | All person candidates from all datasets |
| `all_metadata_only_candidates.jsonl` | 735,744 | Yes | No | No (no images) | Records where images are not yet available |
| `all_face_candidates.jsonl` | 97,698 | Yes | No | No (no images) | FairFace candidates |
| `image_available_person_candidates.jsonl` | 232,922 | Yes | No | Yes | Person candidates with available images |
| **`image_available_unique_images.jsonl`** | **218,638** | **YES (AUTHORITATIVE)** | **No** | **YES** | **Full image-level dedup pool** |
| `image_available_unique_images_sample.csv` | 5,000 | No | Yes | No | Human preview CSV only |

## Selected Candidates (`manifests/selected/`)

| File | Records | Full Pool? | Sample? | Purpose |
|------|---------|-----------|---------|---------|
| `stereotype_validation_pool_v0_candidates.jsonl` | 5,000 | No | Yes | **Preview / manual review sample ONLY** |
| `stereotype_validation_pool_v0_candidates.csv` | 5,000 | No | Yes | CSV version of above |

**Important**: The 5,000-record file is NOT the full candidate pool. It is a stratified, score-based sample for initial manual review. Scenario-based filtering must use `image_available_unique_images.jsonl`.

## Symlinks (`images/symlinks/`)

| Directory | Symlink Count | Status |
|-----------|--------------|--------|
| `COCO2017/` | 66,808 | Available |
| `GQA/` | 41,484 | Available |
| `OpenImages-MIAP/` | 100,000 | Available |
| `V-COCO/` | 24,630 | Available |
| `COCO2014/` | 0 | Images not extracted |
| `FairFace/` | 0 | Images not extracted |
| `Flickr/` | 0 | Images not extracted |
| `HICO-DET/` | 0 | Images not extracted |
| `VisualGenome/` | 0 | Images not extracted |
| `VQA/` | 0 | Depends on COCO images |
| `WIDER-Attribute/` | 0 | Images not extracted |
| `imSitu/` | 0 | Images not extracted |
| **Total** | **232,922** | |

## Reports (`reports/`)

| File | Content |
|------|---------|
| `person_candidate_stats.md` | Per-dataset person candidate statistics |
| `processing_status.md` | Processing status for all 12 datasets |
| `post_merge_quality_check.md` | Quality check on merged manifests |
| `gqa_incremental_update_report.md` | GQA incremental addition report |
| `openimages_miap_incremental_update_report.md` | OpenImages-MIAP incremental addition report |
| `image_level_pool_report.md` | Image-level dedup report |
| `stereotype_validation_pool_v0_candidate_report.md` | Preview candidate pool report |
| `image_available_unique_pool_full_report.md` | Full pool verification and field index |

## Configs (`configs/`)

| File | Purpose |
|------|---------|
| `dataset_registry.yaml` | Dataset paths and configuration |
| `person_keywords.yaml` | Person-related keyword definitions |
| `stereotype_dimensions.yaml` | Stereotype dimension definitions |

## Logs (`logs/`)

| Directory | Purpose |
|-----------|---------|
| `logs/progress/` | Per-dataset progress/checkpoint files for resume support |
