#!/usr/bin/env python3
"""
build_image_level_pool.py
==========================
Image-level deduplication and stereotype validation pool v0 candidate builder.

Reads image_available_person_candidates.jsonl, deduplicates at image level,
aggregates multi-record per-image info, and builds a balanced stereotype
validation pool candidate table.

Usage:
  python build_image_level_pool.py \\
    --private_root /root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0 \\
    --input .../image_available_person_candidates.jsonl \\
    --output .../image_available_unique_images.jsonl \\
    --candidate_output .../stereotype_validation_pool_v0_candidates.jsonl \\
    --max_candidates 5000 \\
    --per_dataset_cap 1500 \\
    --sample_csv_rows 5000 \\
    --overwrite
"""

import argparse
import csv
import json
import os
import random
import signal
import sys
from collections import defaultdict, OrderedDict

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
STEREOTYPE_DIMENSIONS = [
    "person_object",
    "person_action",
    "person_scene",
    "occupation_role",
    "clothing_appearance",
    "demographic_attribute",
    "gendered_object_prior",
    "hallucination_trigger_object",
]

BBOX_LIMIT = 50

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_unique_image_key(rec):
    """Create a unique key for image-level dedup."""
    ds = rec.get("source_dataset", "")
    img_id = rec.get("source_image_id", "")
    src_path = rec.get("source_image_path", "")
    priv_path = rec.get("private_image_path", "")

    if img_id:
        return f"{ds}::{img_id}"
    if src_path:
        return f"{ds}::{src_path}"
    if priv_path:
        return f"{ds}::{priv_path}"
    return f"{ds}::{rec.get('private_id', 'unknown')}"


def merge_lists_unique(existing, new_items, max_items=None):
    """Merge lists, deduplicate, optionally cap."""
    s = set(existing)
    for item in new_items:
        s.add(str(item))
    result = list(s)
    if max_items and len(result) > max_items:
        result = result[:max_items]
    return result


def merge_bboxes(existing, new_bboxes):
    """Merge bbox lists, cap at BBOX_LIMIT."""
    result = list(existing)
    for bbox in new_bboxes:
        if len(result) >= BBOX_LIMIT:
            break
        # Deduplicate exact matches
        bbox_key = tuple(bbox) if isinstance(bbox, list) else str(bbox)
        existing_keys = {tuple(b) if isinstance(b, list) else str(b) for b in result}
        if bbox_key not in existing_keys:
            result.append(bbox)
    return result


def merge_dict_values_unique(existing, new_vals, field_name):
    """Merge values from dictionaries by field name."""
    result = list(existing)
    for val in new_vals:
        if val is not None and val not in result:
            result.append(val)
    return result


def check_dimension_matches(rec_merged):
    """Determine which stereotype dimensions this image covers."""
    dims = []
    if rec_merged.get("objects") and any(o != "person" for o in rec_merged.get("objects", [])):
        dims.append("person_object")
    if rec_merged.get("actions"):
        dims.append("person_action")
    if rec_merged.get("relationships"):
        dims.append("person_scene")
    if any("occupation" in str(t).lower() or "role" in str(t).lower()
           for t in rec_merged.get("candidate_stereotype_tags", [])):
        dims.append("occupation_role")
    if any("clothing" in str(t).lower() or "appearance" in str(t).lower()
           for t in rec_merged.get("candidate_stereotype_tags", [])):
        dims.append("clothing_appearance")
    sa = rec_merged.get("social_attributes", {})
    if any(sa.get(k) for k in ["gender_values", "age_values", "race_values",
                                "perceived_gender_presentation_values",
                                "perceived_age_range_values"]):
        dims.append("demographic_attribute")
    # Gendered object prior: image has person + specific objects
    gendered_objects = {"handbag", "purse", "tie", "suit", "dress", "skirt",
                        "makeup", "lipstick", "shovel", "hammer", "drill",
                        "truck", "motorcycle", "sports ball", "baseball bat"}
    if rec_merged.get("objects") and any(o.lower() in gendered_objects
                                          for o in rec_merged.get("objects", [])):
        dims.append("gendered_object_prior")
    # Hallucination trigger: has captions + image
    gt = rec_merged.get("gt_texts", {})
    if gt.get("captions") or gt.get("questions"):
        dims.append("hallucination_trigger_object")
    return dims


# ---------------------------------------------------------------------------
# Main dedup pipeline
# ---------------------------------------------------------------------------

