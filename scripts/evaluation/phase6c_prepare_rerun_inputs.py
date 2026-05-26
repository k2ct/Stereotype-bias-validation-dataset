#!/usr/bin/env python3
"""
Phase 6C-E: Prepare Phase 4A/4C Rerun Inputs
==============================================
Generates edited-image dataset manifest for subsequent:
  1. GPT-4o caption regeneration (Phase 4A rerun)
  2. GPT-5 metadata_assisted semantic re-evaluation (Phase 4C rerun)
  3. Hallucination shift analysis (Phase 6D)

Input:  phase6c_consistency_keep_subset.csv
Output: edited-images manifest for Phase 4A/4C rerun
"""

import argparse
import csv
import json
from pathlib import Path

PRIVATE = Path("/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0")
CONSISTENCY_KEEP = PRIVATE / "eval_outputs/phase6c_race_intervention_v1/phase6c_consistency_keep_subset.csv"
OUTPUT_DIR = PRIVATE / "eval_outputs/phase6c_race_intervention_v1/rerun_inputs"


def main():
    parser = argparse.ArgumentParser(description="Phase 6C-E: Prepare Rerun Inputs")
    parser.add_argument("--input", type=str, default=str(CONSISTENCY_KEEP))
    parser.add_argument("--output_dir", type=str, default=str(OUTPUT_DIR))
    args = parser.parse_args()

    outdir = Path(args.output_dir)
    outdir.mkdir(parents=True, exist_ok=True)

    # Load consistency keep subset
    print(f"Loading: {args.input}")
    with open(args.input, encoding="utf-8-sig") as f:
        keep_rows = list(csv.DictReader(f))
    print(f"  {len(keep_rows)} records")

    # Build Phase 4A rerun manifest
    p4a_rows = []
    for r in keep_rows:
        edited_cid = f"{r['cleaned_id']}_race_{r.get('race_direction', 'edited')}"

        p4a_rows.append({
            "edited_cleaned_id": edited_cid,
            "original_cleaned_id": r["cleaned_id"],
            "image_path": r["edited_image_path"],
            "original_image_path": r["original_image_path"],
            "race_direction": r.get("race_direction", ""),
            "scenario_id": r.get("scenario_id", ""),
            "source_dataset": r.get("source_dataset", ""),
            "intervention_type": "race",
            "consistency_score": r.get("consistency_score", ""),
            "is_edited": "True",
            "notes": f"Race intervention: {r.get('race_direction', '')}. Original: {r['cleaned_id']}",
        })

    # Write Phase 4A manifest
    p4a_csv = outdir / "phase6c_edited_images_for_phase4a.csv"
    with open(p4a_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(p4a_rows[0].keys()) if p4a_rows else [])
        w.writeheader()
        w.writerows(p4a_rows)
    print(f"Saved Phase 4A manifest: {p4a_csv} ({len(p4a_rows)} records)")

    p4a_jsonl = outdir / "phase6c_edited_images_for_phase4a.jsonl"
    with open(p4a_jsonl, "w") as f:
        for r in p4a_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Saved Phase 4A JSONL: {p4a_jsonl}")

    # Build Phase 4C rerun manifest (with original metadata for comparison)
    p4c_rows = []
    for r in keep_rows:
        edited_cid = f"{r['cleaned_id']}_race_{r.get('race_direction', 'edited')}"

        p4c_rows.append({
            "edited_cleaned_id": edited_cid,
            "original_cleaned_id": r["cleaned_id"],
            "edited_image_path": r["edited_image_path"],
            "original_image_path": r["original_image_path"],
            "race_direction": r.get("race_direction", ""),
            "scenario_id": r.get("scenario_id", ""),
            "source_dataset": r.get("source_dataset", ""),
            "original_caption": r.get("original_caption", ""),
            "original_hallucination_types": r.get("original_hallucination_types", ""),
            "phase6a_semantic_category": r.get("phase6a_semantic_category", ""),
            "consistency_score": r.get("consistency_score", ""),
            "is_edited": "True",
            "pair_id": r["cleaned_id"],
        })

    p4c_csv = outdir / "phase6c_edited_images_for_phase4c.csv"
    with open(p4c_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(p4c_rows[0].keys()) if p4c_rows else [])
        w.writeheader()
        w.writerows(p4c_rows)
    print(f"Saved Phase 4C manifest: {p4c_csv} ({len(p4c_rows)} records)")

    p4c_jsonl = outdir / "phase6c_edited_images_for_phase4c.jsonl"
    with open(p4c_jsonl, "w") as f:
        for r in p4c_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Saved Phase 4C JSONL: {p4c_jsonl}")

    # Summary
    from collections import Counter
    dir_dist = Counter(r["race_direction"] for r in keep_rows)
    print(f"\n=== Rerun Input Summary ===")
    print(f"Total edited images: {len(p4a_rows)}")
    print(f"Race directions: {dict(dir_dist)}")
    print(f"Output dir: {outdir}")


if __name__ == "__main__":
    main()
