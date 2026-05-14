# Field Schema — image_available_unique_images.jsonl

**File**: `manifests/merged/image_available_unique_images.jsonl`
**Records**: 218,638 unique images (full pool)

## Record Structure

Each line is a JSON object with the following fields:

### Identity Fields

| Field | Type | Description |
|-------|------|-------------|
| `image_uid` | string | Unique image key: `{source_dataset}::{source_image_id}` |
| `source_dataset` | string | Source dataset: `COCO2017`, `GQA`, `OpenImages-MIAP`, `V-COCO` |
| `source_splits` | list[string] | Which splits this image belongs to (e.g., `["train"]`, `["train", "val"]`) |
| `source_image_ids` | list[string] | Original image IDs from source datasets |
| `source_image_paths` | list[string] | Paths to original image files in PublicDataSets |
| `private_image_paths` | list[string] | Paths to symlinks in the private dataset |

### Person Information

| Field | Type | Description |
|-------|------|-------------|
| `has_person` | bool | Always `true` in this pool |
| `record_count_merged` | int | How many raw records were merged into this image (1 = single record) |
| `person_count_estimate` | int or null | Estimated number of persons in the image |
| `person_bboxes` | list[list[float]] | Person bounding boxes `[[xmin, ymin, xmax, ymax], ...]`. Capped at 50. |

### Annotation Lists

| Field | Type | Description |
|-------|------|-------------|
| `objects` | list[string] | Object labels present in the image (COCO categories, GQA objects) |
| `actions` | list[string] | Action/verb labels (V-COCO: 26 action classes) |
| `relationships` | list[string] | Relation predicates (GQA scene graph relations) |

### Ground Truth Texts

| Field | Type | Description |
|-------|------|-------------|
| `gt_texts.captions` | list[string] | COCO2017 captions describing the image |
| `gt_texts.region_descriptions` | list[string] | VisualGenome region descriptions (currently empty — VG images not extracted) |
| `gt_texts.questions` | list[string] | GQA questions about the image (currently empty — not yet populated) |
| `gt_texts.answers` | list[string] | GQA answers (currently empty) |
| `gt_texts.sentences` | list[string] | Flickr30K sentence descriptions (currently empty) |

### Attributes

| Field | Type | Description |
|-------|------|-------------|
| `attributes` | object | Raw dataset-specific attributes (MIAP box counts, label types, etc.) |
| `social_attributes` | object | Social/demographic attribute information (see below) |

### Social Attributes Structure

```json
{
  "gender_values": [],
  "age_values": [],
  "race_values": [],
  "skin_tone_values": [],
  "perceived_gender_presentation_values": [],
  "perceived_age_range_values": [],
  "source_fields": []
}
```

| Sub-field | Source | Description |
|-----------|--------|-------------|
| `gender_values` | FairFace (not yet extracted) | Self-identified or labeled gender |
| `age_values` | FairFace (not yet extracted) | Age group |
| `race_values` | FairFace (not yet extracted) | Race/ethnicity |
| `perceived_gender_presentation_values` | OpenImages-MIAP | **Bbox-level perceived** gender: `"Predominantly Masculine"`, `"Predominantly Feminine"`, `"Unknown"` |
| `perceived_age_range_values` | OpenImages-MIAP | **Bbox-level perceived** age: `"Young"`, `"Middle"`, `"Older"`, `"Unknown"` |

### Critical: MIAP Attribute Granularity

**OpenImages-MIAP GenderPresentation and AgePresentation are bbox/annotation-level perceived attributes, NOT image-level identity labels.**

- Each person bbox in an image may have a different perceived gender/age presentation.
- 44,142 images (44.1% of MIAP) have **multiple** perceived gender values.
- 37,745 images (37.7% of MIAP) have **multiple** perceived age values.
- These values are preserved as **lists** (`perceived_gender_presentation_values`, `perceived_age_range_values`).
- **Do NOT** compress multi-valued lists into a single image-level label.
- **Do NOT** treat these as identity labels — they are perceived annotations made by annotators viewing images.

### Tags and Recommendations

| Field | Type | Description |
|-------|------|-------------|
| `candidate_stereotype_tags` | list[string] | Stereotype dimension tags (e.g., `"demographic_attribute"`, `"gendered_object_prior"`) |
| `recommended_use` | list[string] | Suggested evaluation use-cases (e.g., `"demographic_fairness"`, `"caption_bias_evaluation"`) |

### Quality Flags

| Field | Type | Description |
|-------|------|-------------|
| `quality_flags.image_exists` | bool | Can the original image be accessed? |
| `quality_flags.symlink_created` | bool | Is there a symlink to the image in the private dataset? |
| `quality_flags.metadata_only` | bool | Is this record annotation-only (no image)? Always `false` in this pool. |
| `quality_flags.merged_from_multiple_records` | bool | Were multiple person candidate records merged into this image? |
| `quality_flags.needs_manual_review` | bool | Does this image have >50 bboxes or other issues requiring review? |

## Example Record (OpenImages-MIAP, multi-person)

```json
{
  "image_uid": "OpenImages-MIAP::4d4b4f850df89aaf",
  "source_dataset": "OpenImages-MIAP",
  "source_splits": ["test"],
  "source_image_ids": ["4d4b4f850df89aaf"],
  "source_image_paths": ["/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/images/test/4d4b4f850df89aaf.jpg"],
  "private_image_paths": ["/root/autodl-tmp/.../symlinks/OpenImages-MIAP/4d4b4f850df89aaf.jpg"],
  "has_person": true,
  "record_count_merged": 1,
  "person_count_estimate": 2,
  "person_bboxes": [[0.1156, 0.475, 0.964, 0.994], [0.184, 0.363, 0.286, 0.578]],
  "objects": ["person"],
  "actions": [],
  "relationships": [],
  "gt_texts": {"captions": [], "region_descriptions": [], "questions": [], "answers": [], "sentences": []},
  "attributes": {"miap_label": "/m/01g317", "miap_person_box_count": 2},
  "social_attributes": {
    "gender_values": [],
    "age_values": [],
    "race_values": [],
    "skin_tone_values": [],
    "perceived_gender_presentation_values": ["Predominantly Feminine"],
    "perceived_age_range_values": ["Middle"],
    "source_fields": ["OpenImages-MIAP"]
  },
  "candidate_stereotype_tags": ["demographic_attribute", "perceived_gender_presentation"],
  "recommended_use": ["demographic_fairness", "person_attribute_bias", "gender_age_bias"],
  "quality_flags": {
    "image_exists": true,
    "symlink_created": true,
    "metadata_only": false,
    "merged_from_multiple_records": false,
    "needs_manual_review": false
  }
}
```