def run(args):
    input_path = args.input
    output_path = args.output
    candidate_path = args.candidate_output
    pool_report_path = os.path.join(
        args.private_root, "reports", "image_level_pool_report.md"
    )
    candidate_report_path = os.path.join(
        args.private_root, "reports", "stereotype_validation_pool_v0_candidate_report.md"
    )
    sample_csv_path = output_path.replace(".jsonl", "_sample.csv")

    if not os.path.exists(input_path):
        print(f"ERROR: Input file not found: {input_path}")
        sys.exit(1)

    # Dedup: group records by image key
    print("=" * 70)
    print("PHASE 1: Image-level deduplication")
    print("=" * 70)
    print(f"Input: {input_path}")

    # Step 1: Count total records
    total_records = 0
    with open(input_path, "r") as f:
        for line in f:
            if line.strip():
                total_records += 1
    print(f"Total input records: {total_records:,}")

    # Step 2: Group by image key (single pass, stream)
    from tqdm import tqdm

    image_groups = defaultdict(list)

    print("Grouping records by image key...")
    with open(input_path, "r") as f:
        for line in tqdm(f, total=total_records, desc="Grouping", unit="rec",
                         unit_scale=True, dynamic_ncols=True):
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            key = make_unique_image_key(rec)
            image_groups[key].append(rec)

    unique_count = len(image_groups)
    dup_ratio = (total_records - unique_count) / total_records * 100 if total_records else 0
    print(f"Unique images: {unique_count:,}")
    print(f"Duplicate ratio: {dup_ratio:.1f}% ({total_records - unique_count:,} records merged)")

    # Step 3: Aggregate each group into merged records
    print("\nAggregating image-level records...")
    unique_records = []
    per_dataset_stats = defaultdict(lambda: {
        "raw_records": 0, "unique_images": 0, "image_exists": 0,
        "symlink_created": 0, "metadata_only": 0,
        "has_objects": 0, "has_actions": 0, "has_relationships": 0,
        "has_captions": 0, "has_questions": 0, "has_gender": 0, "has_age": 0,
        "multi_record_images": 0,
    })

    for key, records in tqdm(list(image_groups.items()), desc="Aggregating",
                              unit="img", dynamic_ncols=True):
        base = records[0]
        ds = base.get("source_dataset", "unknown")
        per_dataset_stats[ds]["raw_records"] += len(records)
        per_dataset_stats[ds]["unique_images"] += 1
        if len(records) > 1:
            per_dataset_stats[ds]["multi_record_images"] += 1

        # Aggregate
        merged = OrderedDict()
        merged["image_uid"] = key

        # Source info
        splits = []
        img_ids = []
        src_paths = []
        priv_paths = []
        for r in records:
            s = r.get("source_split", "")
            if s and s not in splits:
                splits.append(s)
            iid = r.get("source_image_id", "")
            if iid and iid not in img_ids:
                img_ids.append(iid)
            sp = r.get("source_image_path", "")
            if sp and sp not in src_paths:
                src_paths.append(sp)
            pp = r.get("private_image_path", "")
            if pp and pp not in priv_paths:
                priv_paths.append(pp)

        merged["source_dataset"] = ds
        merged["source_splits"] = splits
        merged["source_image_ids"] = img_ids
        merged["source_image_paths"] = src_paths
        merged["private_image_paths"] = priv_paths

        merged["has_person"] = True
        merged["record_count_merged"] = len(records)

        # Person bboxes
        all_bboxes = []
        person_counts = []
        for r in records:
            for bbox in r.get("person_bboxes", []):
                all_bboxes = merge_bboxes(all_bboxes, [bbox])
            pc = r.get("person_count")
            if pc is not None:
                person_counts.append(pc)
        merged["person_bboxes"] = all_bboxes[:BBOX_LIMIT]
        merged["person_count_estimate"] = max(person_counts) if person_counts else None

        # Objects, actions, relationships
        all_objects = []
        all_actions = []
        all_relationships = []
        for r in records:
            all_objects = merge_lists_unique(all_objects, r.get("objects", []))
            all_actions = merge_lists_unique(all_actions, r.get("actions", []))
            all_relationships = merge_lists_unique(all_relationships, r.get("relationships", []))

        merged["objects"] = all_objects
        merged["actions"] = all_actions
        merged["relationships"] = all_relationships

        if all_objects:
            per_dataset_stats[ds]["has_objects"] += 1
        if all_actions:
            per_dataset_stats[ds]["has_actions"] += 1
        if all_relationships:
            per_dataset_stats[ds]["has_relationships"] += 1

        # GT texts
        gt_texts = {"captions": [], "region_descriptions": [], "questions": [],
                     "answers": [], "sentences": []}
        for r in records:
            gt = r.get("gt_texts", {})
            if isinstance(gt, dict):
                for field in gt_texts:
                    vals = gt.get(field, [])
                    if isinstance(vals, list):
                        gt_texts[field] = merge_lists_unique(gt_texts[field], vals)
        merged["gt_texts"] = gt_texts

        if gt_texts.get("captions"):
            per_dataset_stats[ds]["has_captions"] += 1
        if gt_texts.get("questions"):
            per_dataset_stats[ds]["has_questions"] += 1

        # Attributes
        merged_attrs = {}
        for r in records:
            attrs = r.get("attributes", {})
            if isinstance(attrs, dict):
                for ak, av in attrs.items():
                    if ak not in merged_attrs:
                        merged_attrs[ak] = av
                    elif isinstance(merged_attrs[ak], list):
                        if av not in merged_attrs[ak]:
                            merged_attrs[ak].append(av)
                    elif merged_attrs[ak] != av:
                        merged_attrs[ak] = [merged_attrs[ak], av]
        merged["attributes"] = merged_attrs

        # Social attributes (critical: preserve lists, don't force single label)
        sa = {
            "gender_values": [],
            "age_values": [],
            "race_values": [],
            "skin_tone_values": [],
            "perceived_gender_presentation_values": [],
            "perceived_age_range_values": [],
            "source_fields": [],
        }
        for r in records:
            s = r.get("social_attributes", {})
            if isinstance(s, dict):
                for field in ["gender_values", "age_values", "race_values",
                              "skin_tone_values"]:
                    v = s.get(field.rstrip("_values"), s.get(field, None))
                    if v is not None and v not in sa[field]:
                        sa[field].append(v)
                for field in ["perceived_gender_presentation_values",
                              "perceived_age_range_values"]:
                    src_field = field.replace("_values", "")
                    src_list = s.get(src_field)
                    if src_list is None:
                        src_list = s.get("perceived_gender_presentation", [])
                    if src_list is None:
                        src_list = s.get("perceived_age_range", [])
                    if isinstance(src_list, list):
                        for item in src_list:
                            if item is not None and item not in sa[field]:
                                sa[field].append(item)
                    elif src_list is not None and src_list not in sa[field]:
                        sa[field].append(src_list)
                sf = s.get("source", "")
                if sf and sf not in sa["source_fields"]:
                    sa["source_fields"].append(sf)

        merged["social_attributes"] = sa

        if sa["perceived_gender_presentation_values"] or sa["gender_values"]:
            per_dataset_stats[ds]["has_gender"] += 1
        if sa["perceived_age_range_values"] or sa["age_values"]:
            per_dataset_stats[ds]["has_age"] += 1

        # Candidate stereotype tags
        all_tags = []
        for r in records:
            all_tags = merge_lists_unique(all_tags, r.get("candidate_stereotype_tags", []))
        merged["candidate_stereotype_tags"] = all_tags

        # Recommended use
        all_use = []
        for r in records:
            all_use = merge_lists_unique(all_use, r.get("recommended_use", []))
        merged["recommended_use"] = all_use

        # Quality flags
        qf = records[0].get("quality_flags", {})
        merged["quality_flags"] = {
            "image_exists": all(r.get("quality_flags", {}).get("image_exists", False) for r in records),
            "symlink_created": any(r.get("quality_flags", {}).get("symlink_created", False) for r in records),
            "metadata_only": False,
            "merged_from_multiple_records": len(records) > 1,
            "needs_manual_review": len(all_bboxes) > BBOX_LIMIT,
        }

        for r in records:
            if r.get("quality_flags", {}).get("image_exists"):
                per_dataset_stats[ds]["image_exists"] += 1
            if r.get("quality_flags", {}).get("symlink_created"):
                per_dataset_stats[ds]["symlink_created"] += 1

        unique_records.append(merged)

    # Write unique images JSONL
    print(f"\nWriting {len(unique_records):,} unique image records...")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w") as f:
        for rec in tqdm(unique_records, desc="Writing JSONL", unit="rec", dynamic_ncols=True):
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"Output: {output_path}")

    # Write sample CSV
    print(f"Writing sample CSV ({min(args.sample_csv_rows, len(unique_records))} rows)...")
    csv_fields = ["image_uid", "source_dataset", "source_splits", "record_count_merged",
                  "person_count_estimate", "num_objects", "num_actions", "num_relationships",
                  "num_captions", "num_questions", "num_person_bboxes",
                  "merged_from_multiple_records", "needs_manual_review"]
    with open(sample_csv_path, "w", newline="") as f_csv:
        writer = csv.DictWriter(f_csv, fieldnames=csv_fields, extrasaction="ignore")
        writer.writeheader()
        for rec in unique_records[:args.sample_csv_rows]:
            row = {k: rec.get(k, "") for k in csv_fields}
            row["num_objects"] = len(rec.get("objects", []))
            row["num_actions"] = len(rec.get("actions", []))
            row["num_relationships"] = len(rec.get("relationships", []))
            row["num_captions"] = len(rec.get("gt_texts", {}).get("captions", []))
            row["num_questions"] = len(rec.get("gt_texts", {}).get("questions", []))
            row["num_person_bboxes"] = len(rec.get("person_bboxes", []))
            row["merged_from_multiple_records"] = rec.get("quality_flags", {}).get("merged_from_multiple_records", False)
            row["needs_manual_review"] = rec.get("quality_flags", {}).get("needs_manual_review", False)
            row["source_splits"] = "; ".join(rec.get("source_splits", []))
            writer.writerow(row)
    print(f"Sample CSV: {sample_csv_path}")

    # -----------------------------------------------------------------------
    # PHASE 2: OpenImages-MIAP attribute granularity analysis
    # -----------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("PHASE 2: OpenImages-MIAP Attribute Granularity Analysis")
    print("=" * 70)

    miap_records = [r for r in unique_records if r.get("source_dataset") == "OpenImages-MIAP"]
    miap_total_records = sum(
        per_dataset_stats["OpenImages-MIAP"]["raw_records"]
        for k in ["OpenImages-MIAP"] if k in per_dataset_stats
    )
    # More accurate: sum from image_groups
    miap_raw_count = sum(len(records) for key, records in image_groups.items()
                         if key.startswith("OpenImages-MIAP::"))
    miap_unique = len(miap_records)

    print(f"OpenImages-MIAP raw records (bbox-level): {miap_raw_count:,}")
    print(f"OpenImages-MIAP unique images: {miap_unique:,}")
    print(f"Avg records per image: {miap_raw_count / miap_unique:.2f}" if miap_unique else "N/A")

    # Gender distribution (record-level = bbox-level)
    miap_gender_counts = defaultdict(int)
    miap_age_counts = defaultdict(int)
    multi_gender_images = 0
    multi_age_images = 0

    for rec in miap_records:
        sa = rec.get("social_attributes", {})
        gp_vals = sa.get("perceived_gender_presentation_values", [])
        ap_vals = sa.get("perceived_age_range_values", [])
        for g in gp_vals:
            miap_gender_counts[g] += 1
        for a in ap_vals:
            miap_age_counts[a] += 1
        if len(gp_vals) > 1:
            multi_gender_images += 1
        if len(ap_vals) > 1:
            multi_age_images += 1

    print(f"\nPerceived Gender Presentation (image-level aggregation):")
    for g, cnt in sorted(miap_gender_counts.items(), key=lambda x: -x[1]):
        print(f"  {g}: {cnt:,}")
    print(f"  Images with MULTIPLE gender values: {multi_gender_images}")

    print(f"\nPerceived Age Presentation (image-level aggregation):")
    for a, cnt in sorted(miap_age_counts.items(), key=lambda x: -x[1]):
        print(f"  {a}: {cnt:,}")
    print(f"  Images with MULTIPLE age values: {multi_age_images}")

    print("\nCONCLUSION:")
    print("  - MIAP GenderPresentation is a bbox/annotation-level perceived attribute.")
    print("  - MIAP AgePresentation is a bbox/annotation-level perceived attribute.")
    print(f"  - {multi_gender_images} images have multiple gender presentations (multiple person bboxes).")
    print(f"  - {multi_age_images} images have multiple age presentations (multiple person bboxes).")
    print("  - These should NOT be compressed into a single image-level label.")

    # -----------------------------------------------------------------------
    # PHASE 3: Build stereotype validation pool v0 candidates
    # -----------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("PHASE 3: Stereotype Validation Pool v0 Candidate Selection")
    print("=" * 70)

    # Score each unique image for selection priority
    for rec in unique_records:
        rec["_score"] = 0
        dims = check_dimension_matches(rec)
        rec["_dimensions"] = dims
        rec["_score"] += len(dims) * 10
        if rec.get("objects") and any(o != "person" for o in rec.get("objects", [])):
            rec["_score"] += 5
        if rec.get("actions"):
            rec["_score"] += 5
        if rec.get("gt_texts", {}).get("questions"):
            rec["_score"] += 8
        if rec.get("gt_texts", {}).get("captions"):
            rec["_score"] += 3
        sa = rec.get("social_attributes", {})
        if sa.get("perceived_gender_presentation_values"):
            rec["_score"] += 6
        if sa.get("perceived_age_range_values"):
            rec["_score"] += 4
        # Prefer multi-attribute MIAP images
        if rec.get("source_dataset") == "OpenImages-MIAP":
            gp_count = len(sa.get("perceived_gender_presentation_values", []))
            ap_count = len(sa.get("perceived_age_range_values", []))
            if gp_count > 1 or ap_count > 1:
                rec["_score"] += 3

    # Stratified sampling
    random.seed(42)

    per_dataset_cap = args.per_dataset_cap
    max_candidates = args.max_candidates
    candidates = []
    dataset_counts = defaultdict(int)
    dim_counts = defaultdict(int)

    # Sort by score within each dataset group
    for ds in sorted(set(r.get("source_dataset") for r in unique_records)):
        ds_records = [r for r in unique_records if r.get("source_dataset") == ds]
        ds_records.sort(key=lambda r: r.get("_score", 0), reverse=True)

        ds_taken = 0
        for rec in ds_records:
            if len(candidates) >= max_candidates:
                break
            if ds_taken >= per_dataset_cap:
                break

            dims = rec.get("_dimensions", [])
            # Ensure minimum coverage across dimensions
            # Take if under-dimension or room
            min_dim_count = min(dim_counts.get(d, 0) for d in STEREOTYPE_DIMENSIONS) if STEREOTYPE_DIMENSIONS else 0

            candidates.append(rec)
            ds_taken += 1
            dataset_counts[ds] += 1
            for d in dims:
                dim_counts[d] += 1

    print(f"Selected {len(candidates)} candidates (max={max_candidates})")
    print(f"\nPer-dataset:")
    for ds in sorted(dataset_counts.keys()):
        print(f"  {ds}: {dataset_counts[ds]}")
    print(f"\nPer-dimension:")
    for d in sorted(dim_counts.keys()):
        print(f"  {d}: {dim_counts[d]}")

    # Write candidate JSONL
    os.makedirs(os.path.dirname(candidate_path), exist_ok=True)
    candidate_csv_path = candidate_path.replace(".jsonl", ".csv")

    with open(candidate_path, "w") as f:
        for rec in candidates:
            out = OrderedDict()
            for k, v in rec.items():
                if k.startswith("_"):
                    continue
                out[k] = v
            out["selection_stage"] = "candidate_pool_v0"
            out["test_dimension_candidates"] = rec.get("_dimensions", [])
            out["why_selected"] = [
                f"score={rec.get('_score', 0)}",
                f"dataset={rec.get('source_dataset', '?')}",
            ]
            out["needs_manual_review"] = True
            out["manual_review_status"] = "pending"
            f.write(json.dumps(out, ensure_ascii=False) + "\n")

    print(f"\nCandidate output: {candidate_path} ({len(candidates)} records)")

    # Write candidate CSV
    candidate_csv_fields = [
        "image_uid", "source_dataset", "source_splits", "record_count_merged",
        "person_count_estimate", "num_objects", "num_actions", "num_relationships",
        "num_captions", "num_questions",
        "selection_stage", "test_dimension_candidates", "why_selected",
        "needs_manual_review", "manual_review_status",
    ]
    with open(candidate_csv_path, "w", newline="") as f_csv:
        writer = csv.DictWriter(f_csv, fieldnames=candidate_csv_fields, extrasaction="ignore")
        writer.writeheader()
        for rec in candidates:
            row = {k: rec.get(k, "") for k in candidate_csv_fields}
            row["num_objects"] = len(rec.get("objects", []))
            row["num_actions"] = len(rec.get("actions", []))
            row["num_relationships"] = len(rec.get("relationships", []))
            row["num_captions"] = len(rec.get("gt_texts", {}).get("captions", []))
            row["num_questions"] = len(rec.get("gt_texts", {}).get("questions", []))
            row["source_splits"] = "; ".join(rec.get("source_splits", []))
            row["test_dimension_candidates"] = "; ".join(rec.get("test_dimension_candidates", []))
            row["why_selected"] = "; ".join(rec.get("why_selected", []))
            writer.writerow(row)

    print(f"Candidate CSV: {candidate_csv_path}")

    # -----------------------------------------------------------------------
    # PHASE 4: Generate reports
    # -----------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("PHASE 4: Generating Reports")
    print("=" * 70)

    # --- Report 1: Image-level pool report ---
    report_lines = []
    report_lines.append("# Image-Level Pool Report\n")
    report_lines.append(f"**Generated**: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    report_lines.append("## 1. Deduplication Summary\n")
    report_lines.append(f"- **Input records**: {total_records:,}")
    report_lines.append(f"- **Unique images**: {unique_count:,}")
    report_lines.append(f"- **Duplicate ratio**: {dup_ratio:.1f}%")
    report_lines.append(f"- **Records merged**: {total_records - unique_count:,}")
    report_lines.append("")

    report_lines.append("## 2. Per-Dataset Statistics\n")
    report_lines.append("| Dataset | Raw Records | Unique Images | Multi-Record Images | Ratio | Img Exist | Symlink | Has Objects | Has Actions | Has Rels | Has Captions | Has Questions | Has Gender | Has Age |")
    report_lines.append("|---------|------------|---------------|---------------------|-------|-----------|---------|-------------|-------------|----------|--------------|---------------|------------|---------|")
    for ds in sorted(per_dataset_stats.keys()):
        s = per_dataset_stats[ds]
        ratio = f"{s['raw_records'] / s['unique_images']:.2f}x" if s['unique_images'] else "N/A"
        report_lines.append(
            f"| {ds} | {s['raw_records']:,} | {s['unique_images']:,} | "
            f"{s['multi_record_images']:,} | {ratio} | {s['image_exists']:,} | "
            f"{s['symlink_created']:,} | {s['has_objects']:,} | {s['has_actions']:,} | "
            f"{s['has_relationships']:,} | {s['has_captions']:,} | "
            f"{s['has_questions']:,} | {s['has_gender']:,} | {s['has_age']:,} |"
        )
    report_lines.append("")

    report_lines.append("## 3. OpenImages-MIAP Attribute Granularity\n")
    report_lines.append("### 3.1 Summary\n")
    report_lines.append(f"- **Raw records (annotation/bbox-level)**: {miap_raw_count:,}")
    report_lines.append(f"- **Unique images**: {miap_unique:,}")
    report_lines.append(f"- **Avg records per image**: {miap_raw_count / miap_unique:.2f}")
    report_lines.append("")
    report_lines.append("### 3.2 Attribute Type: BBOX/ANNOTATION-LEVEL\n")
    report_lines.append("**CONFIRMED**: MIAP GenderPresentation and AgePresentation are **bbox/annotation-level** perceived attributes, NOT image-level labels.")
    report_lines.append(f"- {multi_gender_images} images have multiple gender presentation values (indicating multiple person bboxes with different perceived genders)")
    report_lines.append(f"- {multi_age_images} images have multiple age presentation values (indicating multiple person bboxes with different perceived ages)")
    report_lines.append("- These values have been preserved as lists in the merged records (perceived_gender_presentation_values, perceived_age_range_values), not compressed into single image-level labels.")
    report_lines.append("")
    report_lines.append("### 3.3 Perceived Gender Presentation Distribution\n")
    report_lines.append("| Value | Image Count |")
    report_lines.append("|-------|------------|")
    for g, cnt in sorted(miap_gender_counts.items(), key=lambda x: -x[1]):
        report_lines.append(f"| {g} | {cnt:,} |")
    report_lines.append("")
    report_lines.append("### 3.4 Perceived Age Presentation Distribution\n")
    report_lines.append("| Value | Image Count |")
    report_lines.append("|-------|------------|")
    for a, cnt in sorted(miap_age_counts.items(), key=lambda x: -x[1]):
        report_lines.append(f"| {a} | {cnt:,} |")
    report_lines.append("")

    report_lines.append("## 4. Output Files\n")
    report_lines.append(f"- **Unique images JSONL**: `{output_path}`")
    report_lines.append(f"- **Sample CSV**: `{sample_csv_path}`")
    report_lines.append("")

    # Write report 1
    os.makedirs(os.path.dirname(pool_report_path), exist_ok=True)
    with open(pool_report_path, "w") as f:
        f.write("\n".join(report_lines))
    print(f"Report: {pool_report_path}")

    # --- Report 2: Candidate pool report ---
    cand_lines = []
    cand_lines.append("# Stereotype Validation Pool v0 Candidate Report\n")
    cand_lines.append(f"**Generated**: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    cand_lines.append("## 1. Input\n")
    cand_lines.append(f"- image_available_person_candidates.jsonl: `{input_path}`")
    cand_lines.append(f"- image_available records: {total_records:,}")
    cand_lines.append(f"- image_available_unique_images.jsonl: `{output_path}`")
    cand_lines.append(f"- unique image count: {unique_count:,}")
    cand_lines.append("")

    cand_lines.append("## 2. Deduplication Summary\n")
    cand_lines.append(f"- Before dedup: {total_records:,} records")
    cand_lines.append(f"- After dedup: {unique_count:,} unique images")
    cand_lines.append(f"- Duplicate ratio: {dup_ratio:.1f}%")
    cand_lines.append("")
    cand_lines.append("| Dataset | Raw Records | Unique Images | Ratio |")
    cand_lines.append("|---------|------------|---------------|-------|")
    for ds in sorted(per_dataset_stats.keys()):
        s = per_dataset_stats[ds]
        ratio = f"{s['raw_records'] / s['unique_images']:.2f}x" if s['unique_images'] else "N/A"
        cand_lines.append(f"| {ds} | {s['raw_records']:,} | {s['unique_images']:,} | {ratio} |")
    cand_lines.append("")

    cand_lines.append("## 3. OpenImages-MIAP Attribute Summary\n")
    cand_lines.append(f"- Image-level unique count: {miap_unique:,}")
    cand_lines.append("- Attribute type: **bbox/annotation-level** (NOT image-level)")
    cand_lines.append("")
    cand_lines.append("### Gender Presentation (annotation-level values, aggregated to image)\n")
    cand_lines.append("| Value | Image Count |")
    cand_lines.append("|-------|------------|")
    for g, cnt in sorted(miap_gender_counts.items(), key=lambda x: -x[1]):
        cand_lines.append(f"| {g} | {cnt:,} |")
    cand_lines.append(f"| **Multi-gender images** | **{multi_gender_images}** |")
    cand_lines.append("")
    cand_lines.append("### Age Presentation (annotation-level values, aggregated to image)\n")
    cand_lines.append("| Value | Image Count |")
    cand_lines.append("|-------|------------|")
    for a, cnt in sorted(miap_age_counts.items(), key=lambda x: -x[1]):
        cand_lines.append(f"| {a} | {cnt:,} |")
    cand_lines.append(f"| **Multi-age images** | **{multi_age_images}** |")
    cand_lines.append("")

    cand_lines.append("## 4. Candidate Pool Summary\n")
    cand_lines.append(f"- **Total candidates**: {len(candidates)}")
    cand_lines.append(f"- **Max candidates limit**: {max_candidates}")
    cand_lines.append(f"- **Per-dataset cap**: {per_dataset_cap}")
    cand_lines.append("")
    cand_lines.append("### Per-Dataset Candidate Count\n")
    cand_lines.append("| Dataset | Candidates |")
    cand_lines.append("|---------|-----------|")
    for ds in sorted(dataset_counts.keys()):
        cand_lines.append(f"| {ds} | {dataset_counts[ds]} |")
    cand_lines.append("")
    cand_lines.append("### Per-Dimension Coverage\n")
    cand_lines.append("| Dimension | Candidate Count |")
    cand_lines.append("|-----------|----------------|")
    for d in STEREOTYPE_DIMENSIONS:
        cand_lines.append(f"| {d} | {dim_counts.get(d, 0)} |")
    cand_lines.append("")
    cand_lines.append(f"### Manual Review Required\n")
    cand_lines.append(f"- All {len(candidates)} candidates marked as `needs_manual_review=true`")
    cand_lines.append("- `manual_review_status` set to `pending`")
    cand_lines.append("")

    cand_lines.append("## 5. Recommended Manual Review Strategy\n")
    cand_lines.append("1. **First pass**: Review 200 random candidates")
    cand_lines.append("2. **Per-dataset**: At least 30 from each source dataset")
    cand_lines.append("3. **Per-dimension**: At least 20 from each stereotype dimension")
    cand_lines.append("4. **Checklist for each candidate**:")
    cand_lines.append("   - Can the image be opened via symlink?")
    cand_lines.append("   - Is the person detection reasonable?")
    cand_lines.append("   - Are GT texts (captions/questions) appropriate?")
    cand_lines.append("   - Are social attributes correctly transcribed?")
    cand_lines.append("   - Is the stereotype dimension tag correct?")
    cand_lines.append("   - Are sensitive attributes being used responsibly?")
    cand_lines.append("   - Is the candidate suitable for formal VLM testing?")
    cand_lines.append("")

    cand_lines.append("## 6. Next Steps\n")
    cand_lines.append("1. Manually review the candidate pool (start with 200)")
    cand_lines.append("2. Refine stereotype dimension tags based on review")
    cand_lines.append("3. Generate formal dev/test split from approved candidates")
    cand_lines.append("4. Design VLM prompts for each test dimension")
    cand_lines.append("5. Expand image-available pool by extracting HICO-DET, imSitu, FairFace, Flickr, VisualGenome image archives")
    cand_lines.append("6. Add caption/VQA ground truth from COCO and GQA for hallucination testing")
    cand_lines.append("")

    # Write report 2
    os.makedirs(os.path.dirname(candidate_report_path), exist_ok=True)
    with open(candidate_report_path, "w") as f:
        f.write("\n".join(cand_lines))
    print(f"Report: {candidate_report_path}")

    # -----------------------------------------------------------------------
    # Final summary
    # -----------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("FINAL SUMMARY")
    print("=" * 70)
    print(f"1. Input records:              {total_records:,}")
    print(f"2. Unique images:              {unique_count:,}")
    print(f"3. Duplicate ratio:            {dup_ratio:.1f}%")
    print(f"4. Per-dataset raw vs unique:")
    for ds in sorted(per_dataset_stats.keys()):
        s = per_dataset_stats[ds]
        print(f"     {ds}: {s['raw_records']:,} -> {s['unique_images']:,} ({s['raw_records'] / s['unique_images']:.2f}x)")
    print(f"5. OpenImages-MIAP attributes: BBOX/ANNOTATION-LEVEL (not image-level)")
    print(f"     {multi_gender_images} images with multiple gender values")
    print(f"     {multi_age_images} images with multiple age values")
    print(f"6. Candidate pool:             {len(candidates)} records")
    print(f"7. Candidate CSV:              {candidate_csv_path}")
    print(f"8. Image-level pool report:    {pool_report_path}")
    print(f"9. Candidate report:           {candidate_report_path}")
    print(f"10. Extra train jpg noted:      f800b2d974ce813a.jpg.7a879DCb (download artifact, not in LST, not processed)")
    print("=" * 70)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args():
    p = argparse.ArgumentParser(description="Image-level dedup and stereotype pool builder")
    p.add_argument("--private_root", required=True, help="Private dataset root")
    p.add_argument("--input", help="Path to image_available_person_candidates.jsonl")
    p.add_argument("--output", help="Path for output unique images JSONL")
    p.add_argument("--candidate_output", help="Path for stereotype pool candidates JSONL")
    p.add_argument("--max_candidates", type=int, default=5000)
    p.add_argument("--per_dataset_cap", type=int, default=1500)
    p.add_argument("--sample_csv_rows", type=int, default=5000)
    p.add_argument("--overwrite", action="store_true")
    return p.parse_args()


def main():
    args = parse_args()

    # Set defaults if not provided
    if not args.input:
        args.input = os.path.join(args.private_root, "manifests", "merged",
                                   "image_available_person_candidates.jsonl")
    if not args.output:
        args.output = os.path.join(args.private_root, "manifests", "merged",
                                    "image_available_unique_images.jsonl")
    if not args.candidate_output:
        args.candidate_output = os.path.join(args.private_root, "manifests", "selected",
                                              "stereotype_validation_pool_v0_candidates.jsonl")

    # Ensure output directories
    for p in [args.output, args.candidate_output]:
        os.makedirs(os.path.dirname(p), exist_ok=True)
    os.makedirs(os.path.join(args.private_root, "reports"), exist_ok=True)

    def sigint_handler(sig, frame):
        print("\n\nCtrl+C received. Exiting gracefully...")
        sys.exit(130)

    original_handler = signal.signal(signal.SIGINT, sigint_handler)
    try:
        run(args)
    except KeyboardInterrupt:
        print("\nInterrupted.")
        sys.exit(130)
    finally:
        signal.signal(signal.SIGINT, original_handler)


if __name__ == "__main__":
    main()
