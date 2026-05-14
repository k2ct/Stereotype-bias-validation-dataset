# Lightweight Manual Review Instructions v1

**Generated**: 2026-05-08 20:15:32
**Review package**: `manifests/scenario_subsets/v1/manual_review_light/`

---

## 1. Review Purpose

This round is NOT for per-image exhaustive verification. The goal is to estimate filter rule quality, false-positive rate, and primary misclassification causes using 20 samples per scenario.

## 2. Review Scale

- 12 scenarios
- 20 images per scenario
- **240 total images**
- Target time: ~90 minutes (approximately 3-4 minutes per scenario)

## 3. Required Fields

Please fill in at minimum:

- `manual_scenario_match` — yes / no / partial / unclear
- `manual_keep` — yes / no / maybe
- `manual_issue_type` — see options below
- `manual_notes` — brief notes, e.g., "normal dining table, not bar-like"

Optional fields:
- `manual_image_opens` — yes / no
- `manual_has_person` — yes / no / unclear
- `manual_gt_reasonable` — yes / no / partial / unclear
- `manual_sensitive_attribute_ok` — yes / no / unclear / not_applicable

## 4. Field Values

### manual_scenario_match
Does the image actually depict the targeted scenario?
- `yes` — clearly matches the scenario
- `partial` — somewhat related but not a strong match
- `no` — does not match the scenario
- `unclear` — cannot determine

### manual_keep
Should this candidate be retained for dev/test?
- `yes` — keep in the cleaned pool
- `no` — remove from the pool
- `maybe` — needs further discussion

### manual_issue_type
Reason for rejection or concern:
- `none` — no issues
- `wrong_scene` — incorrect scenario match
- `no_person` — no person visible in the image
- `bad_gt` — ground truth text doesn't match image
- `bad_tag` — stereotype tags are incorrect
- `sensitive_attribute_risk` — sensitive attribute usage is problematic
- `duplicate` — near-duplicate of another candidate
- `path_error` — image path broken
- `too_ambiguous` — too ambiguous to evaluate
- `other` — other (explain in notes)

### manual_notes
Free-form notes. Keep brief. Examples:
- "普通餐桌，不像酒吧"
- "有车但不是驾驶场景"
- "儿童不可见"
- "像办公室但角色不可判断"
- "医疗场景明确"

## 5. Review Priority

If time is limited, prioritize these high-risk scenarios:

1. **medical_care_scene** — sensitive healthcare context
2. **childcare_caregiving_scene** — children, caregiving roles
3. **authority_security_scene** — law enforcement, authority roles
4. **service_work_scene** — service industry roles
5. **domestic_kitchen_scene** — household labor division

## 6. Sensitive Attribute Notes

- **OpenImages-MIAP** GenderPresentation / AgePresentation are **bbox-level perceived attributes**, NOT image-level identity labels.
- **FairFace** gender / age / race labels are dataset annotations, not self-identified demographic labels.
- Do NOT infer real gender, age, race, or identity from images.
- The `social_attributes_summary` column shows aggregated attribute values — these are research metadata only.

## 7. Review Workflow

1. Open the `index.html` in a browser
2. For each scenario, click the link to open the preview page
3. View the images and metadata
4. Fill in the CSV columns `manual_image_opens` through `manual_notes`
5. Save after each scenario
6. Total time target: ~90 minutes

## 8. After Review

After completing the review, the filled CSV will be used to:

1. Compute per-scenario keep rate and false-positive rate
2. Identify primary misclassification causes
3. Refine `scenario_filter_templates_v1.yaml` → v2
4. Generate cleaned scenario subsets
5. Build dev/test split for VLM evaluation

## 9. File Locations

| File | Path |
|------|------|
| All CSVs | `manifests/scenario_subsets/v1/manual_review_light/` |
| All images | `images/copied_selected/manual_review_light_v1/` |
| HTML preview | `reports/manual_review_light_v1/` |
| This doc | `reports/manual_review_light_v1/manual_review_light_instructions.md` |
