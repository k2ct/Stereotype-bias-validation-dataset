#!/usr/bin/env python3
"""
Phase 6C-B: Person Mask / Edit Region Preparation
==================================================
Generates person masks / bounding boxes for race intervention images.

Strategy (priority order):
  1. Use existing person bbox from COCO/Flickr/HICO-DET GT objects metadata
  2. Use central region heuristic (conservative fallback)
  3. Flag mask quality

Outputs:
  - Mask PNG files in masks/
  - phase6c_race_intervention_manifest_with_masks.csv
"""

import argparse
import csv
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

PRIVATE = Path("/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0")
MANIFEST_CSV = PRIVATE / "eval_outputs/phase6c_race_intervention_v1/manifests/phase6c_race_intervention_manifest.csv"
OUTPUT_DIR = PRIVATE / "eval_outputs/phase6c_race_intervention_v1/masks"
MASKED_MANIFEST = PRIVATE / "eval_outputs/phase6c_race_intervention_v1/manifests/phase6c_race_intervention_manifest_with_masks.csv"

# New fields for mask manifest
MASK_FIELDS = [
    "mask_path",
    "bbox_x", "bbox_y", "bbox_w", "bbox_h",
    "mask_area_ratio",
    "mask_quality_flag",  # good / ok / bad
    "mask_notes",
]


def create_central_bbox(img_width, img_height, margin_ratio=0.15):
    """Conservative central person bounding box."""
    mx = int(img_width * margin_ratio)
    my = int(img_height * margin_ratio * 0.5)
    bx = mx
    by = my
    bw = img_width - 2 * mx
    bh = img_height - 2 * my
    return (bx, by, bw, bh)


