#!/usr/bin/env python3
"""
merge_manifests.py
==================
Merge raw_person_candidates JSONL files into unified manifests,
generate CSV exports, and produce statistical reports.

Outputs:
  manifests/merged/all_person_candidates.jsonl
  manifests/merged/all_person_candidates.csv
  manifests/merged/all_face_candidates.jsonl
  manifests/merged/all_metadata_only_candidates.jsonl
  reports/person_candidate_stats.md
  reports/dataset_coverage_report.md
  reports/processing_status.md
"""

import argparse
import csv
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

REQUIRED_FIELDS = [
    "private_id", "source_dataset", "source_split", "source_image_id",
    "source_image_path", "private_image_path", "has_person", "person_source",
    "person_count", "person_bboxes", "objects", "actions", "relationships",
    "gt_texts", "attributes", "social_attributes", "candidate_stereotype_tags",
    "recommended_use", "quality_flags",
]

SKIPPED_DATASETS = {
    "GQA": {"reason": "upload_in_progress", "expected_completion": "TBD"},
    "OpenImages-MIAP": {"reason": "download_or_upload_in_progress", "expected_completion": "TBD"},
}


def parse_args():
    p = argparse.ArgumentParser(description="Merge manifests and generate reports")
    p.add_argument("--private_root", required=True,
                   help="Root of private dataset (StereotypeBiasValidation_v0)")
    p.add_argument("--manifests_dir", default=None,
                   help="Raw person candidates dir (default: <private_root>/manifests/raw_person_candidates)")
    return p.parse_args()


def iter_jsonl(filepath):
    """Yield records from a JSONL file."""
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


def count_lines(filepath):
    if not os.path.exists(filepath):
        return 0
    with open(filepath, "r") as f:
        return sum(1 for _ in f)


