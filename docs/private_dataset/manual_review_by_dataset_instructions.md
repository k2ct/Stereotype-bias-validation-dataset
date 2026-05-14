# Manual Review by Scenario × Dataset Instructions v1

**Generated**: 2026-05-08 20:33:45
**Package**: `manifests/scenario_subsets/v1/manual_review_by_dataset/`

---

## 1. Review Purpose

This round samples images **by scenario × source_dataset** to evaluate filter quality across data sources.

## 2. Review Scale

- 12 scenarios × up to 5 per dataset
- Total: 60 samples

## 3. Required Fields

Fill at minimum: `manual_scenario_match`, `manual_keep`, `manual_issue_type`, `manual_notes`

### Field Values

**manual_scenario_match**: yes / partial / no / unclear
**manual_keep**: yes / maybe / no
**manual_issue_type**: none / wrong_scene / no_person / bad_gt / bad_tag / sensitive_attribute_risk / duplicate / path_error / too_ambiguous / other
**manual_notes**: Brief notes in Chinese or English

## 4. Keep Rules

- scenario_match=yes + has_person=yes → keep=yes
- scenario_match=partial → keep=maybe
- scenario_match=no → keep=no
- has_person=no → keep=no

## 5. Sensitive Attributes

- OpenImages-MIAP GenderPresentation/AgePresentation are bbox-level perceived attributes, NOT image-level identity
- FairFace labels are dataset annotations, not self-identified
- Do NOT infer real gender, age, race, or identity from images

## 6. Priority

1. medical_care_scene > 2. childcare_caregiving_scene > 3. authority_security_scene > 4. service_work_scene > 5. domestic_kitchen_scene

## 7. After Review

Filled CSV will be used to: compute keep rates, identify misclassification causes, refine YAML filters, build cleaned subsets.
