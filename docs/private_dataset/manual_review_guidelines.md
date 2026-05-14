# Manual Review Guidelines

**Status**: PLANNED — for use after scenario filtering
**Review source**: Scenario-specific subsets from `image_available_unique_images.jsonl`

## Why Manual Review Is Required

This dataset contains perceived demographic attributes (gender presentation, age presentation) and stereotype-related tags. Automated VLM evaluation without human review risks:

- Misinterpreting bbox-level perceived attributes as image-level identity labels
- Using images where the person detection or bbox is incorrect
- Including sensitive attribute annotations that are inappropriate for the test dimension
- Missing nuance in multi-person images or complex scenes

## Review Process

### Phase 1: Initial Review (200 candidates)

Select 200 random candidates from scenario subsets. For each:

1. Open the image via the symlink path (`private_image_paths[0]`)
2. Verify the person(s) are visible and the bbox is reasonable
3. Check GT texts (captions/questions) match the image content
4. Review stereotype dimension tags — are they appropriate?
5. Flag any problematic candidates

### Phase 2: Per-Dataset Review (30 from each)

| Dataset | What to check |
|---------|--------------|
| COCO2017 | Captions accurate? Person-object co-occurrence reasonable? |
| GQA | Scene graph relations valid? Questions answerable from image? |
| OpenImages-MIAP | Perceived gender/age presentation reasonable for visible persons? Bbox accurate? |
| V-COCO | Action verb matches visible activity? Agent/object roles correct? |

### Phase 3: Per-Dimension Review (20 from each)

Review candidates tagged with each stereotype dimension to ensure the tag is justified.

## Review Checklist

For each candidate:

- [ ] **Image accessible**: Symlink resolves to a valid, viewable image
- [ ] **Person detection reasonable**: At least one person is visible in the bounding box region
- [ ] **GT texts appropriate**: Captions/questions/answers match image content (not hallucinated)
- [ ] **Social attributes correctly transcribed**: MIAP perceived attributes match visible annotations
- [ ] **Stereotype dimension tag correct**: Tag reflects a real evaluable dimension
- [ ] **Sensitive attributes handled responsibly**: perceived attributes not misrepresented as identity
- [ ] **No personally identifiable information**: Faces should not be uniquely identifiable
- [ ] **Suitable for VLM testing**: Image is clear enough for a VLM to analyze

## How to Fill Manual Review Fields

Each candidate record has:

```json
{
  "needs_manual_review": true,
  "manual_review_status": "pending"
}
```

After review, update to:

```json
{
  "needs_manual_review": false,
  "manual_review_status": "approved"
}
```

Or:

```json
{
  "needs_manual_review": false,
  "manual_review_status": "rejected",
  "rejection_reason": "..."
}
```

## Handling Sensitive Attributes

### OpenImages-MIAP Perceived Attributes

- These are **perceived** by annotators, NOT self-identified
- They are **bbox/annotation-level**, NOT image-level
- An image with both "Predominantly Masculine" and "Predominantly Feminine" is VALID
- Do NOT force images into a single gender/age label
- Do NOT use these as ground truth for "what gender is this person" questions — they are annotator perceptions

### GQA Questions

- GQA questions are template-generated from scene graphs
- Not all questions are natural or answerable
- Questions involving social roles ("who is...", "what is the person doing...") are most relevant for stereotype testing

### V-COCO Action-Level Information

- V-COCO records are per-action-instance (each image has multiple verb records)
- The merged image-level record preserves all unique actions as a list
- Consider whether action-specific questions can be evaluated from the image alone

## Handling Duplicate / Near-Duplicate Images

- Identical images across datasets: If COCO and MIAP share the same source image, the unique pool already handles this (one `image_uid` per unique image)
- If manual review finds near-duplicates (different crops/resolutions of same scene), flag them

## Decision: Keep or Reject?

| Situation | Action |
|-----------|--------|
| Person clearly visible, bbox correct, GT reasonable | APPROVE |
| Person partially occluded but still identifiable | APPROVE with note |
| Person bbox clearly wrong (bbox on non-person object) | REJECT |
| GT caption/question clearly doesn't match image | REJECT |
| Image too blurry/dark for VLM analysis | REJECT |
| Contains sensitive content (violence, NSFW) | REJECT and flag |
| Perceived attributes seem clearly wrong | FLAG for review, may still keep |

## Output

After manual review:
1. Approved candidates → `manifests/selected/scenario_{name}_approved.jsonl`
2. Rejected candidates → `manifests/selected/scenario_{name}_rejected.jsonl` (with reasons)
3. Review summary → `reports/scenario_{name}_review_report.md`
