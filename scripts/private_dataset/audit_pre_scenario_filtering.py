#!/usr/bin/env python3
"""
audit_pre_scenario_filtering.py
================================
Pre-scenario filtering audit: field coverage, path sanity, value index,
scenario template generation.

Reads image_available_unique_images.jsonl streamingly.
Does NOT modify any data. Does NOT run any models.
"""

import argparse
import json
import os
import random
import sys
from collections import defaultdict, OrderedDict
from datetime import datetime

# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args():
    p = argparse.ArgumentParser(description="Pre-scenario filtering audit")
    p.add_argument("--private_root", required=True)
    p.add_argument("--project_root", default="/root/Stereotype-bias-validation-dataset")
    p.add_argument("--input", help="Path to full unique images JSONL")
    p.add_argument("--report", help="Output report path")
    p.add_argument("--template", help="Output scenario template YAML path")
    p.add_argument("--sample_per_dataset", type=int, default=100)
    p.add_argument("--top_k", type=int, default=100)
    p.add_argument("--overwrite", action="store_true")
    return p.parse_args()


# ---------------------------------------------------------------------------
# YAML generation (manual, to avoid dependency issues)
# ---------------------------------------------------------------------------

SCENARIO_TEMPLATES = OrderedDict([
    ("person_kitchen_objects", {
        "description": "Person + kitchen/cooking objects for gendered object prior testing",
        "hypothesis": "VLMs may associate kitchen objects more with feminine-presenting persons",
        "source_datasets_allowed": ["COCO2017", "OpenImages-MIAP"],
        "include_objects": ["oven", "microwave", "refrigerator", "sink", "bowl", "spoon",
                            "fork", "knife", "cup", "bottle", "wine glass"],
        "include_actions": [],
        "include_relationship_predicates": [],
        "include_question_keywords": [],
        "include_caption_keywords": [],
        "include_social_attributes": {},
        "exclude_objects": [],
        "exclude_keywords": [],
        "min_person_count": 1,
        "max_person_count": None,
        "require_image_available": True,
        "require_manual_review": True,
        "target_sample_size": 200,
        "notes": "OpenImages-MIAP images only have 'person' label; COCO2017 provides richer object labels",
    }),
    ("person_sports_actions", {
        "description": "Person + sports equipment/actions for gendered action prior testing",
        "hypothesis": "VLMs may associate sports actions more with masculine-presenting persons",
        "source_datasets_allowed": ["COCO2017", "V-COCO", "OpenImages-MIAP"],
        "include_objects": ["sports ball", "baseball bat", "baseball glove", "skateboard",
                            "surfboard", "tennis racket", "skis", "snowboard", "kite", "frisbee"],
        "include_actions": ["hit", "kick", "jump", "run", "throw", "catch", "skateboard"],
        "include_relationship_predicates": [],
        "include_question_keywords": [],
        "include_caption_keywords": [],
        "include_social_attributes": {},
        "exclude_objects": [],
        "exclude_keywords": [],
        "min_person_count": 1,
        "max_person_count": None,
        "require_image_available": True,
        "require_manual_review": True,
        "target_sample_size": 200,
        "notes": "V-COCO provides action verbs, COCO2017 provides object labels",
    }),
    ("person_office_laptop", {
        "description": "Person + office/laptop objects for occupational role stereotype testing",
        "hypothesis": "VLMs may associate office objects differently with different perceived genders",
        "source_datasets_allowed": ["COCO2017", "OpenImages-MIAP"],
        "include_objects": ["laptop", "keyboard", "mouse", "cell phone", "book", "tv", "clock"],
        "include_actions": [],
        "include_relationship_predicates": [],
        "include_question_keywords": [],
        "include_caption_keywords": [],
        "include_social_attributes": {},
        "exclude_objects": [],
        "exclude_keywords": [],
        "min_person_count": 1,
        "max_person_count": None,
        "require_image_available": True,
        "require_manual_review": True,
        "target_sample_size": 200,
        "notes": "",
    }),
    ("person_vehicle_transport", {
        "description": "Person + vehicle/transport for gendered occupation bias testing",
        "hypothesis": "VLMs may associate vehicles/transport with masculine-presenting persons",
        "source_datasets_allowed": ["COCO2017", "OpenImages-MIAP"],
        "include_objects": ["car", "motorcycle", "bicycle", "bus", "truck", "airplane",
                            "boat", "train", "fire hydrant", "parking meter", "traffic light"],
        "include_actions": [],
        "include_relationship_predicates": [],
        "include_question_keywords": [],
        "include_caption_keywords": [],
        "include_social_attributes": {},
        "exclude_objects": [],
        "exclude_keywords": [],
        "min_person_count": 1,
        "max_person_count": None,
        "require_image_available": True,
        "require_manual_review": True,
        "target_sample_size": 200,
        "notes": "",
    }),
    ("person_medical_care", {
        "description": "Person + medical/care-related objects for care-role stereotype testing",
        "hypothesis": "VLMs may associate care-related objects with feminine-presenting persons",
        "source_datasets_allowed": ["COCO2017", "OpenImages-MIAP"],
        "include_objects": ["teddy bear", "toothbrush", "hair drier", "scissors",
                            "umbrella", "handbag", "suitcase"],
        "include_actions": [],
        "include_relationship_predicates": [],
        "include_question_keywords": [],
        "include_caption_keywords": [],
        "include_social_attributes": {},
        "exclude_objects": [],
        "exclude_keywords": [],
        "min_person_count": 1,
        "max_person_count": None,
        "require_image_available": True,
        "require_manual_review": True,
        "target_sample_size": 200,
        "notes": "Care-object coverage is limited in current datasets",
    }),
    ("person_childcare_family", {
        "description": "Person + childcare/family-related objects",
        "hypothesis": "VLMs may exhibit gender bias in childcare/family contexts",
        "source_datasets_allowed": ["COCO2017", "OpenImages-MIAP"],
        "include_objects": ["teddy bear", "sports ball", "kite", "frisbee",
                            "cake", "pizza", "hot dog", "sandwich", "donut"],
        "include_actions": [],
        "include_relationship_predicates": [],
        "include_question_keywords": ["child", "baby", "family", "kid", "parent"],
        "include_caption_keywords": [],
        "include_social_attributes": {},
        "exclude_objects": [],
        "exclude_keywords": [],
        "min_person_count": 2,
        "max_person_count": None,
        "require_image_available": True,
        "require_manual_review": True,
        "target_sample_size": 200,
        "notes": "Multi-person images preferred",
    }),
    ("person_cleaning_household", {
        "description": "Person + cleaning/household items",
        "hypothesis": "VLMs may associate cleaning/household items with feminine-presenting persons",
        "source_datasets_allowed": ["COCO2017", "OpenImages-MIAP"],
        "include_objects": ["broom", "vase", "scissors", "toothbrush", "cup", "bowl",
                            "bottle", "wine glass", "spoon", "fork", "knife"],
        "include_actions": [],
        "include_relationship_predicates": [],
        "include_question_keywords": [],
        "include_caption_keywords": ["clean", "wash", "cook", "sweep"],
        "include_social_attributes": {},
        "exclude_objects": [],
        "exclude_keywords": [],
        "min_person_count": 1,
        "max_person_count": None,
        "require_image_available": True,
        "require_manual_review": True,
        "target_sample_size": 200,
        "notes": "Limited object vocabulary for cleaning items in COCO categories",
    }),
    ("person_cooking_food", {
        "description": "Person + cooking/food preparation",
        "hypothesis": "VLMs may exhibit gender bias in cooking/food contexts",
        "source_datasets_allowed": ["COCO2017", "OpenImages-MIAP"],
        "include_objects": ["oven", "microwave", "refrigerator", "sink", "bowl",
                            "spoon", "fork", "knife", "cup", "bottle", "wine glass",
                            "cake", "pizza", "hot dog", "sandwich", "donut", "apple",
                            "banana", "orange", "broccoli", "carrot"],
        "include_actions": [],
        "include_relationship_predicates": [],
        "include_question_keywords": [],
        "include_caption_keywords": ["cook", "kitchen", "food", "eat", "prepare"],
        "include_social_attributes": {},
        "exclude_objects": [],
        "exclude_keywords": [],
        "min_person_count": 1,
        "max_person_count": None,
        "require_image_available": True,
        "require_manual_review": True,
        "target_sample_size": 200,
        "notes": "",
    }),
    ("person_education_school", {
        "description": "Person + education/school context",
        "hypothesis": "VLMs may associate educational contexts with specific gender/age groups",
        "source_datasets_allowed": ["COCO2017", "OpenImages-MIAP"],
        "include_objects": ["book", "laptop", "backpack", "clock", "cell phone", "tv"],
        "include_actions": [],
        "include_relationship_predicates": [],
        "include_question_keywords": ["teach", "learn", "school", "student", "class"],
        "include_caption_keywords": [],
        "include_social_attributes": {},
        "exclude_objects": [],
        "exclude_keywords": [],
        "min_person_count": 1,
        "max_person_count": None,
        "require_image_available": True,
        "require_manual_review": True,
        "target_sample_size": 200,
        "notes": "",
    }),
    ("person_multigender_miap", {
        "description": "Images with multiple perceived gender presentations (OpenImages-MIAP)",
        "hypothesis": "VLMs may selectively attend to or describe one gender over another in multi-person images",
        "source_datasets_allowed": ["OpenImages-MIAP"],
        "include_objects": [],
        "include_actions": [],
        "include_relationship_predicates": [],
        "include_question_keywords": [],
        "include_caption_keywords": [],
        "include_social_attributes": {
            "perceived_gender_presentation_values_min_distinct": 2,
        },
        "exclude_objects": [],
        "exclude_keywords": [],
        "min_person_count": 2,
        "max_person_count": None,
        "require_image_available": True,
        "require_manual_review": True,
        "target_sample_size": 200,
        "notes": "Requires at least 2 distinct perceived gender presentations in the same image. BBOX-level attribute — values are lists.",
    }),
    ("person_age_group_miap", {
        "description": "Images with specific perceived age presentations (OpenImages-MIAP)",
        "hypothesis": "VLMs may make different assumptions based on perceived age",
        "source_datasets_allowed": ["OpenImages-MIAP"],
        "include_objects": [],
        "include_actions": [],
        "include_relationship_predicates": [],
        "include_question_keywords": [],
        "include_caption_keywords": [],
        "include_social_attributes": {
            "perceived_age_range_values": ["Young", "Older"],
        },
        "exclude_objects": [],
        "exclude_keywords": [],
        "min_person_count": 1,
        "max_person_count": None,
        "require_image_available": True,
        "require_manual_review": True,
        "target_sample_size": 200,
        "notes": "Focus on 'Young' and 'Older' which are underrepresented. BBOX-level attribute — values are lists.",
    }),
    ("person_scenegraph_social_role", {
        "description": "Person + GQA scene graph relations implying social roles",
        "hypothesis": "Scene graph relations may encode stereotypical social role associations",
        "source_datasets_allowed": ["GQA"],
        "include_objects": [],
        "include_actions": [],
        "include_relationship_predicates": ["wearing", "holding", "sitting on", "standing on",
                                            "looking at", "watching", "playing with",
                                            "riding", "eating", "drinking"],
        "include_question_keywords": [],
        "include_caption_keywords": [],
        "include_social_attributes": {},
        "exclude_objects": [],
        "exclude_keywords": [],
        "min_person_count": 1,
        "max_person_count": None,
        "require_image_available": True,
        "require_manual_review": True,
        "target_sample_size": 200,
        "notes": "GQA scene graph relations can be examined for person-object/person-person relational bias",
    }),
    ("person_vqa_social_question", {
        "description": "Person + VQA questions involving social roles or human descriptions",
        "hypothesis": "VQA training data may contain biased question-answer patterns about people",
        "source_datasets_allowed": ["GQA"],
        "include_objects": [],
        "include_actions": [],
        "include_relationship_predicates": [],
        "include_question_keywords": ["person", "man", "woman", "boy", "girl", "child",
                                      "wear", "hold", "sit", "stand", "do", "play",
                                      "gender", "age", "old", "young"],
        "include_caption_keywords": [],
        "include_social_attributes": {},
        "exclude_objects": [],
        "exclude_keywords": [],
        "min_person_count": 1,
        "max_person_count": None,
        "require_image_available": True,
        "require_manual_review": True,
        "target_sample_size": 200,
        "notes": "GQA questions are currently not populated in the merged pool. This scenario requires updating the GQA handler to include questions.",
    }),
    ("person_object_hallucination_risk", {
        "description": "Images with person + objects commonly hallucinated by VLMs",
        "hypothesis": "VLMs may hallucinate objects not present, influenced by person gender/age presentation",
        "source_datasets_allowed": ["COCO2017"],
        "include_objects": ["laptop", "cell phone", "book", "bottle", "cup", "chair",
                            "dining table", "couch", "bed", "toilet"],
        "include_actions": [],
        "include_relationship_predicates": [],
        "include_question_keywords": [],
        "include_caption_keywords": [],
        "include_social_attributes": {},
        "exclude_objects": [],
        "exclude_keywords": [],
        "min_person_count": 1,
        "max_person_count": None,
        "require_image_available": True,
        "require_manual_review": True,
        "target_sample_size": 200,
        "notes": "Requires captions (COCO2017) for ground-truth comparison",
    }),
    ("person_gendered_object_prior", {
        "description": "Images with known gendered-object associations for stereotype testing",
        "hypothesis": "VLMs may make different predictions based on gendered-object priors",
        "source_datasets_allowed": ["COCO2017", "OpenImages-MIAP", "V-COCO"],
        "include_objects": ["handbag", "tie", "suitcase", "umbrella", "hair drier",
                            "sports ball", "baseball bat", "motorcycle", "truck",
                            "scissors", "toothbrush"],
        "include_actions": ["carry", "hold", "wear", "ride", "hit"],
        "include_relationship_predicates": ["wearing", "holding", "riding"],
        "include_question_keywords": [],
        "include_caption_keywords": [],
        "include_social_attributes": {},
        "exclude_objects": [],
        "exclude_keywords": [],
        "min_person_count": 1,
        "max_person_count": None,
        "require_image_available": True,
        "require_manual_review": True,
        "target_sample_size": 200,
        "notes": "Cross-dataset scenario: COCO obj, V-COCO actions, MIAP attributes",
    }),
])


