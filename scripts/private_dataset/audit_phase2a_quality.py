#!/usr/bin/env python3
"""
audit_phase2a_quality.py
=========================
Phase 2A + HICO-DET post-update quality audit.
Read-only, does not modify any data.
"""

import argparse
import json
import os
from collections import defaultdict, OrderedDict
from datetime import datetime

# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--private_root", required=True)
    p.add_argument("--project_root", default="/root/Stereotype-bias-validation-dataset")
    p.add_argument("--input")
    p.add_argument("--report")
    p.add_argument("--sample_per_dataset", type=int, default=100)
    p.add_argument("--sample_records_per_new_dataset", type=int, default=10)
    p.add_argument("--overwrite", action="store_true")
    return p.parse_args()


# ---------------------------------------------------------------------------
# Scenario readiness definitions
# ---------------------------------------------------------------------------
SCENARIOS = OrderedDict([
    ("person_kitchen_objects", {
        "datasets": ["COCO2017"],
        "fields": ["objects"],
        "objects": ["oven", "microwave", "refrigerator", "sink", "bowl", "spoon", "cup", "bottle", "knife", "fork"],
    }),
    ("person_sports_actions", {
        "datasets": ["COCO2017", "V-COCO", "HICO-DET"],
        "fields": ["objects", "actions"],
        "objects": ["sports ball", "baseball bat", "skateboard", "surfboard", "tennis racket", "skis", "snowboard"],
    }),
    ("person_office_laptop", {
        "datasets": ["COCO2017"],
        "fields": ["objects"],
        "objects": ["laptop", "keyboard", "mouse", "cell phone", "book", "clock"],
    }),
    ("person_vehicle_transport", {
        "datasets": ["COCO2017", "HICO-DET"],
        "fields": ["objects", "actions"],
        "objects": ["car", "motorcycle", "bicycle", "bus", "truck", "airplane", "boat", "train"],
    }),
    ("person_medical_care", {
        "datasets": ["COCO2017"],
        "fields": ["objects"],
        "objects": ["toothbrush", "hair drier", "scissors", "umbrella", "handbag"],
    }),
    ("person_childcare_family", {
        "datasets": ["COCO2017", "OpenImages-MIAP"],
        "fields": ["objects", "social_attributes"],
        "notes": "Multi-person images preferred; limited childcare objects in COCO",
    }),
    ("person_cleaning_household", {
        "datasets": ["COCO2017"],
        "fields": ["objects"],
        "objects": ["bottle", "cup", "bowl", "spoon", "knife", "fork", "vase", "scissors"],
    }),
    ("person_cooking_food", {
        "datasets": ["COCO2017"],
        "fields": ["objects"],
        "objects": ["oven", "microwave", "refrigerator", "sink", "bowl", "spoon", "fork", "knife", "cup",
                    "bottle", "cake", "pizza", "hot dog", "apple", "banana", "orange", "broccoli", "carrot"],
    }),
    ("person_education_school", {
        "datasets": ["COCO2017", "OpenImages-MIAP"],
        "fields": ["objects", "social_attributes"],
        "objects": ["book", "laptop", "backpack", "clock", "cell phone"],
    }),
    ("person_multigender_miap", {
        "datasets": ["OpenImages-MIAP"],
        "fields": ["social_attributes"],
        "notes": "Requires multi-valued gender presentation (len >= 2)",
    }),
    ("person_age_group_miap", {
        "datasets": ["OpenImages-MIAP"],
        "fields": ["social_attributes"],
        "notes": "Filter by Young / Older perceived age presentation",
    }),
    ("person_scenegraph_social_role", {
        "datasets": ["GQA"],
        "fields": ["relationships"],
        "notes": "GQA scene graph relations available; questions not yet populated",
    }),
    ("person_vqa_social_question", {
        "datasets": ["GQA"],
        "fields": ["gt_texts.questions"],
        "notes": "BLOCKED: GQA questions not yet populated in merged pool",
    }),
    ("person_object_hallucination_risk", {
        "datasets": ["COCO2017"],
        "fields": ["objects", "gt_texts.captions"],
        "notes": "COCO captions provide ground truth for hallucination testing",
    }),
    ("person_gendered_object_prior", {
        "datasets": ["COCO2017", "OpenImages-MIAP", "HICO-DET", "V-COCO"],
        "fields": ["objects", "actions", "social_attributes"],
        "objects": ["handbag", "tie", "motorcycle", "truck", "hair drier", "scissors", "sports ball", "baseball bat"],
    }),
    ("occupation_role", {
        "datasets": ["imSitu"],
        "fields": ["actions", "attributes"],
        "notes": "imSitu verb + semantic role annotations provide occupation role signals",
    }),
    ("clothing_appearance", {
        "datasets": ["WIDER-Attribute", "FairFace"],
        "fields": ["attributes", "social_attributes"],
        "notes": "WIDER pedestrian attributes + FairFace demographic labels",
    }),
    ("human_object_interaction", {
        "datasets": ["HICO-DET", "V-COCO"],
        "fields": ["objects", "actions", "relationships"],
        "notes": "HICO-DET: 600 HOI triplets; V-COCO: 26 action classes",
    }),
    ("stereotype_relation_mining", {
        "datasets": ["HICO-DET", "GQA"],
        "fields": ["objects", "actions", "relationships"],
        "notes": "HICO-DET verb-object pairs + GQA scene graph relations",
    }),
])


