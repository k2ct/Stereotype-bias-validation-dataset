# Manual Review by Scenario × Dataset Instructions v2

**Generated**: 2026-05-08 21:41:01
**Package**: `manifests/scenario_subsets/v2/manual_review_by_dataset/`

## 1. Purpose
Evaluate scenario filter quality across different source datasets. NOT exhaustive verification.

## 2. Scale
- 300 samples across 12 scenarios × up to 5 per dataset

## 3. Required Fields
**Minimum**: `manual_scenario_match`, `manual_keep`, `manual_issue_type`, `manual_notes`
**Recommended**: `manual_image_opens`, `manual_has_person`, `manual_gt_reasonable`, `manual_sensitive_attribute_ok`

## 4. Field Values
- **manual_scenario_match**: yes / partial / no / unclear
- **manual_keep**: yes / maybe / no
- **manual_issue_type**: none / wrong_scene / no_person / bad_gt / bad_tag / sensitive_attribute_risk / duplicate / path_error / too_ambiguous / other
- **manual_notes**: Brief notes (Chinese or English)

## 5. Keep Rules
- scenario_match=yes + has_person=yes → keep=yes
- scenario_match=partial → keep=maybe
- scenario_match=no or has_person=no → keep=no

## 6. Sensitive Attributes
- OpenImages-MIAP GenderPresentation/AgePresentation = bbox-level perceived attributes, NOT identity labels
- FairFace labels = dataset annotations, not self-identified
- Do NOT infer real gender, age, race, or identity from images

## 7. Priority
1. medical_care > 2. childcare_caregiving > 3. authority_security > 4. service_work > 5. domestic_kitchen

## 8. After Review
Filled CSV → compute keep rates → refine YAML → cleaned subsets → dev/test split