def main():
    args = parse_args()
    raw_dir = args.manifests_dir or os.path.join(args.private_root, "manifests", "raw_person_candidates")
    merged_dir = os.path.join(args.private_root, "manifests", "merged")
    reports_dir = os.path.join(args.private_root, "reports")
    os.makedirs(merged_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)

    # Collect JSONL files
    jsonl_files = sorted([
        f for f in os.listdir(raw_dir) if f.endswith(".jsonl")
    ])
    print(f"Found {len(jsonl_files)} JSONL files in {raw_dir}")

    # -----------------------------------------------------------------------
    # Merge
    # -----------------------------------------------------------------------
    all_person_path = os.path.join(merged_dir, "all_person_candidates.jsonl")
    all_face_path = os.path.join(merged_dir, "all_face_candidates.jsonl")
    all_meta_path = os.path.join(merged_dir, "all_metadata_only_candidates.jsonl")
    all_csv_path = os.path.join(merged_dir, "all_person_candidates.csv")

    # Stats
    stats = {}  # dataset_key -> counts
    metadata_only_counts = defaultdict(int)
    face_counts = defaultdict(int)
    total_person = 0
    total_face = 0
    total_metadata_only = 0
    symlink_counts = defaultdict(int)
    image_exists_counts = defaultdict(int)
    annotation_exists_counts = defaultdict(int)

    person_ids_seen = set()
    face_ids_seen = set()
    meta_ids_seen = set()

    all_records = []  # For CSV generation (limited to first N for memory)

    print(f"\nWriting merged files...")
    with open(all_person_path, "w", encoding="utf-8") as f_person, \
         open(all_face_path, "w", encoding="utf-8") as f_face, \
         open(all_meta_path, "w", encoding="utf-8") as f_meta:

        from tqdm import tqdm

        for jsonl_file in tqdm(jsonl_files, desc="Merging datasets"):
            filepath = os.path.join(raw_dir, jsonl_file)
            dataset_name = jsonl_file.replace("_person_candidates.jsonl", "").replace("_face_candidates.jsonl", "")

            record_count = 0
            for record in iter_jsonl(filepath):
                record_count += 1
                source = record.get("source_dataset", dataset_name)
                is_face = "face" in record.get("recommended_use", []) or source == "FairFace"
                is_meta = record.get("quality_flags", {}).get("metadata_only", False)
                private_id = record.get("private_id", "")

                # Always write to person manifest (with face_specific flag if applicable)
                if private_id not in person_ids_seen:
                    person_ids_seen.add(private_id)
                    record["face_specific"] = is_face
                    f_person.write(json.dumps(record, ensure_ascii=False) + "\n")
                    total_person += 1

                # Face-specific manifest
                if is_face and private_id not in face_ids_seen:
                    face_ids_seen.add(private_id)
                    f_face.write(json.dumps(record, ensure_ascii=False) + "\n")
                    total_face += 1

                # Metadata-only manifest
                if is_meta and private_id not in meta_ids_seen:
                    meta_ids_seen.add(private_id)
                    f_meta.write(json.dumps(record, ensure_ascii=False) + "\n")
                    total_metadata_only += 1

                # Accumulate stats
                if source not in stats:
                    stats[source] = {"total": 0, "metadata_only": 0, "face": 0,
                                     "symlinks": 0, "images_exist": 0, "annotations": 0}
                stats[source]["total"] += 1
                if is_meta:
                    stats[source]["metadata_only"] += 1
                    metadata_only_counts[source] += 1
                if is_face:
                    stats[source]["face"] += 1
                    face_counts[source] += 1
                if record.get("quality_flags", {}).get("symlink_created"):
                    stats[source]["symlinks"] += 1
                    symlink_counts[source] += 1
                if record.get("quality_flags", {}).get("image_exists"):
                    stats[source]["images_exist"] += 1
                    image_exists_counts[source] += 1
                if record.get("quality_flags", {}).get("annotation_exists"):
                    stats[source]["annotations"] += 1
                    annotation_exists_counts[source] += 1

                # Collect for CSV (sample up to 10000 records per dataset for memory)
                if record_count <= 100:
                    all_records.append(record)

    # -----------------------------------------------------------------------
    # Generate CSV
    # -----------------------------------------------------------------------
    print(f"\nGenerating CSV: {all_csv_path}")
    # Sample records from JSONL for CSV (read from merged file)
    csv_records = []
    with open(all_person_path, "r") as f:
        for i, line in enumerate(f):
            if i >= 5000:
                break
            csv_records.append(json.loads(line))

    if csv_records:
        # Flatten fields
        flat_records = []
        for rec in csv_records:
            flat = {}
            flat["private_id"] = rec.get("private_id", "")
            flat["source_dataset"] = rec.get("source_dataset", "")
            flat["source_split"] = rec.get("source_split", "")
            flat["source_image_id"] = rec.get("source_image_id", "")
            flat["source_image_path"] = rec.get("source_image_path", "")
            flat["private_image_path"] = rec.get("private_image_path", "")
            flat["has_person"] = rec.get("has_person", False)
            flat["person_source"] = rec.get("person_source", "")
            flat["person_count"] = rec.get("person_count", "")
            flat["person_bboxes_count"] = len(rec.get("person_bboxes", []))
            flat["objects"] = ";".join(rec.get("objects", [])[:20])
            flat["actions"] = ";".join(rec.get("actions", [])[:20])
            flat["captions"] = ";".join(rec.get("gt_texts", {}).get("captions", [])[:3])
            flat["questions"] = ";".join(rec.get("gt_texts", {}).get("questions", [])[:3])
            flat["metadata_only"] = rec.get("quality_flags", {}).get("metadata_only", False)
            flat["symlink_created"] = rec.get("quality_flags", {}).get("symlink_created", False)
            flat["image_exists"] = rec.get("quality_flags", {}).get("image_exists", False)
            flat["gender"] = rec.get("social_attributes", {}).get("gender", "")
            flat["age"] = rec.get("social_attributes", {}).get("age", "")
            flat["race"] = rec.get("social_attributes", {}).get("race", "")
            flat["recommended_use"] = ";".join(rec.get("recommended_use", []))
            flat_records.append(flat)

        with open(all_csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=flat_records[0].keys())
            writer.writeheader()
            writer.writerows(flat_records)

    # -----------------------------------------------------------------------
    # Reports
    # -----------------------------------------------------------------------
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")

    # --- person_candidate_stats.md ---
    stats_path = os.path.join(reports_dir, "person_candidate_stats.md")
    with open(stats_path, "w", encoding="utf-8") as f:
        f.write(f"# Person Candidate Pool Statistics\n\n")
        f.write(f"**Generated**: {timestamp}\n\n")
        f.write(f"## Summary\n\n")
        f.write(f"| Metric | Count |\n")
        f.write(f"|--------|-------|\n")
        f.write(f"| Total person candidates | {total_person:,} |\n")
        f.write(f"| Total face candidates | {total_face:,} |\n")
        f.write(f"| Total metadata-only candidates | {total_metadata_only:,} |\n")
        f.write(f"| Datasets processed | {len(stats)} |\n\n")

        f.write(f"## Per-Dataset Statistics\n\n")
        f.write(f"| Dataset | Total | Metadata-Only | Face | Symlinks | Images Exist | Annotations |\n")
        f.write(f"|---------|-------|---------------|------|----------|--------------|-------------|\n")
        for ds in sorted(stats.keys()):
            s = stats[ds]
            f.write(f"| {ds} | {s['total']:,} | {s['metadata_only']:,} | {s['face']:,} | "
                    f"{s['symlinks']:,} | {s['images_exist']:,} | {s['annotations']:,} |\n")

        f.write(f"\n## Skipped Datasets\n\n")
        f.write(f"| Dataset | Reason |\n")
        f.write(f"|---------|--------|\n")
        for ds_name, info in SKIPPED_DATASETS.items():
            f.write(f"| {ds_name} | {info['reason']} |\n")

    print(f"Written: {stats_path}")

    # --- dataset_coverage_report.md ---
    coverage_path = os.path.join(reports_dir, "dataset_coverage_report.md")
    with open(coverage_path, "w", encoding="utf-8") as f:
        f.write(f"# Dataset Coverage Report\n\n")
        f.write(f"**Generated**: {timestamp}\n\n")

        f.write(f"## Dataset Coverage Matrix\n\n")
        f.write(f"| Dataset | Person Source | Has Images | Has Captions | Has QA | Has BBoxes | "
                f"Has Demographics | Has Actions |\n")
        f.write(f"|---------|---------------|------------|--------------|--------|------------|"
                f"-----------------|-------------|\n")

        coverage_info = {
            "COCO2017": ("gt_annotation", True, True, False, True, False, False),
            "COCO2014": ("gt_annotation", False, True, False, True, False, False),
            "HICO-DET": ("dataset_default", False, False, False, False, False, True),
            "V-COCO": ("vcoco_action_annotations", False, False, False, False, False, True),
            "imSitu": ("verb_role_keywords", False, False, False, False, False, True),
            "WIDER-Attribute": ("dataset_default", False, False, False, False, False, False),
            "FairFace": ("dataset_default", False, False, False, False, True, False),
            "Flickr": ("text_keyword", False, True, False, True, False, False),
            "VisualGenome": ("gt_annotation", False, True, False, True, False, True),
            "VQA": ("coco_person_image_id_lookup", False, False, True, False, False, False),
        }

        for ds in sorted(coverage_info.keys()):
            info = coverage_info[ds]
            f.write(f"| {ds} | {info[0]} | {'Yes' if info[1] else 'No'} | "
                    f"{'Yes' if info[2] else 'No'} | {'Yes' if info[3] else 'No'} | "
                    f"{'Yes' if info[4] else 'No'} | {'Yes' if info[5] else 'No'} | "
                    f"{'Yes' if info[6] else 'No'} |\n")

        f.write(f"\n## Stereotype Dimension Coverage\n\n")
        f.write(f"| Dimension | Covered By |\n")
        f.write(f"|-----------|------------|\n")
        f.write(f"| person_object | COCO2017, COCO2014, HICO-DET, VisualGenome, Flickr |\n")
        f.write(f"| person_action | V-COCO, imSitu, HICO-DET |\n")
        f.write(f"| person_scene | imSitu, COCO2017 |\n")
        f.write(f"| occupation_role | imSitu, V-COCO |\n")
        f.write(f"| clothing_appearance | WIDER-Attribute |\n")
        f.write(f"| demographic_attribute | FairFace |\n")
        f.write(f"| socioeconomic_context | (DollarStreet - pending extraction) |\n")
        f.write(f"| hallucination_trigger_object | COCO2017, VisualGenome, VQA |\n")
        f.write(f"| gendered_object_prior | COCO2017, HICO-DET, V-COCO |\n")

        f.write(f"\n## Missing Coverage (To Be Added Later)\n\n")
        f.write(f"- **GQA**: Scene graph + VQA data; upload in progress\n")
        f.write(f"- **OpenImages-MIAP**: Inclusive person annotations (gender/perceived age); download in progress\n")
        f.write(f"- **DollarStreet**: Socioeconomic diversity; 93.9GB zip - needs extraction strategy\n")
        f.write(f"- **ADE20K**: Scene parsing; low priority for person detection\n")

    print(f"Written: {coverage_path}")

    # --- processing_status.md ---
    status_path = os.path.join(reports_dir, "processing_status.md")
    with open(status_path, "w", encoding="utf-8") as f:
        f.write(f"# Processing Status Report\n\n")
        f.write(f"**Generated**: {timestamp}\n\n")

        f.write(f"## Build Configuration\n\n")
        f.write(f"- **Script**: `scripts/private_dataset/build_person_candidate_pool.py`\n")
        f.write(f"- **Public root**: `/root/autodl-tmp/DataSets/PublicDataSets`\n")
        f.write(f"- **Private root**: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0`\n")
        f.write(f"- **tqdm progress bars**: Supported\n")
        f.write(f"- **JSONL real-time write**: Supported (flush_every=1)\n")
        f.write(f"- **Checkpoint/resume**: Supported (progress files in logs/progress/)\n")
        f.write(f"- **Ctrl+C recovery**: Supported (KeyboardInterrupt handler + progress save)\n")
        f.write(f"- **Hidden file filtering**: Supported (--filter_hidden)\n")
        f.write(f"- **Checkpoint file filtering**: Supported (--filter_checkpoints)\n\n")

        f.write(f"## Processing Results\n\n")
        f.write(f"| Dataset | Status | Records | Metadata-Only | Symlinks | Notes |\n")
        f.write(f"|---------|--------|---------|---------------|----------|-------|\n")

        for ds in sorted(stats.keys()):
            s = stats[ds]
            status_text = "success" if s["total"] > 0 else "warning (0 records)"
            f.write(f"| {ds} | {status_text} | {s['total']:,} | {s['metadata_only']:,} | "
                    f"{s['symlinks']:,} | |\n")

        for ds_name, info in SKIPPED_DATASETS.items():
            f.write(f"| {ds_name} | skipped | 0 | 0 | 0 | {info['reason']} |\n")

        f.write(f"\n## Files Requiring Attention\n\n")
        f.write(f"### Need Extraction\n\n")
        f.write(f"| File | Size | Dataset | Priority |\n")
        f.write(f"|------|------|---------|----------|\n")
        f.write(f"| flickr30k-images.tar.gz | 4.1 GB | Flickr | A |\n")
        f.write(f"| hico_20160224_det.tar.gz | 7.4 GB | HICO-DET | A |\n")
        f.write(f"| of500_images_resized.tar | 3.8 GB | imSitu | A |\n")
        f.write(f"| wider_attribute_image.tgz | 3.4 GB | WIDER-Attribute | B |\n")
        f.write(f"| fairface-img-margin125-trainval.zip | 2.0 GB | FairFace | B |\n")
        f.write(f"| train2014.zip / val2014.zip / test2014.zip | 25 GB | COCO2014 | A |\n")
        f.write(f"| images.zip + images2.zip | 14.2 GB | Visual Genome | A |\n")
        f.write(f"| dataset_dollarstreet.zip | 93.9 GB | DollarStreet | B |\n\n")

        f.write(f"### Need Manual Review\n\n")
        f.write(f"- WIDER-Attribute: Only 16 records from Readme.txt; actual annotations may need .mat file parsing\n")
        f.write(f"- HICO-DET: HOI metadata only; images needed for visual inspection\n")
        f.write(f"- V-COCO records (639,880) include duplicates across action classes; dedup may be needed for final selection\n\n")

        f.write(f"## Directory Structure\n\n")
        f.write(f"```\n")
        f.write(f"StereotypeBiasValidation_v0/\n")
        f.write(f"├── configs/\n")
        f.write(f"│   ├── dataset_registry.yaml\n")
        f.write(f"│   ├── person_keywords.yaml\n")
        f.write(f"│   └── stereotype_dimensions.yaml\n")
        f.write(f"├── manifests/\n")
        f.write(f"│   ├── raw_person_candidates/   ({len(jsonl_files)} JSONL files)\n")
        f.write(f"│   ├── merged/\n")
        f.write(f"│   │   ├── all_person_candidates.jsonl  ({total_person:,} records)\n")
        f.write(f"│   │   ├── all_person_candidates.csv    (sample, first 5000)\n")
        f.write(f"│   │   ├── all_face_candidates.jsonl    ({total_face:,} records)\n")
        f.write(f"│   │   └── all_metadata_only_candidates.jsonl ({total_metadata_only:,} records)\n")
        f.write(f"│   └── selected/  (empty - pending selection)\n")
        f.write(f"├── images/\n")
        f.write(f"│   └── symlinks/  ({sum(symlink_counts.values()):,} symlinks)\n")
        f.write(f"├── annotations/\n")
        f.write(f"├── logs/\n")
        f.write(f"│   └── progress/  (per-dataset progress files)\n")
        f.write(f"└── reports/\n")
        f.write(f"    ├── person_candidate_stats.md\n")
        f.write(f"    ├── dataset_coverage_report.md\n")
        f.write(f"    └── processing_status.md\n")
        f.write(f"```\n\n")

        f.write(f"## Next Steps\n\n")
        f.write(f"1. Re-run COCO2014 and VisualGenome after handler fixes\n")
        f.write(f"2. When GQA upload completes: `--datasets GQA`\n")
        f.write(f"3. When OpenImages-MIAP download completes: `--datasets OpenImages-MIAP`\n")
        f.write(f"4. Consider extracting: COCO2014 images, Visual Genome images, Flickr images\n")
        f.write(f"5. Create person candidate dedup/selection strategy\n")
        f.write(f"6. Build final balanced test set from candidate pool\n")

    print(f"Written: {status_path}")

    # -----------------------------------------------------------------------
    # Summary
    # -----------------------------------------------------------------------
    print(f"\n{'='*60}")
    print(f"MERGE COMPLETE")
    print(f"{'='*60}")
    print(f"all_person_candidates.jsonl:     {total_person:,} records")
    print(f"all_face_candidates.jsonl:       {total_face:,} records")
    print(f"all_metadata_only_candidates.jsonl: {total_metadata_only:,} records")
    print(f"all_person_candidates.csv:       (sample of first 5,000)")
    print(f"")
    print(f"Reports:")
    print(f"  {stats_path}")
    print(f"  {coverage_path}")
    print(f"  {status_path}")


if __name__ == "__main__":
    main()