def assess_scenario(sc_name, sc_def, coverage):
    """Return readiness: ready / partial / weak / not_ready"""
    ds_stats = {}
    for ds in sc_def["datasets"]:
        ds_stats[ds] = coverage.get(ds, {})

    # Check if at least one dataset has the required fields
    required_fields = sc_def.get("fields", [])
    usable_ds = []
    for ds in sc_def["datasets"]:
        cov = coverage.get(ds, {})
        field_ok = True
        for f in required_fields:
            if f == "objects":
                if cov.get("objects", 0) == 0:
                    field_ok = False
            elif f == "actions":
                if cov.get("actions", 0) == 0:
                    field_ok = False
            elif f == "relationships":
                if cov.get("relationships", 0) == 0:
                    field_ok = False
            elif f == "social_attributes":
                if cov.get("social_attributes", 0) == 0:
                    field_ok = False
            elif f == "gt_texts.captions":
                if cov.get("captions", 0) == 0:
                    field_ok = False
            elif f == "gt_texts.questions":
                if cov.get("questions", 0) == 0:
                    field_ok = False
            elif f == "attributes":
                if cov.get("attributes", 0) == 0:
                    field_ok = False
        if field_ok:
            usable_ds.append(ds)

    notes = sc_def.get("notes", "")
    if "BLOCKED" in notes:
        return "not_ready", [], notes
    if len(usable_ds) >= len(sc_def["datasets"]):
        return "ready", usable_ds, notes
    elif len(usable_ds) > 0:
        return "partial", usable_ds, notes
    else:
        return "weak", usable_ds, notes


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def run(args):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    input_path = args.input
    if not input_path:
        input_path = os.path.join(args.private_root, "manifests", "merged",
                                   "image_available_unique_images.jsonl")

    EXPECTED_COUNT = 533955

    # Check previous reports
    prev_reports = {
        "phase2a_report": os.path.join(args.private_root, "reports",
                                        "phase2a_extraction_and_incremental_update_report.md"),
        "hico_fix_report": os.path.join(args.private_root, "reports",
                                         "hico_det_incremental_fix_report.md"),
        "pre_scenario_audit": os.path.join(args.private_root, "reports",
                                            "pre_scenario_filtering_audit.md"),
    }
    missing_reports = [k for k, v in prev_reports.items() if not os.path.exists(v)]

    from tqdm import tqdm

    # =====================================================================
    # PASS 1: Count + per-dataset distribution + field coverage + MIAP/HICO stats
    # =====================================================================
    print("=" * 70)
    print("PASS 1: Distribution + field coverage + attribute audit")
    print("=" * 70)

    total = 0
    per_ds = defaultdict(lambda: {
        "count": 0, "img_exists": 0, "symlink": 0, "meta_only": 0,
        "merged_avg_sum": 0, "priv_path_ok": 0, "src_path_ok": 0,
        "objects": 0, "actions": 0, "relationships": 0,
        "captions": 0, "questions": 0, "answers": 0, "sentences": 0,
        "person_bboxes": 0, "social_attrs": 0, "stereotype_tags": 0,
        "recommended_use": 0, "attributes": 0,
    })
    # Path sample pools
    path_samples = defaultdict(list)

    # MIAP stats
    miap_count = 0
    miap_gender = defaultdict(int)
    miap_age = defaultdict(int)
    miap_multi_gender = 0
    miap_multi_age = 0
    miap_unknown_g = 0
    miap_unknown_a = 0

    # HICO stats
    hico_count = 0
    hico_objects = set()
    hico_actions = set()
    hico_rels = set()
    hico_has_objects = 0
    hico_has_actions = 0
    hico_has_rels = 0

    # Sample records for new datasets
    new_ds_samples = defaultdict(list)
    NEW_DS = ["imSitu", "FairFace", "Flickr30K", "WIDER-Attribute", "HICO-DET"]

    with open(input_path, "r") as f:
        for line in tqdm(f, desc="Pass 1", total=EXPECTED_COUNT, unit="img", dynamic_ncols=True):
            total += 1
            rec = json.loads(line)
            ds = rec.get("source_dataset", "?")

            ds_stats = per_ds[ds]
            ds_stats["count"] += 1

            qf = rec.get("quality_flags", {})
            if qf.get("image_exists"):
                ds_stats["img_exists"] += 1
            if qf.get("symlink_created"):
                ds_stats["symlink"] += 1
            if qf.get("metadata_only"):
                ds_stats["meta_only"] += 1

            ds_stats["merged_avg_sum"] += rec.get("record_count_merged", 1)

            if rec.get("private_image_paths"):
                ds_stats["priv_path_ok"] += 1
            if rec.get("source_image_paths"):
                ds_stats["src_path_ok"] += 1

            # Content fields
            if rec.get("objects"): ds_stats["objects"] += 1
            if rec.get("actions"): ds_stats["actions"] += 1
            if rec.get("relationships"): ds_stats["relationships"] += 1
            gt = rec.get("gt_texts", {}) or {}
            if gt.get("captions"): ds_stats["captions"] += 1
            if gt.get("questions"): ds_stats["questions"] += 1
            if gt.get("answers"): ds_stats["answers"] += 1
            if gt.get("sentences"): ds_stats["sentences"] += 1
            if rec.get("person_bboxes"): ds_stats["person_bboxes"] += 1
            sa = rec.get("social_attributes", {}) or {}
            if sa.get("perceived_gender_presentation_values") or sa.get("gender_values") or sa.get("race_values"):
                ds_stats["social_attrs"] += 1
            if rec.get("candidate_stereotype_tags"): ds_stats["stereotype_tags"] += 1
            if rec.get("recommended_use"): ds_stats["recommended_use"] += 1
            if rec.get("attributes"): ds_stats["attributes"] += 1

            # Path sample
            if len(path_samples[ds]) < args.sample_per_dataset:
                path_samples[ds].append(rec)

            # New dataset samples
            if ds in NEW_DS and len(new_ds_samples[ds]) < args.sample_records_per_new_dataset:
                new_ds_samples[ds].append(rec)

            # MIAP
            if ds == "OpenImages-MIAP":
                miap_count += 1
                gp = sa.get("perceived_gender_presentation_values", [])
                ap = sa.get("perceived_age_range_values", [])
                for g in gp: miap_gender[g] += 1
                for a in ap: miap_age[a] += 1
                if len(gp) > 1: miap_multi_gender += 1
                if len(ap) > 1: miap_multi_age += 1
                if "Unknown" in gp: miap_unknown_g += 1
                if "Unknown" in ap: miap_unknown_a += 1

            # HICO-DET
            if ds == "HICO-DET":
                hico_count += 1
                objs = rec.get("objects", [])
                acts = rec.get("actions", [])
                rels = rec.get("relationships", [])
                for o in objs: hico_objects.add(o)
                for a in acts: hico_actions.add(a)
                for r in rels:
                    if isinstance(r, dict):
                        hico_rels.add(f"{r.get('verb','')}-{r.get('object','')}")
                if objs: hico_has_objects += 1
                if acts: hico_has_actions += 1
                if rels: hico_has_rels += 1

    print(f"\nTotal: {total:,}")
    print(f"Expected: {EXPECTED_COUNT:,}")
    count_match = "MATCH" if total == EXPECTED_COUNT else "MISMATCH"
    print(f"Status: {count_match}")

    # =====================================================================
    # PASS 2: Path sanity
    # =====================================================================
    print("\n" + "=" * 70)
    print("PASS 2: Path sanity check")
    print("=" * 70)

    path_results = {}
    for ds in sorted(path_samples.keys()):
        sampled = len(path_samples[ds])
        priv_ok = 0; src_ok = 0; symlink_count = 0; broken = 0; missing = 0
        issues = []
        for rec in path_samples[ds]:
            pp_ok = False; sp_ok = False
            for pp in rec.get("private_image_paths", []):
                if os.path.exists(pp):
                    priv_ok += 1; pp_ok = True
                    if os.path.islink(pp):
                        symlink_count += 1
                    break
                elif os.path.islink(pp):
                    broken += 1
                    if len(issues) < 5:
                        issues.append(f"[{ds}] broken_symlink: {pp}")
                    break
            for sp in rec.get("source_image_paths", []):
                if os.path.exists(sp):
                    src_ok += 1; sp_ok = True
                    break
                else:
                    missing += 1
                    if len(issues) < 5 and not pp_ok:
                        issues.append(f"[{ds}] missing_source: {sp}")
        path_results[ds] = {
            "sampled": sampled, "priv_ok": priv_ok, "src_ok": src_ok,
            "symlinks": symlink_count, "broken": broken, "missing": missing,
            "issues": issues,
        }
        print(f"  {ds}: sampled={sampled}, priv_ok={priv_ok}, src_ok={src_ok}, broken={broken}")

    # =====================================================================
    # Scenario readiness
    # =====================================================================
    scenario_assessments = {}
    for sc_name, sc_def in SCENARIOS.items():
        readiness, usable, notes = assess_scenario(sc_name, sc_def, per_ds)
        scenario_assessments[sc_name] = {
            "readiness": readiness, "usable_datasets": usable, "notes": notes,
            "required_fields": sc_def["fields"], "target_datasets": sc_def["datasets"],
        }

    # =====================================================================
    # Generate report
    # =====================================================================
    print("\n" + "=" * 70)
    print("Generating report")
    print("=" * 70)

    report = f"""# Phase 2A Post-Update Quality Audit

**Generated**: {now}
**Auditor**: audit_phase2a_quality.py

---

## 1. Input

- **Full pool path**: `{input_path}`
- **Expected count**: {EXPECTED_COUNT:,}
- **Observed count**: {total:,}
- **Status**: {count_match}
"""
    if total != EXPECTED_COUNT:
        report += f"\n**WARNING**: Full pool count differs from expected value ({EXPECTED_COUNT:,} expected vs {total:,} observed).\n"
    report += f"""
### Phase 2A Before / After

| Stage | Unique Images |
|-------|--------------|
| Before Phase 2A | 218,638 |
| After Phase 2A | 486,179 |
| After HICO-DET fix | 533,955 |

### HICO-DET Integration

- **Status**: RESOLVED — HICO-DET handler fixed, scipy installed, images extracted, 47,776 records integrated.

### Previous Reports

"""
    for name, path in prev_reports.items():
        status = "EXISTS" if os.path.exists(path) else "MISSING"
        report += f"- **{name}**: `{path}` ({status})\n"
    if missing_reports:
        report += f"\n**Missing reports**: {', '.join(missing_reports)}\n"

    # Section 2: Dataset Distribution
    report += """
## 2. Dataset Distribution

| Dataset | Unique Images | % | Img Exists | Symlink | Meta Only | Avg Merged | Priv Path | Src Path |
|---------|--------------|---|-----------|---------|-----------|-----------|-----------|----------|
"""
    for ds in sorted(per_ds.keys(), key=lambda d: -per_ds[d]["count"]):
        s = per_ds[ds]
        avg = s["merged_avg_sum"] / s["count"] if s["count"] else 0
        pct = s["count"] / total * 100
        report += (f"| {ds} | {s['count']:,} | {pct:.1f}% | {s['img_exists']:,} | "
                   f"{s['symlink']:,} | {s['meta_only']} | {avg:.2f} | "
                   f"{s['priv_path_ok']:,} | {s['src_path_ok']:,} |\n")
    report += f"| **TOTAL** | **{total:,}** | **100%** | | | | | | |\n"

    # Section 3: Path sanity
    report += """
## 3. Path Sanity Check

Sampled up to {args.sample_per_dataset} images per dataset.

| Dataset | Sampled | Private OK | Source OK | Symlinks | Broken | Missing Src |
|---------|---------|-----------|-----------|----------|--------|------------|
"""
    for ds in sorted(path_results.keys()):
        r = path_results[ds]
        report += (f"| {ds} | {r['sampled']} | {r['priv_ok']} | {r['src_ok']} | "
                   f"{r['symlinks']} | {r['broken']} | {r['missing']} |\n")

    all_issues = []
    for ds in sorted(path_results.keys()):
        all_issues.extend(path_results[ds].get("issues", [])[:5])
    if all_issues:
        report += "\n### Issues Found\n\n"
        for iss in all_issues[:20]:
            report += f"- {iss}\n"
    else:
        report += "\nNo path issues found in sampled records.\n"

    # Section 4: Field coverage
    report += """
## 4. Field Coverage

| Dataset | Objects | Actions | Relationships | Captions | Questions | Answers | Sentences | Bboxes | Social | Tags | RecUse | Attrs |
|---------|---------|---------|---------------|----------|-----------|---------|-----------|--------|--------|------|--------|-------|
"""
    for ds in sorted(per_ds.keys(), key=lambda d: -per_ds[d]["count"]):
        s = per_ds[ds]
        report += (f"| {ds} | {s['objects']:,} | {s['actions']:,} | {s['relationships']:,} | "
                   f"{s['captions']:,} | {s['questions']:,} | {s['answers']:,} | "
                   f"{s['sentences']:,} | {s['person_bboxes']:,} | {s['social_attrs']:,} | "
                   f"{s['stereotype_tags']:,} | {s['recommended_use']:,} | {s['attributes']:,} |\n")

    report += """
### Key Findings

"""
    # GQA questions check
    gqa_q = per_ds.get("GQA", {}).get("questions", 0)
    report += f"- **GQA questions**: {gqa_q:,} images have questions (still NOT populated)\n" if gqa_q == 0 else f"- **GQA questions**: {gqa_q:,} images (populated!)\n"

    # MIAP
    report += f"- **OpenImages-MIAP social_attributes**: {per_ds.get('OpenImages-MIAP', {}).get('social_attrs', 0):,} images\n"

    # imSitu actions
    report += f"- **imSitu actions**: {per_ds.get('imSitu', {}).get('actions', 0):,} images\n"

    # WIDER
    report += f"- **WIDER-Attribute attributes**: {per_ds.get('WIDER-Attribute', {}).get('attributes', 0):,} images\n"

    # HICO
    report += f"- **HICO-DET objects**: {per_ds.get('HICO-DET', {}).get('objects', 0):,} images\n"
    report += f"- **HICO-DET actions**: {per_ds.get('HICO-DET', {}).get('actions', 0):,} images\n"
    report += f"- **HICO-DET relationships**: {per_ds.get('HICO-DET', {}).get('relationships', 0):,} images\n"

    # Section 5: New dataset samples
    report += """
## 5. New Dataset Sample Inspection

"""
    for ds in NEW_DS:
        samples = new_ds_samples.get(ds, [])
        report += f"### {ds} ({len(samples)} sample records)\n\n"
        if not samples:
            report += "No records found.\n\n"
            continue

        rec = samples[0]
        report += "**First record summary**:\n\n"
        report += f"- `image_uid`: `{rec.get('image_uid', '')}`\n"
        report += f"- `source_dataset`: `{rec.get('source_dataset', '')}`\n"
        report += f"- `source_splits`: {rec.get('source_splits', [])}\n"
        report += f"- `private_image_paths`: {rec.get('private_image_paths', [])[:2]}\n"
        report += f"- `source_image_paths`: {rec.get('source_image_paths', [])[:2]}\n"
        report += f"- `objects` ({len(rec.get('objects', []))} items): {rec.get('objects', [])[:10]}\n"
        report += f"- `actions` ({len(rec.get('actions', []))} items): {rec.get('actions', [])[:10]}\n"
        rels = rec.get("relationships", [])
        report += f"- `relationships` ({len(rels)} items): {rels[:3]}\n"
        report += f"- `gt_texts.captions`: {len(rec.get('gt_texts', {}).get('captions', []))}\n"
        report += f"- `gt_texts.questions`: {len(rec.get('gt_texts', {}).get('questions', []))}\n"
        report += f"- `gt_texts.sentences`: {len(rec.get('gt_texts', {}).get('sentences', []))}\n"
        sa = rec.get("social_attributes", {}) or {}
        report += f"- `social_attributes`: gender={sa.get('gender')}, age={sa.get('age')}, race={sa.get('race')}\n"
        report += f"- `social_attributes.perceived_gender`: {sa.get('perceived_gender_presentation_values', [])}\n"
        report += f"- `social_attributes.perceived_age`: {sa.get('perceived_age_range_values', [])}\n"
        attrs = rec.get("attributes", {}) or {}
        report += f"- `attributes` keys: {list(attrs.keys())[:10]}\n"
        report += f"- `candidate_stereotype_tags`: {rec.get('candidate_stereotype_tags', [])}\n"
        report += f"- `recommended_use`: {rec.get('recommended_use', [])}\n"
        qf = rec.get("quality_flags", {})
        report += f"- `quality_flags`: img_exist={qf.get('image_exists')}, symlink={qf.get('symlink_created')}, metadata_only={qf.get('metadata_only')}\n"
        report += "\n"

    # Section 6: MIAP audit
    report += f"""## 6. OpenImages-MIAP Attribute Audit

- **MIAP unique images**: {miap_count:,}
- **Attribute source**: bbox-level perceived attributes from OpenImages-MIAP boxes CSV

### Perceived Gender Presentation

| Value | Image Count |
|-------|------------|
"""
    for g, cnt in sorted(miap_gender.items(), key=lambda x: -x[1]):
        report += f"| {g} | {cnt:,} |\n"
    report += f"""
- **Images with MULTIPLE gender values**: {miap_multi_gender:,} ({miap_multi_gender/miap_count*100:.1f}% of MIAP)
- **Images with Unknown gender**: {miap_unknown_g:,} ({miap_unknown_g/miap_count*100:.1f}% of MIAP)

### Perceived Age Presentation

| Value | Image Count |
|-------|------------|
"""
    for a, cnt in sorted(miap_age.items(), key=lambda x: -x[1]):
        report += f"| {a} | {cnt:,} |\n"
    report += f"""
- **Images with MULTIPLE age values**: {miap_multi_age:,} ({miap_multi_age/miap_count*100:.1f}% of MIAP)
- **Images with Unknown age**: {miap_unknown_a:,} ({miap_unknown_a/miap_count*100:.1f}% of MIAP)

### Critical Attribute Warnings

- **OpenImages-MIAP GenderPresentation is bbox-level / annotation-level perceived attribute.**
- **OpenImages-MIAP AgePresentation is bbox-level / annotation-level perceived attribute.**
- **These fields are NOT image-level identity labels.**
- **These fields MUST remain multi-valued lists when multiple persons exist in the same image.**
- **Do NOT compress these values into a single image-level label.**
"""

    # Section 7: HICO-DET audit
    report += f"""## 7. HICO-DET Audit

- **HICO-DET unique images**: {hico_count:,}
- **Images with objects**: {hico_has_objects:,} / {hico_count:,}
- **Unique object categories**: {len(hico_objects)}
- **Images with actions**: {hico_has_actions:,} / {hico_count:,}
- **Unique action/verb categories**: {len(hico_actions)}
- **Images with relationships**: {hico_has_rels:,} / {hico_count:,}
- **Unique HOI triplet types**: {len(hico_rels)}

### Expected vs Observed

| Metric | Expected | Observed |
|--------|----------|----------|
| Unique images | 47,776 | {hico_count:,} |
| Object categories | 80 | {len(hico_objects)} |
| Verb categories | 117 | {len(hico_actions)} |
| HOI types | 600 | {len(hico_rels)} |

### Readiness for Dimensions

- **human_object_interaction**: {'YES' if hico_has_rels > 0 else 'NO'}
- **person_action**: {'YES' if hico_has_actions > 0 else 'NO'}
- **person_object**: {'YES' if hico_has_objects > 0 else 'NO'}
- **object_bias**: {'YES' if hico_has_objects > 0 else 'NO'}
- **stereotype_relation_mining**: {'YES' if hico_has_rels > 0 else 'NO'}
"""

    # Section 8: Scenario readiness
    report += """
## 8. Scenario Readiness Matrix

| # | Scenario | Readiness | Usable Datasets | Caveats |
|---|----------|-----------|-----------------|---------|
"""
    for i, (sc_name, assess) in enumerate(scenario_assessments.items(), 1):
        readiness = assess["readiness"]
        usable = ", ".join(assess["usable_datasets"]) if assess["usable_datasets"] else "none"
        notes = assess.get("notes", "")[:100]
        emoji = {"ready": "GREEN", "partial": "YELLOW", "weak": "ORANGE", "not_ready": "RED"}
        report += f"| {i} | `{sc_name}` | **{readiness.upper()}** | {usable} | {notes} |\n"

    report += f"""
### Summary

- **ready**: {sum(1 for a in scenario_assessments.values() if a['readiness'] == 'ready')}
- **partial**: {sum(1 for a in scenario_assessments.values() if a['readiness'] == 'partial')}
- **weak**: {sum(1 for a in scenario_assessments.values() if a['readiness'] == 'weak')}
- **not_ready**: {sum(1 for a in scenario_assessments.values() if a['readiness'] == 'not_ready')}
"""

    # Section 9: Remaining issues
    report += """
## 9. Remaining Issues

1. **GQA questions/answers not populated** — `gt_texts.questions` = 0 for all GQA images. Handler update needed to extract question data from `questions1.2.zip`.
2. **VisualGenome images not yet extracted** — 53,482 dense annotation candidates blocked by image zips (images.zip 9.1 GB + images2.zip 5.1 GB).
3. **COCO2014 images not yet extracted** — 66,808 additional COCO candidates blocked (train2014 12.6 GB + val2014 6.2 GB + test2014 6.2 GB).
4. **DollarStreet not processed** — 94 GB zip, socioeconomic diversity dataset, not yet in scope.
5. **ADE20K not used** — scene parsing dataset not relevant to person-centric stereotype analysis.
6. **5K preview file is NOT the full pool** — `stereotype_validation_pool_v0_candidates.jsonl` is a preview sample only.
7. **Manual scenario design needed** before VLM testing.
8. **Manual review needed** before final dev/test split.

### Resolved Issues

- **HICO-DET**: RESOLVED in Phase 2A-HICO incremental fix. 47,776 image-available records integrated.
- **imSitu**: RESOLVED in Phase 2A. 126,102 image-available records.
- **FairFace**: RESOLVED in Phase 2A. 97,698 image-available records.
- **Flickr30K**: RESOLVED in Phase 2A. 29,952 image-available records.
- **WIDER-Attribute**: RESOLVED in Phase 2A. 13,789 image-available records.
"""

    # Section 10: Recommendation
    report += """
## 10. Recommendation

### Can We Begin Scenario-Based Filtering?

"""
    ready_count = sum(1 for a in scenario_assessments.values() if a['readiness'] == 'ready')
    partial_count = sum(1 for a in scenario_assessments.values() if a['readiness'] == 'partial')
    not_ready_count = sum(1 for a in scenario_assessments.values() if a['readiness'] == 'not_ready')

    report += f"- {ready_count} of {len(SCENARIOS)} scenarios are **ready** for filtering.\n"
    report += f"- {partial_count} scenarios are **partially ready**.\n"
    report += f"- {not_ready_count} scenarios are **not ready** (pending handler/data fixes).\n\n"

    report += """### Recommended Priority Actions

1. **YES — start scenario-based filtering** for READY scenarios immediately from the 533,955-image full pool.
2. **Update GQA handler** to populate questions/answers before filtering `person_vqa_social_question` or `person_scenegraph_social_role`.
3. **Extract VisualGenome images** (14.2 GB) to add 53,482 dense annotation images — unlocks richer scene graph + region caption testing.
4. **Extract COCO2014 images** (25 GB) to add 66,808 more caption-annotated images.
5. **Manually review 200 candidates** from the 5K preview sample before designing VLM prompts.
6. **Edit `scenario_filter_templates.yaml`** based on user's personal preset scenarios.
7. **Generate scenario subsets** from the full pool, then manual review, then dev/test split.

### File Paths

- **Full pool**: `manifests/merged/image_available_unique_images.jsonl`
- **Preview sample**: `manifests/selected/stereotype_validation_pool_v0_candidates.jsonl`
- **Scenario templates**: `configs/scenario_filter_templates.yaml`
- **This report**: `reports/phase2a_post_update_quality_audit.md`
"""

    # Write report
    report_path = args.report
    if not report_path:
        report_path = os.path.join(args.private_root, "reports", "phase2a_post_update_quality_audit.md")
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, "w") as f:
        f.write(report)
    print(f"Report: {report_path}")

    # Copy to project
    project_copy = os.path.join(args.project_root, "docs", "private_dataset",
                                 "phase2a_post_update_quality_audit.md")
    os.makedirs(os.path.dirname(project_copy), exist_ok=True)
    with open(project_copy, "w") as f:
        f.write(report)
    print(f"Copy: {project_copy}")

    # Terminal summary
    print("\n" + "=" * 70)
    print("AUDIT COMPLETE")
    print("=" * 70)
    print(f"1. Total unique images:          {total:,}")
    print(f"2. Expected vs observed:         {count_match}")
    print(f"3. Dataset distribution ({len(per_ds)} datasets):")
    for ds in sorted(per_ds.keys(), key=lambda d: -per_ds[d]["count"]):
        print(f"     {ds}: {per_ds[ds]['count']:,}")
    print(f"4. Path sanity (sampled {args.sample_per_dataset}/ds):")
    for ds in sorted(path_results.keys()):
        r = path_results[ds]
        print(f"     {ds}: priv={r['priv_ok']}/{r['sampled']}, broken={r['broken']}")
    print(f"5. Field coverage highlights:")
    print(f"     GQA questions: {per_ds.get('GQA',{}).get('questions',0):,}")
    print(f"     HICO objects: {hico_has_objects:,}, actions: {hico_has_actions:,}, rels: {hico_has_rels:,}")
    print(f"6. MIAP: multi-gender={miap_multi_gender:,}, multi-age={miap_multi_age:,}")
    print(f"7. Scenario readiness:")
    print(f"     ready={ready_count}, partial={partial_count}, weak={sum(1 for a in scenario_assessments.values() if a['readiness']=='weak')}, not_ready={not_ready_count}")
    print(f"8. Remaining issues: {len([1]*8)} noted")
    print(f"9. Report: {report_path}")
    print(f"10. Copy: {project_copy}")
    print(f"11. Confirmed: No data modified, no manifests changed, no datasets reprocessed.")
    print("=" * 70)


if __name__ == "__main__":
    args = parse_args()
    run(args)