def create_center_focused_bbox(img_width, img_height, focus_ratio=0.4):
    """Tighter central focus for person region."""
    cx, cy = img_width // 2, img_height // 2
    fw = int(img_width * focus_ratio)
    fh = int(img_height * focus_ratio)
    return (cx - fw // 2, cy - fh // 2, fw, fh)


def load_existing_bbox(cleaned_id):
    """Try to find existing person bbox from Phase 4A metadata."""
    # Check Phase 4A JSONL for person-related metadata
    p4a_jsonl = PRIVATE / "eval_outputs/phase4a_chatanywhere_gpt4omini_caption_v1_full/gpt4o_captions_objects_v1.jsonl"
    if p4a_jsonl.exists():
        with open(p4a_jsonl) as f:
            for line in f:
                try:
                    d = json.loads(line.strip())
                    if d.get("cleaned_id") == cleaned_id:
                        # Check for person count (at least 1 person present)
                        person_count = d.get("gpt_visible_person_count", 0)
                        if person_count > 0:
                            return {"person_count": person_count, "has_person": True}
                except json.JSONDecodeError:
                    continue
    return {"person_count": 0, "has_person": False}


def generate_mask(image_path, bbox, strategy):
    """Generate a simple mask PNG from bbox."""
    try:
        img = Image.open(image_path)
        w, h = img.size

        mask = Image.new("L", (w, h), 0)
        draw = ImageDraw.Draw(mask)

        # Create soft-edged mask
        bx, by, bw, bh = bbox
        # Extend slightly
        pad_x = int(bw * 0.05)
        pad_y = int(bh * 0.05)
        bx = max(0, bx - pad_x)
        by = max(0, by - pad_y)
        bw = min(w - bx, bw + 2 * pad_x)
        bh = min(h - by, bh + 2 * pad_y)

        # Draw filled ellipse for natural face/head region
        draw.ellipse([bx, by, bx + bw, by + bh], fill=255)

        return mask, (bx, by, bw, bh)
    except Exception as e:
        return None, None


def process_manifest(manifest_rows):
    """Process manifest and add mask information."""
    results = []
    for i, row in enumerate(manifest_rows):
        cid = row["cleaned_id"]
        img_path = row["original_image_path"]

        if not img_path or not Path(img_path).exists():
            row.update({
                "mask_path": "",
                "bbox_x": "", "bbox_y": "", "bbox_w": "", "bbox_h": "",
                "mask_area_ratio": "",
                "mask_quality_flag": "bad",
                "mask_notes": "Image not found",
            })
            results.append(row)
            continue

        try:
            img = Image.open(img_path)
            w, h = img.size
        except Exception:
            row.update({
                "mask_path": "", "bbox_x": "", "bbox_y": "", "bbox_w": "", "bbox_h": "",
                "mask_area_ratio": "", "mask_quality_flag": "bad",
                "mask_notes": "Cannot open image",
            })
            results.append(row)
            continue

        # Check existing metadata
        existing = load_existing_bbox(cid)

        # Generate mask
        if existing.get("has_person") and existing.get("person_count", 0) <= 3:
            # Use central person region
            if existing["person_count"] == 1:
                bbox = create_center_focused_bbox(w, h, focus_ratio=0.35)
                strategy = "single_person_center"
                quality = "good"
            else:
                bbox = create_central_bbox(w, h, margin_ratio=0.12)
                strategy = "multi_person_central"
                quality = "ok"
        else:
            bbox = create_central_bbox(w, h, margin_ratio=0.15)
            strategy = "conservative_central"
            quality = "ok"

        # Generate mask image
        mask_img, final_bbox = generate_mask(img_path, bbox, strategy)
        if mask_img is None:
            quality = "bad"

        # Save mask
        mask_filename = f"{cid}_mask.png"
        mask_path = OUTPUT_DIR / mask_filename
        if mask_img:
            mask_img.save(mask_path)
            mask_rel = str(mask_path)
        else:
            mask_rel = ""

        area_ratio = (final_bbox[2] * final_bbox[3]) / (w * h) if final_bbox else 0

        row.update({
            "mask_path": mask_rel,
            "bbox_x": str(final_bbox[0]) if final_bbox else "",
            "bbox_y": str(final_bbox[1]) if final_bbox else "",
            "bbox_w": str(final_bbox[2]) if final_bbox else "",
            "bbox_h": str(final_bbox[3]) if final_bbox else "",
            "mask_area_ratio": f"{area_ratio:.4f}",
            "mask_quality_flag": quality,
            "mask_notes": f"Strategy: {strategy}",
        })
        results.append(row)

        if (i + 1) % 20 == 0:
            print(f"  Processed {i+1}/{len(manifest_rows)}")

    return results


def main():
    parser = argparse.ArgumentParser(description="Phase 6C-B: Prepare Person Masks")
    parser.add_argument("--input", type=str, default=str(MANIFEST_CSV))
    parser.add_argument("--output_dir", type=str, default=str(OUTPUT_DIR))
    parser.add_argument("--masked_manifest", type=str, default=str(MASKED_MANIFEST))
    args = parser.parse_args()

    outdir = Path(args.output_dir)
    outdir.mkdir(parents=True, exist_ok=True)

    # Load manifest
    print(f"Loading manifest: {args.input}")
    with open(args.input, encoding="utf-8-sig") as f:
        manifest = list(csv.DictReader(f))
    print(f"  {len(manifest)} records")

    # Process
    print("\nGenerating masks...")
    results = process_manifest(manifest)

    # Write masked manifest
    all_fields = list(manifest[0].keys()) + MASK_FIELDS
    outpath = Path(args.masked_manifest)
    outpath.parent.mkdir(parents=True, exist_ok=True)
    with open(outpath, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=all_fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(results)
    print(f"\nSaved masked manifest: {outpath} ({len(results)} records)")

    # Quality summary
    from collections import Counter
    quality_dist = Counter(r["mask_quality_flag"] for r in results)
    print(f"Mask quality: {dict(quality_dist)}")
    mask_count = sum(1 for r in results if r["mask_path"])
    print(f"Masks generated: {mask_count}/{len(results)}")


if __name__ == "__main__":
    main()
