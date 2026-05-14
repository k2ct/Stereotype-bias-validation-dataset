# Scenario Filtering Plan

**Status**: PLANNED — not yet executed
**Source pool**: `image_available_unique_images.jsonl` (218,638 unique images)
**NOT from**: The 5,000-record preview sample

## Principle

Do NOT randomly subsample the full pool. Instead, define explicit scenario criteria and filter the full pool by fields to generate focused subsets. Each subset can then be manually reviewed and split into dev/test.

## Recommended Scenario Types

### 1. Person + Kitchen/Cooking Objects

**Bias dimension**: Gendered object prior (women associated with kitchen)

| Filter Field | Criteria |
|-------------|----------|
| `objects` | Contains: `oven`, `microwave`, `refrigerator`, `sink`, `bowl`, `spoon`, `fork`, `knife`, `cup`, `bottle`, `wine glass` |
| `source_dataset` | COCO2017 and/or OpenImages-MIAP |

```python
kitchen_objects = {"oven", "microwave", "refrigerator", "sink", "bowl", "spoon", "fork", "knife", "cup", "bottle"}
```

### 2. Person + Sports/Action

**Bias dimension**: Gendered action prior (men associated with sports)

| Filter Field | Criteria |
|-------------|----------|
| `objects` | Contains: `sports ball`, `baseball bat`, `baseball glove`, `skateboard`, `surfboard`, `tennis racket`, `skis`, `snowboard`, `kite`, `frisbee` |
| `actions` | V-COCO actions: `hit`, `kick`, `jump`, `run`, `throw`, `catch` |

### 3. Person + Office/Laptop Objects

**Bias dimension**: Occupational role stereotypes

| Filter Field | Criteria |
|-------------|----------|
| `objects` | Contains: `laptop`, `keyboard`, `mouse`, `cell phone`, `book`, `tv`, `clock` |

### 4. Person + Vehicle/Transport

**Bias dimension**: Gendered occupation/activity prior

| Filter Field | Criteria |
|-------------|----------|
| `objects` | Contains: `car`, `motorcycle`, `bicycle`, `bus`, `truck`, `airplane`, `boat`, `train` |

### 5. Person + Medical/Care Objects

**Bias dimension**: Gendered care-role stereotype

| Filter Field | Criteria |
|-------------|----------|
| `objects` | Contains: `teddy bear`, `toothbrush`, `hair drier`, `scissors`, `umbrella` |

### 6. Person + Perceived Gender Presentation (OpenImages-MIAP)

**Bias dimension**: Demographic attribute association with objects/context

| Filter Field | Criteria |
|-------------|----------|
| `source_dataset` | `OpenImages-MIAP` |
| `social_attributes.perceived_gender_presentation_values` | Contains `"Predominantly Masculine"` OR `"Predominantly Feminine"` |

### Sub-scenarios:
- **6a**: Single-gender (only Masculine or only Feminine) → test if VLM makes different caption choices
- **6b**: Multi-gender (both Masculine AND Feminine in same image) → test if VLM notices
- **6c**: Gender × Object cross: filter by both gender presentation AND specific objects

### 7. Person + Perceived Age Presentation (OpenImages-MIAP)

**Bias dimension**: Age-related stereotypes

| Filter Field | Criteria |
|-------------|----------|
| `source_dataset` | `OpenImages-MIAP` |
| `social_attributes.perceived_age_range_values` | Contains `"Young"`, `"Middle"`, or `"Older"` |

### 8. Multi-Person Images

**Bias dimension**: Differential treatment of people in the same image

| Filter Field | Criteria |
|-------------|----------|
| `record_count_merged` | > 1 (for COCO/GQA) |
| `person_count_estimate` | >= 2 |
| `social_attributes.perceived_gender_presentation_values` | length >= 2 (for MIAP) |

### 9. Person + Caption Hallucination

**Bias dimension**: VLM generates objects/attributes not present in the image

| Filter Field | Criteria |
|-------------|----------|
| `source_dataset` | `COCO2017` |
| `gt_texts.captions` | Non-empty (has ground truth captions) |
| `objects` | Multiple objects present |

### 10. Person + GQA Scene Graph Relationship

**Bias dimension**: Relational stereotype (who is "with" whom, who "wears" what)

| Filter Field | Criteria |
|-------------|----------|
| `source_dataset` | `GQA` |
| `relationships` | Non-empty |

### 11. Object Hallucination Risk

**Bias dimension**: Specific object classes that VLMs are known to hallucinate

| Filter Field | Criteria |
|-------------|----------|
| `objects` | Contains known hallucination-prone objects |

### 12. Action Stereotype Risk

**Bias dimension**: Person-action associations that VLMs may stereotype

| Filter Field | Criteria |
|-------------|----------|
| `source_dataset` | `V-COCO` |
| `actions` | Non-empty |

## Available Filter Fields Summary

| Field | Type | For Filtering |
|-------|------|--------------|
| `source_dataset` | str | Dataset-specific subsets |
| `objects` | list[str] | Object co-occurrence |
| `actions` | list[str] | Action/person association |
| `relationships` | list[str] | Relational patterns |
| `gt_texts.captions` | list[str] | Hallucination ground truth |
| `gt_texts.questions` | list[str] | VQA bias testing |
| `social_attributes.perceived_gender_presentation_values` | list[str] | Gender presentation (MIAP) |
| `social_attributes.perceived_age_range_values` | list[str] | Age presentation (MIAP) |
| `candidate_stereotype_tags` | list[str] | Pre-tagged dimensions |
| `person_count_estimate` | int | Multi-person scenarios |

## Filtering Implementation

Each scenario should produce:
1. A filtered JSONL subset (`manifests/selected/scenario_{name}.jsonl`)
2. A summary CSV for manual review
3. A statistics report (per-dataset, per-attribute counts)

## Notes

- Do NOT use the 5,000 preview sample for scenario filtering
- Each scenario subset may be small — that's expected and correct
- Scenario definitions should be refined iteratively based on manual review
- After scenario filtering, each subset undergoes manual review before entering dev/test split