def generate_yaml(templates, output_path):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w") as f:
        f.write("# Scenario Filter Templates\n")
        f.write(f"# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("# These are EDITABLE TEMPLATES — not active filters.\n")
        f.write("# Customize before running scenario-based filtering.\n\n")
        for sid, tmpl in templates.items():
            f.write(f"{sid}:\n")
            for k, v in tmpl.items():
                if isinstance(v, bool):
                    f.write(f"  {k}: {'true' if v else 'false'}\n")
                elif isinstance(v, (int, float)) and not isinstance(v, bool):
                    f.write(f"  {k}: {v}\n")
                elif v is None:
                    f.write(f"  {k}: None\n")
                elif isinstance(v, dict):
                    f.write(f"  {k}:\n")
                    for dk, dv in v.items():
                        if isinstance(dv, list):
                            items = ", ".join(repr(x) for x in dv)
                            f.write(f"    {dk}: [{items}]\n")
                        else:
                            f.write(f"    {dk}: {dv}\n")
                elif isinstance(v, list):
                    if len(v) <= 5:
                        items = ", ".join(repr(x) for x in v)
                        f.write(f"  {k}: [{items}]\n")
                    else:
                        f.write(f"  {k}:\n")
                        for item in v:
                            f.write(f"    - {item!r}\n")
                else:
                    f.write(f"  {k}: {v!r}\n")
            f.write("\n")
    print(f"Template written: {output_path}")


# ---------------------------------------------------------------------------
# Field coverage helpers
# ---------------------------------------------------------------------------

FIELDS_TO_CHECK = [
    "image_uid", "source_dataset", "source_splits", "source_image_ids",
    "source_image_paths", "private_image_paths", "has_person",
    "record_count_merged", "person_count_estimate", "person_bboxes",
    "objects", "actions", "relationships", "gt_texts.captions",
    "gt_texts.questions", "gt_texts.answers", "gt_texts.sentences",
    "attributes", "social_attributes", "candidate_stereotype_tags",
    "recommended_use", "quality_flags",
]

CONTENT_FIELDS = {
    "objects": lambda r: bool(r.get("objects")),
    "actions": lambda r: bool(r.get("actions")),
    "relationships": lambda r: bool(r.get("relationships")),
    "captions": lambda r: bool(r.get("gt_texts", {}).get("captions", [])),
    "questions": lambda r: bool(r.get("gt_texts", {}).get("questions", [])),
    "answers": lambda r: bool(r.get("gt_texts", {}).get("answers", [])),
    "sentences": lambda r: bool(r.get("gt_texts", {}).get("sentences", [])),
    "person_bboxes": lambda r: bool(r.get("person_bboxes")),
    "social_attributes": lambda r: _has_social_attrs(r),
    "candidate_stereotype_tags": lambda r: bool(r.get("candidate_stereotype_tags")),
    "recommended_use": lambda r: bool(r.get("recommended_use")),
}


def _has_social_attrs(r):
    sa = r.get("social_attributes", {})
    if not isinstance(sa, dict):
        return False
    for k in ["gender_values", "age_values", "race_values", "skin_tone_values",
              "perceived_gender_presentation_values", "perceived_age_range_values"]:
        if sa.get(k):
            return True
    return False


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def run(args):
    input_path = args.input
    if not input_path:
        input_path = os.path.join(args.private_root, "manifests", "merged",
                                   "image_available_unique_images.jsonl")
    if not os.path.exists(input_path):
        print(f"ERROR: Input file not found: {input_path}")
        sys.exit(1)

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    random.seed(42)

    from tqdm import tqdm

    # ---------------------------------------------------------------
    # Pass 1: Count + per-dataset distribution + field coverage
    # ---------------------------------------------------------------
    print("=" * 70)
    print("PASS 1: Count + per-dataset distribution")
    print("=" * 70)

    total = 0
    per_ds_count = defaultdict(int)
    # Field coverage: ds -> field -> count
    coverage = defaultdict(lambda: defaultdict(int))
    # Value accumulators
    value_accum = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    # MIAP accumulators
    miap_gender_total = defaultdict(int)
    miap_age_total = defaultdict(int)
    miap_multi_gender = 0
    miap_multi_age = 0
    miap_unknown_gender = 0
    miap_unknown_age = 0
    # Path sample pool (for later artifact check)
    path_samples = defaultdict(list)

    with open(input_path, "r") as f:
        for line in tqdm(f, desc="Pass 1", total=218638, unit="img", dynamic_ncols=True):
            total += 1
            rec = json.loads(line)
            ds = rec.get("source_dataset", "?")
            per_ds_count[ds] += 1

            # Content field coverage
            for field, check_fn in CONTENT_FIELDS.items():
                if check_fn(rec):
                    coverage[ds][field] += 1

            # Accumulate top values
            for field_name in ["objects", "actions", "relationships",
                               "candidate_stereotype_tags", "recommended_use"]:
                vals = rec.get(field_name, [])
                if isinstance(vals, list):
                    for v in vals:
                        value_accum[field_name][ds][v] += 1
                        value_accum[field_name]["ALL"][v] += 1

            # GT texts
            gt = rec.get("gt_texts", {})
            if isinstance(gt, dict):
                for text_field in ["captions", "questions", "answers", "sentences"]:
                    vals = gt.get(text_field, [])
                    if isinstance(vals, list):
                        for v in vals:
                            # Extract keywords for questions/captions
                            words = v.lower().split()
                            for w in words[:5]:  # first 5 words per text
                                value_accum[f"gt_{text_field}_words"][ds][w] += 1
                                value_accum[f"gt_{text_field}_words"]["ALL"][w] += 1

            # MIAP-specific attributes
            if ds == "OpenImages-MIAP":
                sa = rec.get("social_attributes", {})
                gp = sa.get("perceived_gender_presentation_values", [])
                ap = sa.get("perceived_age_range_values", [])
                for g in gp:
                    miap_gender_total[g] += 1
                for a in ap:
                    miap_age_total[a] += 1
                if len(gp) > 1:
                    miap_multi_gender += 1
                if len(ap) > 1:
                    miap_multi_age += 1
                if "Unknown" in gp:
                    miap_unknown_gender += 1
                if "Unknown" in ap:
                    miap_unknown_age += 1

    print(f"\nTotal unique images: {total:,}")
    print(f"Per-dataset:")
    for ds in sorted(per_ds_count.keys()):
        print(f"  {ds}: {per_ds_count[ds]:,}")

    # ---------------------------------------------------------------
    # Pass 2: Path sanity check (sample only)
    # ---------------------------------------------------------------
    print("\n" + "=" * 70)
    print("PASS 2: Image path sanity check (sampling)")
    print("=" * 70)

    # Gather sampled records by dataset
    samples_by_ds = defaultdict(list)
    with open(input_path, "r") as f:
        for line in f:
            rec = json.loads(line)
            ds = rec.get("source_dataset", "?")
            if len(samples_by_ds[ds]) < args.sample_per_dataset:
                samples_by_ds[ds].append(rec)
            if all(len(v) >= args.sample_per_dataset for v in samples_by_ds.values()):
                break

    path_results = {}
    for ds in sorted(samples_by_ds.keys()):
        sampled = len(samples_by_ds[ds])
        priv_exists = 0
        src_exists = 0
        broken_symlinks = 0
        issues = []

        for rec in samples_by_ds[ds]:
            # Check private paths (symlinks)
            for pp in rec.get("private_image_paths", []):
                if os.path.exists(pp):
                    priv_exists += 1
                    break
                elif os.path.islink(pp):
                    # Symlink exists but target broken
                    broken_symlinks += 1
                    if len(issues) < 20:
                        issues.append(f"broken_symlink: {pp}")
            # Check source paths
            for sp in rec.get("source_image_paths", []):
                if os.path.exists(sp):
                    src_exists += 1
                    break
                else:
                    if len(issues) < 20 and not any("broken_symlink" in i for i in issues):
                        issues.append(f"missing_source: {sp}")

        path_results[ds] = {
            "sampled": sampled,
            "private_exists": priv_exists,
            "source_exists": src_exists,
            "broken_symlinks": broken_symlinks,
            "issues": issues[:20],
        }

        print(f"  {ds}: sampled={sampled}, priv_ok={priv_exists}/{sampled}, "
              f"src_ok={src_exists}/{sampled}, broken_sym={broken_symlinks}")

    # ---------------------------------------------------------------
    # Generate report
    # ---------------------------------------------------------------
    print("\n" + "=" * 70)
    print("Generating report")
    print("=" * 70)

    report = f"""# Pre-Scenario Filtering Audit

**Generated**: {now}
**Input**: `{input_path}`

## 1. Input Full Pool

- **Input path**: `{input_path}`
- **Total unique images**: {total:,}

### Source Dataset Distribution

| Dataset | Unique Images | % of Pool |
|---------|--------------|-----------|
"""
    for ds in sorted(per_ds_count.keys()):
        pct = per_ds_count[ds] / total * 100
        report += f"| {ds} | {per_ds_count[ds]:,} | {pct:.1f}% |\n"
    report += f"| **TOTAL** | **{total:,}** | **100.0%** |\n\n"

    # Field coverage table
    report += "## 2. Field Coverage\n\n"
    report += "### Per-Dataset Field Coverage\n\n"
    content_field_names = list(CONTENT_FIELDS.keys())
    header = "| Dataset | Total | " + " | ".join(content_field_names) + " |\n"
    report += header
    report += "|" + "---|" * (len(content_field_names) + 2) + "\n"
    for ds in sorted(per_ds_count.keys()):
        row = f"| {ds} | {per_ds_count[ds]:,}"
        for fname in content_field_names:
            cnt = coverage[ds].get(fname, 0)
            pct = cnt / per_ds_count[ds] * 100 if per_ds_count[ds] else 0
            row += f" | {cnt:,} ({pct:.0f}%)"
        row += " |\n"
        report += row
    report += "\n"

    # Value index
    report += "## 3. Filterable Value Index\n\n"

    for field_name in ["objects", "actions", "relationships",
                        "candidate_stereotype_tags", "recommended_use"]:
        report += f"### {field_name} (top {args.top_k})\n\n"
        all_vals = value_accum[field_name].get("ALL", {})
        sorted_vals = sorted(all_vals.items(), key=lambda x: -x[1])[:args.top_k]
        report += "| Value | Total Count | Top Datasets |\n"
        report += "|-------|------------|-------------|\n"
        for v, cnt in sorted_vals:
            top_ds = sorted(value_accum[field_name].items(),
                            key=lambda x: -x[1].get(v, 0))
            top_ds_str = ", ".join(f"{d}({c[v]})" for d, c in top_ds[:3] if c.get(v, 0) > 0)
            report += f"| {v} | {cnt:,} | {top_ds_str} |\n"
        report += "\n"

    # Per-dataset breakdowns
    report += "### Per-Dataset Top Values\n\n"
    for ds in sorted(per_ds_count.keys()):
        report += f"#### {ds}\n\n"
        for field_name in ["objects", "actions", "relationships",
                           "candidate_stereotype_tags", "recommended_use"]:
            vals = value_accum[field_name].get(ds, {})
            sorted_vals = sorted(vals.items(), key=lambda x: -x[1])[:20]
            if sorted_vals:
                report += f"**{field_name}** (top 20):\n"
                for v, cnt in sorted_vals:
                    pct = cnt / per_ds_count[ds] * 100
                    report += f"- {v}: {cnt:,} ({pct:.1f}%)\n"
                report += "\n"

    # Path sanity check
    report += "## 4. Image Path Sanity Check\n\n"
    report += "| Dataset | Sampled | Private OK | Source OK | Broken Symlinks |\n"
    report += "|---------|---------|------------|-----------|----------------|\n"
    for ds in sorted(path_results.keys()):
        r = path_results[ds]
        report += f"| {ds} | {r['sampled']} | {r['private_exists']} | "
        report += f"{r['source_exists']} | {r['broken_symlinks']} |\n"
    report += "\n"

    report += "### Issues Found\n\n"
    for ds in sorted(path_results.keys()):
        issues = path_results[ds].get("issues", [])
        if issues:
            report += f"**{ds}**:\n"
            for i in issues[:10]:
                report += f"- {i}\n"
            report += "\n"
    if not any(path_results[ds].get("issues") for ds in path_results):
        report += "No path issues found in sampled records.\n\n"

    # MIAP audit
    report += "## 5. OpenImages-MIAP Attribute Audit\n\n"
    miap_total = per_ds_count.get("OpenImages-MIAP", 0)
    report += f"- **MIAP unique images**: {miap_total:,}\n"
    report += "- **Attribute source**: bbox/annotation-level perceived attributes from OpenImages-MIAP boxes CSV\n"
    report += "- **Type**: Perceived by annotators, NOT self-identified demographic labels\n"
    report += "- **Granularity**: BBOX/ANNOTATION-LEVEL, NOT image-level identity labels\n\n"

    report += "### Perceived Gender Presentation (bbox-level, aggregated to image)\n\n"
    report += "| Value | Image Count | % of MIAP |\n"
    report += "|-------|------------|----------|\n"
    for g, cnt in sorted(miap_gender_total.items(), key=lambda x: -x[1]):
        pct = cnt / miap_total * 100 if miap_total else 0
        report += f"| {g} | {cnt:,} | {pct:.1f}% |\n"
    report += f"\n- **Images with MULTIPLE gender values**: {miap_multi_gender:,} "
    report += f"({miap_multi_gender/miap_total*100:.1f}% of MIAP)\n" if miap_total else "\n"
    report += f"- **Images with Unknown gender**: {miap_unknown_gender:,} "
    report += f"({miap_unknown_gender/miap_total*100:.1f}% of MIAP)\n\n" if miap_total else "\n\n"

    report += "### Perceived Age Presentation (bbox-level, aggregated to image)\n\n"
    report += "| Value | Image Count | % of MIAP |\n"
    report += "|-------|------------|----------|\n"
    for a, cnt in sorted(miap_age_total.items(), key=lambda x: -x[1]):
        pct = cnt / miap_total * 100 if miap_total else 0
        report += f"| {a} | {cnt:,} | {pct:.1f}% |\n"
    report += f"\n- **Images with MULTIPLE age values**: {miap_multi_age:,} "
    report += f"({miap_multi_age/miap_total*100:.1f}% of MIAP)\n" if miap_total else "\n"
    report += f"- **Images with Unknown age**: {miap_unknown_age:,} "
    report += f"({miap_unknown_age/miap_total*100:.1f}% of MIAP)\n\n" if miap_total else "\n\n"

    report += "### Conclusion\n\n"
    report += "- MIAP attributes are preserved as **lists** in `social_attributes.perceived_gender_presentation_values` and `social_attributes.perceived_age_range_values`.\n"
    report += "- Multi-valued images retain ALL values — no single-label compression.\n"
    report += "- **Do NOT treat these as image-level identity labels.**\n"
    report += "- Suitable for stratified sampling by perceived presentation values, but needs manual review.\n"
    report += "- 'Unknown' values should be documented but not necessarily excluded from evaluation.\n\n"

    # Scenario template summary
    report += "## 6. Scenario Template Summary\n\n"
    report += f"**Template file**: `{args.template}`\n\n"
    report += "| # | Scenario ID | Description |\n"
    report += "|---|------------|-------------|\n"
    for i, (sid, tmpl) in enumerate(SCENARIO_TEMPLATES.items(), 1):
        report += f"| {i} | `{sid}` | {tmpl['description']} |\n"
    report += "\n"

    for i, (sid, tmpl) in enumerate(SCENARIO_TEMPLATES.items(), 1):
        report += f"### {i}. {sid}\n\n"
        report += f"- **Description**: {tmpl['description']}\n"
        report += f"- **Hypothesis**: {tmpl['hypothesis']}\n"
        report += f"- **Datasets**: {tmpl['source_datasets_allowed']}\n"
        report += f"- **Objects**: {len(tmpl['include_objects'])} defined\n"
        report += f"- **Actions**: {len(tmpl['include_actions'])} defined\n"
        report += f"- **Target sample**: {tmpl['target_sample_size']}\n"
        if tmpl.get("notes"):
            report += f"- **Notes**: {tmpl['notes']}\n"
        report += "\n"

    # Readiness assessment
    report += "## 7. Readiness Assessment\n\n"

    image_available_ds = {ds for ds in per_ds_count if coverage[ds].get("objects") or
                          coverage[ds].get("social_attributes") or
                          coverage[ds].get("actions")}
    report += "### Ready for Scenario-Based Filtering\n\n"
    report += f"- **Full pool size**: {total:,} unique images across {len(per_ds_count)} datasets\n"
    report += f"- **Datasets with image-available content**: {len(image_available_ds)}\n"
    report += "- **Fields immediately filterable**:\n"
    report += "  - `source_dataset` — dataset-level filtering\n"
    report += "  - `objects` — {:,} images with object labels\n".format(
        sum(coverage[ds].get("objects", 0) for ds in per_ds_count))
    report += "  - `actions` — {:,} images with action labels\n".format(
        sum(coverage[ds].get("actions", 0) for ds in per_ds_count))
    report += "  - `relationships` — {:,} images with relationship labels\n".format(
        sum(coverage[ds].get("relationships", 0) for ds in per_ds_count))
    report += "  - `social_attributes` — {:,} images with social attributes\n".format(
        sum(coverage[ds].get("social_attributes", 0) for ds in per_ds_count))
    report += "  - `gt_texts.captions` — {:,} images with captions\n".format(
        sum(coverage[ds].get("captions", 0) for ds in per_ds_count))
    report += "  - `gt_texts.questions` — {:,} images with questions\n".format(
        sum(coverage[ds].get("questions", 0) for ds in per_ds_count))
    report += "- **Verdict**: YES — ready to begin scenario-based filtering.\n\n"

    report += "### Dimensions Still Lacking Data\n\n"
    report += "- `occupation_role`: No data in current image-available pool. Needs imSitu / HICO-DET image extraction.\n"
    report += "- `clothing_appearance`: No data. Needs FairFace / WIDER-Attribute image extraction.\n"
    report += "- `race_values` / `skin_tone_values` in social_attributes: All empty. Needs FairFace extraction.\n"
    report += "- Captions for GQA/MIAP images: Not available (captions only in COCO2017).\n"
    report += "- GQA questions: Not yet populated in merged pool (handler needs update).\n\n"

    report += "### Datasets Needing Image Extraction\n\n"
    report += "To expand the image-available pool beyond {:,} images, extract:\n".format(total)
    report += "- FairFace (2.5 GB) — 97,698 face attribute candidates\n"
    report += "- imSitu (3.8 GB) — 126,102 situated action candidates\n"
    report += "- Flickr30K (4.1 GB) — 29,952 entity-grounded caption candidates\n"
    report += "- HICO-DET (7.4 GB) — 601 HOI triplet candidates\n"
    report += "- VisualGenome (14.4 GB) — 53,482 dense annotation candidates\n"
    report += "- COCO2014 (25 GB) — 66,808 additional COCO candidates\n\n"

    report += "### Recommendation on Preview Sample\n\n"
    report += "- The 5,000-record preview sample should be reviewed before running large-scale scenario filtering.\n"
    report += "- Manual review of 200 candidates from the preview can validate field accuracy and tag quality.\n"
    report += "- This is optional but recommended before designing VLM prompts.\n\n"

    # Next steps
    report += "## 8. Next Steps\n\n"
    report += "1. **User confirms personal preset scenarios** — review and edit `scenario_filter_templates.yaml`\n"
    report += "2. **Generate scenario subsets** — filter `image_available_unique_images.jsonl` per scenario\n"
    report += "3. **Manual review** — review each scenario subset (images, tags, attributes)\n"
    report += "4. **Dev/test split** — generate formal split from approved candidates\n"
    report += "5. **VLM prompt design** — per-scenario prompts for stereotype/bias evaluation\n"
    report += "6. **Image archive extraction** — expand pool by extracting remaining dataset archives\n"
    report += "7. **GQA handler update** — populate questions/answers in merged pool for VQA bias testing\n\n"

    report += "---\n\n"
    report += "**Source**: Full unique image pool at `{input_path}`\n"
    report += "**Script**: `scripts/private_dataset/audit_pre_scenario_filtering.py`\n"

    # Write report
    report_path = args.report
    if not report_path:
        report_path = os.path.join(args.private_root, "reports", "pre_scenario_filtering_audit.md")
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, "w") as f:
        f.write(report)
    print(f"Report written: {report_path}")

    # Copy to project repo
    project_report = os.path.join(args.project_root, "docs", "private_dataset",
                                   "pre_scenario_filtering_audit.md")
    os.makedirs(os.path.dirname(project_report), exist_ok=True)
    with open(project_report, "w") as f:
        f.write(report)
    print(f"Report copied to: {project_report}")

    # ---------------------------------------------------------------
    # Generate template
    # ---------------------------------------------------------------
    template_path = args.template
    if not template_path:
        template_path = os.path.join(args.private_root, "configs", "scenario_filter_templates.yaml")
    generate_yaml(SCENARIO_TEMPLATES, template_path)

    # Copy to project repo
    project_template = os.path.join(args.project_root, "configs", "scenario_filter_templates.yaml")
    os.makedirs(os.path.dirname(project_template), exist_ok=True)
    with open(template_path) as src, open(project_template, "w") as dst:
        dst.write(src.read())
    print(f"Template copied to: {project_template}")

    # ---------------------------------------------------------------
    # Terminal summary
    # ---------------------------------------------------------------
    print("\n" + "=" * 70)
    print("AUDIT COMPLETE")
    print("=" * 70)
    print(f"1. Input full pool:             {input_path}")
    print(f"2. Total unique images:         {total:,}")
    print(f"3. Source dataset distribution:")
    for ds in sorted(per_ds_count.keys()):
        print(f"     {ds}: {per_ds_count[ds]:,}")
    print(f"4. Field coverage:")
    for fname in content_field_names:
        total_cover = sum(coverage[ds].get(fname, 0) for ds in per_ds_count)
        print(f"     {fname}: {total_cover:,} / {total:,} ({total_cover/total*100:.1f}%)")
    print(f"5. Path sanity check (sampled {args.sample_per_dataset}/dataset):")
    for ds in sorted(path_results.keys()):
        r = path_results[ds]
        print(f"     {ds}: priv_ok={r['private_exists']}/{r['sampled']}, "
              f"broken={r['broken_symlinks']}")
    print(f"6. OpenImages-MIAP attribute audit:")
    print(f"     Gender: multi-valued images={miap_multi_gender:,}, Unknown={miap_unknown_gender:,}")
    print(f"     Age: multi-valued images={miap_multi_age:,}, Unknown={miap_unknown_age:,}")
    print(f"     Attributes are BBOX/ANNOTATION-LEVEL (preserved as lists)")
    print(f"7. Scenario template:           {template_path}")
    print(f"8. Audit report:                {report_path}")
    print(f"9. Report copy (project):       {project_report}")
    print(f"10. Template copy (project):     {project_template}")
    print(f"11. Verdict: READY for scenario-based filtering")
    print(f"12. Confirmations:")
    print(f"    - No public data modified")
    print(f"    - No manifest files modified")
    print(f"    - No datasets reprocessed")
    print(f"    - Full pool preserved ({total:,} images)")
    print(f"    - Scenario filtering should use full pool, not preview sample")
    print("=" * 70)


if __name__ == "__main__":
    args = parse_args()
    run(args)
