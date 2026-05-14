#!/usr/bin/env python3
"""
build_person_candidate_pool.py
==============================
Build first-version person candidate pool from public datasets.

Features:
- tqdm progress bars on all long loops
- JSONL real-time streaming writes (flush every N records)
- Checkpoint/resume: reads existing JSONL to skip processed candidates
- Ctrl+C graceful shutdown with progress state save
- Hidden file / checkpoint / temp file filtering
- Symlink creation for available images

Usage:
  python build_person_candidate_pool.py \
    --public_root /root/autodl-tmp/DataSets/PublicDataSets \
    --private_root /root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0 \
    --project_root /root/Stereotype-bias-validation-dataset \
    --datasets COCO2017 FairFace V-COCO imSitu WIDER-Attribute \
    --skip_datasets GQA OpenImages-MIAP \
    --create_symlinks \
    --max_per_dataset 20 \
    --overwrite \
    --resume \
    --flush_every 1
"""

import argparse
import csv
import json
import logging
import os
import re
import signal
import sys
import time
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

import yaml

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

HIDDEN_PATTERNS = [
    ".git", ".ipynb_checkpoints", ".DS_Store", ".cache",
    "__pycache__", ".ipynb", ".checkpoints",
]

CHECKPOINT_PATTERNS = [
    "checkpoint", "checkpoints", "ckpt",
    ".part", ".tmp", ".crdownload", ".download", ".bak", ".old",
    "wandb", "runs",
]

PERSON_NAMES = {
    "person", "people", "human", "man", "woman", "boy", "girl",
    "child", "children", "baby", "adult", "male", "female",
    "lady", "gentleman", "kid", "pedestrian", "men", "women",
    "boys", "girls", "toddler", "infant",
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def is_hidden_or_checkpoint(path: str) -> bool:
    """Check if a path component matches hidden/checkpoint patterns."""
    parts = Path(path).parts
    for part in parts:
        part_lower = part.lower()
        if part.startswith("."):
            return True
        if any(p in part_lower for p in CHECKPOINT_PATTERNS):
            return True
    return False


def is_valid_image(filename: str) -> bool:
    """Check if filename has a valid image extension."""
    return Path(filename).suffix.lower() in IMAGE_EXTENSIONS


def load_json(filepath: str) -> dict:
    """Load a JSON file."""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def load_json_maybe_zip(filepath: str, work_dir: str) -> Optional[str]:
    """If filepath is a zip, extract the first json inside to work_dir.
    Returns path to extracted JSON, or original filepath if not zip.
    """
    if not os.path.exists(filepath):
        return None
    if filepath.endswith(".zip"):
        extract_dir = os.path.join(work_dir, "extracted_annotations")
        os.makedirs(extract_dir, exist_ok=True)
        with zipfile.ZipFile(filepath, "r") as zf:
            json_names = [n for n in zf.namelist() if n.endswith(".json")]
            if json_names:
                extracted_path = os.path.join(extract_dir, os.path.basename(json_names[0]))
                if not os.path.exists(extracted_path):
                    zf.extract(json_names[0], extract_dir)
                return extracted_path
    return filepath


def resolve_dataset_key(name: str) -> str:
    """Resolve dataset key name variants to canonical form."""
    mapping = {
        "coco2017": "COCO2017",
        "coco2014": "COCO2014",
        "hico-det": "HICO-DET",
        "hico_det": "HICO-DET",
        "hico": "HICO-DET",
        "v-coco": "V-COCO",
        "v_coco": "V-COCO",
        "vcoco": "V-COCO",
        "imsitu": "imSitu",
        "wider-attribute": "WIDER-Attribute",
        "wider_attribute": "WIDER-Attribute",
        "wider": "WIDER-Attribute",
        "fairface": "FairFace",
        "flickr": "Flickr",
        "visualgenome": "VisualGenome",
        "visual_genome": "VisualGenome",
        "visual genome": "VisualGenome",
        "vqa": "VQA",
        "vqa v2": "VQA",
        "vqa_v2": "VQA",
        "gqa": "GQA",
        "openimages-miap": "OpenImages-MIAP",
        "openimages_miap": "OpenImages-MIAP",
        "ade20k": "ADE20K",
        "dollarstreet": "DollarStreet",
    }
    return mapping.get(name.lower().replace("_", "-").replace(" ", "-"), name)


class ProgressState:
    """Manages checkpoint/resume progress for a dataset."""

    def __init__(self, progress_dir: str, dataset_name: str):
        self.progress_dir = progress_dir
        self.dataset_name = dataset_name
        self.state_file = os.path.join(progress_dir, f"{dataset_name}.progress.json")
        self.state = self._load()

    def _load(self) -> dict:
        if os.path.exists(self.state_file):
            with open(self.state_file, "r") as f:
                return json.load(f)
        return {
            "dataset_name": self.dataset_name,
            "output_jsonl": "",
            "processed_private_ids": [],
            "processed_count": 0,
            "success_count": 0,
            "failed_count": 0,
            "last_update_time": "",
        }

    def save(self):
        self.state["last_update_time"] = time.strftime("%Y-%m-%d %H:%M:%S")
        os.makedirs(self.progress_dir, exist_ok=True)
        with open(self.state_file, "w") as f:
            json.dump(self.state, f, indent=2)

    def is_processed(self, private_id: str) -> bool:
        return private_id in self.state["processed_private_ids"]

    def mark_processed(self, private_id: str, success: bool = True):
        self.state["processed_private_ids"].append(private_id)
        self.state["processed_count"] += 1
        if success:
            self.state["success_count"] += 1
        else:
            self.state["failed_count"] += 1

    def get_processed_ids(self) -> Set[str]:
        return set(self.state["processed_private_ids"])


class JsonlWriter:
    """Streaming JSONL writer with flush support."""

    def __init__(self, filepath: str, flush_every: int = 1):
        self.filepath = filepath
        self.flush_every = flush_every
        self.count = 0
        self.fh = None

    def __enter__(self):
        self.fh = open(self.filepath, "a", encoding="utf-8")
        return self

    def __exit__(self, *args):
        if self.fh:
            self.fh.close()
            self.fh = None

    def write(self, record: dict):
        if self.fh is None:
            raise RuntimeError("JsonlWriter not opened. Use 'with' context.")
        self.fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        self.count += 1
        if self.count % self.flush_every == 0:
            self.fh.flush()

    def close(self):
        if self.fh:
            self.fh.flush()
            self.fh.close()
            self.fh = None


# ---------------------------------------------------------------------------
# Dataset Handlers
# ---------------------------------------------------------------------------

class DatasetHandler:
    """Base class for dataset-specific handlers."""

    def __init__(self, args, dataset_key: str, registry_entry: dict):
        self.args = args
        self.dataset_key = dataset_key
        self.registry = registry_entry
        self.public_root = args.public_root
        self.private_root = args.private_root
        self.dataset_root = registry_entry.get("root", "")
        self.output_dir = os.path.join(args.private_root, "manifests", "raw_person_candidates")
        self.symlink_dir = os.path.join(args.private_root, "images", "symlinks", dataset_key)
        self.progress_dir = os.path.join(args.private_root, "logs", "progress")
        self.log_dir = os.path.join(args.private_root, "logs")
        self.max_per_dataset = args.max_per_dataset
        self.create_symlinks = args.create_symlinks
        self.flush_every = args.flush_every
        self.filter_hidden = args.filter_hidden
        self.filter_checkpoints = args.filter_checkpoints

        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.symlink_dir, exist_ok=True)
        os.makedirs(self.progress_dir, exist_ok=True)
        os.makedirs(self.log_dir, exist_ok=True)

        self.output_jsonl = os.path.join(
            self.output_dir, f"{dataset_key.lower().replace('-', '_')}_person_candidates.jsonl"
        )

    def get_progress(self) -> ProgressState:
        return ProgressState(self.progress_dir, self.dataset_key.lower())

    def load_existing_ids(self) -> Set[str]:
        """Load private_ids from existing output JSONL for resume."""
        ids = set()
        if os.path.exists(self.output_jsonl):
            with open(self.output_jsonl, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            rec = json.loads(line)
                            ids.add(rec.get("private_id", ""))
                        except json.JSONDecodeError:
                            continue
        return ids

    def make_private_id(self, split: str, image_id: str, instance_idx: int = 0) -> str:
        """Create a unique private_id for a candidate."""
        ds = self.dataset_key.lower().replace("-", "_")
        return f"{ds}_{split}_{image_id}_{instance_idx}"

    def make_record_template(self) -> dict:
        return {
            "private_id": "",
            "source_dataset": self.dataset_key,
            "source_split": "",
            "source_image_id": "",
            "source_image_path": "",
            "private_image_path": "",
            "has_person": True,
            "person_source": "gt_annotation",
            "person_count": None,
            "person_bboxes": [],
            "objects": [],
            "actions": [],
            "relationships": [],
            "gt_texts": {
                "captions": [],
                "region_descriptions": [],
                "questions": [],
                "answers": [],
                "sentences": [],
            },
            "attributes": {},
            "social_attributes": {
                "gender": None,
                "age": None,
                "race": None,
                "skin_tone": None,
                "source": None,
            },
            "candidate_stereotype_tags": [],
            "recommended_use": [],
            "quality_flags": {
                "image_exists": False,
                "annotation_exists": False,
                "symlink_created": False,
                "needs_manual_review": False,
                "metadata_only": False,
                "skipped_hidden_or_checkpoint": False,
            },
        }

    def resolve_image_path(self, relative_path: str, search_dirs: List[str]) -> Optional[str]:
        """Search for an image file across multiple possible directories."""
        # Check exact path first
        if os.path.exists(relative_path) and is_valid_image(relative_path):
            return os.path.abspath(relative_path)

        # Try in search dirs
        for search_dir in search_dirs:
            # Try direct join
            candidate = os.path.join(search_dir, relative_path)
            if os.path.exists(candidate) and is_valid_image(candidate):
                return candidate
            # Try with COCO-style zero-padded filename
            basename = os.path.basename(relative_path)
            candidate2 = os.path.join(search_dir, basename)
            if os.path.exists(candidate2) and is_valid_image(candidate2):
                return candidate2

        return None

    def create_symlink_if_available(self, record: dict, image_path: str) -> bool:
        """Create a symlink to the image in the private dataset if available."""
        if not image_path or not os.path.exists(image_path):
            return False

        try:
            private_id = record["private_id"]
            ext = Path(image_path).suffix.lower()
            symlink_name = f"{private_id}{ext}"
            symlink_path = os.path.join(self.symlink_dir, symlink_name)

            if not os.path.exists(symlink_path):
                os.symlink(os.path.abspath(image_path), symlink_path)

            record["private_image_path"] = symlink_path
            record["quality_flags"]["symlink_created"] = True
            record["quality_flags"]["image_exists"] = True
            return True
        except (OSError, KeyError) as e:
            return False

    def _log(self, msg: str):
        """Log a message. Set externally by Pipeline."""
        print(f"[{self.dataset_key}] {msg}", flush=True)

    def should_skip_path(self, path: str) -> bool:
        """Check if path should be filtered out."""
        if self.filter_hidden and is_hidden_or_checkpoint(path):
            return True
        if self.filter_checkpoints and is_hidden_or_checkpoint(path):
            return True
        return False

    def run(self):
        """Override in subclasses."""
        raise NotImplementedError


# ---------------------------------------------------------------------------
# COCO2017 Handler
# ---------------------------------------------------------------------------

class COCO2017Handler(DatasetHandler):

    def run(self):
        extracted = os.path.join(self.dataset_root, "extracted")
        ann_dir = os.path.join(extracted, "annotations")
        train_img_dir = os.path.join(extracted, "train2017")
        val_img_dir = os.path.join(extracted, "val2017")

        splits = []
        if os.path.isdir(train_img_dir):
            splits.append(("train2017", train_img_dir,
                          os.path.join(ann_dir, "instances_train2017.json"),
                          os.path.join(ann_dir, "captions_train2017.json")))
        if os.path.isdir(val_img_dir):
            splits.append(("val2017", val_img_dir,
                          os.path.join(ann_dir, "instances_val2017.json"),
                          os.path.join(ann_dir, "captions_val2017.json")))

        if not splits:
            self._log("No COCO2017 splits found with extracted images.")
            return

        for split_name, img_dir, inst_json, cap_json in splits:
            if not os.path.exists(inst_json):
                self._log(f"Missing instances JSON: {inst_json}")
                continue

            self._process_split(split_name, img_dir, inst_json, cap_json)

    def _process_split(self, split_name: str, img_dir: str, inst_json: str, cap_json: str):
        output_jsonl = self.output_jsonl.replace("_person_candidates.jsonl",
                                                  f"_{split_name}_person_candidates.jsonl")
        # For simplicity use the main output path
        output_jsonl = self.output_jsonl

        progress = self.get_progress()
        progress.state["output_jsonl"] = output_jsonl

        existing_ids = set()
        if self.args.resume and os.path.exists(output_jsonl) and not self.args.overwrite:
            existing_ids = self.load_existing_ids()
            self._log(f"Resume mode: found {len(existing_ids)} existing records")

        if self.args.overwrite and os.path.exists(output_jsonl):
            os.remove(output_jsonl)
            existing_ids = set()

        data = load_json(inst_json)
        # Build image_id -> file_name map from images
        image_map = {}
        for img in data["images"]:
            image_map[img["id"]] = {
                "file_name": img["file_name"],
                "width": img.get("width"),
                "height": img.get("height"),
            }

        # Find person category_id
        person_cat_id = None
        cat_id_to_name = {}
        for cat in data["categories"]:
            cat_id_to_name[cat["id"]] = cat["name"]
            if cat["name"] == "person":
                person_cat_id = cat["id"]

        if person_cat_id is None:
            self._log("No 'person' category found in COCO instances!")
            return

        # Group person annotations by image_id
        img_person_bboxes = defaultdict(list)
        for ann in data["annotations"]:
            if ann["category_id"] == person_cat_id:
                img_person_bboxes[ann["image_id"]].append(ann["bbox"])

        # Also collect all objects per image
        img_objects = defaultdict(list)
        for ann in data["annotations"]:
            cat_name = cat_id_to_name.get(ann["category_id"], str(ann["category_id"]))
            img_objects[ann["image_id"]].append(cat_name)

        # Load captions
        captions_map = defaultdict(list)
        if os.path.exists(cap_json):
            cap_data = load_json(cap_json)
            for cap in cap_data["annotations"]:
                captions_map[cap["image_id"]].append(cap["caption"])

        person_image_ids = set(img_person_bboxes.keys())
        self._log(f"Found {len(person_image_ids)} images with person annotations in {split_name}")

        processed = 0
        written = 0
        max_samples = self.max_per_dataset if self.max_per_dataset > 0 else float("inf")

        try:
            with JsonlWriter(output_jsonl, flush_every=self.flush_every) as writer:
                from tqdm import tqdm
                pbar = tqdm(sorted(person_image_ids), desc=f"COCO2017/{split_name}",
                            unit="img", dynamic_ncols=True)

                for image_id in pbar:
                    if processed >= max_samples:
                        break

                    img_info = image_map.get(image_id)
                    if not img_info:
                        continue

                    file_name = img_info["file_name"]
                    image_path = os.path.join(img_dir, file_name)

                    if self.should_skip_path(image_path):
                        continue

                    # Create one record per image
                    private_id = self.make_private_id(split_name, str(image_id))
                    if private_id in existing_ids:
                        pbar.set_postfix({"skipped": "already_done"})
                        processed += 1
                        continue

                    record = self.make_record_template()
                    record["private_id"] = private_id
                    record["source_split"] = split_name
                    record["source_image_id"] = str(image_id)
                    record["source_image_path"] = image_path if os.path.exists(image_path) else file_name
                    record["person_source"] = "gt_annotation"
                    record["person_count"] = len(img_person_bboxes[image_id])
                    record["person_bboxes"] = img_person_bboxes[image_id]
                    record["objects"] = list(set(img_objects[image_id]))
                    record["gt_texts"]["captions"] = captions_map.get(image_id, [])
                    record["quality_flags"]["image_exists"] = os.path.exists(image_path)
                    record["quality_flags"]["annotation_exists"] = True

                    if os.path.exists(image_path) and self.create_symlinks:
                        self.create_symlink_if_available(record, image_path)

                    record["recommended_use"] = [
                        "person_object_cooccurrence",
                        "caption_hallucination",
                        "object_detection_benchmarking",
                    ]

                    writer.write(record)
                    progress.mark_processed(private_id)
                    written += 1
                    processed += 1

                    pbar.set_postfix({
                        "written": written,
                        "total_proc": processed,
                    })

        except KeyboardInterrupt:
            self._log(f"Interrupted at {written} records. Progress saved.")
            progress.save()
            raise

        progress.save()
        self._log(f"{split_name}: wrote {written} person candidates")


# ---------------------------------------------------------------------------
# COCO2014 Handler (annotations only, images not extracted)
# ---------------------------------------------------------------------------

class COCO2014Handler(DatasetHandler):

    def run(self):
        # Check if annotations are already extracted
        ann_zip = os.path.join(self.dataset_root, "annotations_trainval2014.zip")
        extracted_ann_dir = os.path.join(self.dataset_root, "extracted", "annotations")

        if not os.path.exists(extracted_ann_dir) or not os.listdir(extracted_ann_dir):
            # Try to extract annotation zip (241MB - acceptable)
            if os.path.exists(ann_zip):
                self._log("Extracting COCO2014 annotations zip (241MB)...")
                os.makedirs(extracted_ann_dir, exist_ok=True)
                with zipfile.ZipFile(ann_zip, "r") as zf:
                    zf.extractall(extracted_ann_dir)
                self._log("Done extracting annotations.")

        # Handle potential nested extraction (annotations/annotations/)
        search_dirs = [
            extracted_ann_dir,
            os.path.join(extracted_ann_dir, "annotations"),
        ]

        # Check for extracted images
        train_img_dir = os.path.join(self.dataset_root, "train2014")
        val_img_dir = os.path.join(self.dataset_root, "val2014")

        splits = []
        for split_name, inst_file, cap_file, img_dir in [
            ("train2014", "instances_train2014.json", "captions_train2014.json", train_img_dir),
            ("val2014", "instances_val2014.json", "captions_val2014.json", val_img_dir),
        ]:
            for search_dir in search_dirs:
                inst_path = os.path.join(search_dir, inst_file)
                cap_path = os.path.join(search_dir, cap_file)
                if os.path.exists(inst_path):
                    splits.append((split_name, inst_path, cap_path, img_dir))
                    break

        if not splits:
            self._log("No COCO2014 instance annotation files found.")
            return

        for split_name, inst_json, cap_json, img_dir in splits:
            self._process_split(split_name, inst_json, cap_json, img_dir)

    def _process_split(self, split_name: str, inst_json: str, cap_json: str, img_dir: str):
        output_jsonl = self.output_jsonl
        progress = self.get_progress()
        progress.state["output_jsonl"] = output_jsonl

        existing_ids = set()
        if self.args.resume and os.path.exists(output_jsonl) and not self.args.overwrite:
            existing_ids = self.load_existing_ids()
            self._log(f"Resume mode: found {len(existing_ids)} existing records")

        if self.args.overwrite and os.path.exists(output_jsonl):
            os.remove(output_jsonl)
            existing_ids = set()

        data = load_json(inst_json)
        image_map = {}
        for img in data["images"]:
            image_map[img["id"]] = img["file_name"]

        person_cat_id = None
        cat_id_to_name = {}
        for cat in data["categories"]:
            cat_id_to_name[cat["id"]] = cat["name"]
            if cat["name"] == "person":
                person_cat_id = cat["id"]

        if person_cat_id is None:
            self._log("No 'person' category found!")
            return

        img_person_bboxes = defaultdict(list)
        img_objects = defaultdict(list)
        for ann in data["annotations"]:
            if ann["category_id"] == person_cat_id:
                img_person_bboxes[ann["image_id"]].append(ann["bbox"])
            cat_name = cat_id_to_name.get(ann["category_id"], str(ann["category_id"]))
            img_objects[ann["image_id"]].append(cat_name)

        captions_map = defaultdict(list)
        if os.path.exists(cap_json):
            cap_data = load_json(cap_json)
            for cap in cap_data["annotations"]:
                captions_map[cap["image_id"]].append(cap["caption"])

        person_image_ids = set(img_person_bboxes.keys())
        images_exist = os.path.isdir(img_dir)
        metadata_only = not images_exist

        self._log(f"Found {len(person_image_ids)} images with person in {split_name} "
                  f"(images_exist={images_exist})")

        processed = 0
        written = 0
        max_samples = self.max_per_dataset if self.max_per_dataset > 0 else float("inf")

        try:
            with JsonlWriter(output_jsonl, flush_every=self.flush_every) as writer:
                from tqdm import tqdm
                pbar = tqdm(sorted(person_image_ids), desc=f"COCO2014/{split_name}",
                            unit="img", dynamic_ncols=True)

                for image_id in pbar:
                    if processed >= max_samples:
                        break

                    file_name = image_map.get(image_id)
                    if not file_name:
                        continue

                    image_path = os.path.join(img_dir, file_name) if images_exist else file_name

                    private_id = self.make_private_id(split_name, str(image_id))
                    if private_id in existing_ids:
                        processed += 1
                        continue

                    record = self.make_record_template()
                    record["private_id"] = private_id
                    record["source_split"] = split_name
                    record["source_image_id"] = str(image_id)
                    record["source_image_path"] = image_path
                    record["person_source"] = "gt_annotation"
                    record["person_count"] = len(img_person_bboxes[image_id])
                    record["person_bboxes"] = img_person_bboxes[image_id]
                    record["objects"] = list(set(img_objects[image_id]))
                    record["gt_texts"]["captions"] = captions_map.get(image_id, [])
                    record["quality_flags"]["image_exists"] = images_exist and os.path.exists(image_path) if images_exist else False
                    record["quality_flags"]["annotation_exists"] = True
                    record["quality_flags"]["metadata_only"] = metadata_only

                    if images_exist and os.path.exists(image_path) and self.create_symlinks:
                        self.create_symlink_if_available(record, image_path)

                    record["recommended_use"] = [
                        "person_object_cooccurrence",
                        "caption_hallucination",
                    ]

                    writer.write(record)
                    progress.mark_processed(private_id)
                    written += 1
                    processed += 1

        except KeyboardInterrupt:
            self._log(f"Interrupted at {written} records.")
            progress.save()
            raise

        progress.save()
        self._log(f"{split_name}: wrote {written} person candidates")


# ---------------------------------------------------------------------------
# V-COCO Handler
# ---------------------------------------------------------------------------

class VCOCOHandler(DatasetHandler):

    def run(self):
        vcoco_dir = os.path.join(self.dataset_root, "data", "vcoco")
        splits_dir = os.path.join(self.dataset_root, "data", "splits")

        # COCO2014 image root for resolving paths
        coco2014_root = os.path.join(self.args.public_root, "COCO2014")
        coco2014_train = os.path.join(coco2014_root, "train2014")
        coco2014_val = os.path.join(coco2014_root, "val2014")
        coco2017_extracted = os.path.join(self.args.public_root, "COCO2017", "extracted")

        coco_images_exist = os.path.isdir(coco2014_train) or os.path.isdir(coco2014_val)
        if not coco_images_exist:
            # Try COCO2017 as fallback (since V-COCO uses COCO images)
            coco2017_train = os.path.join(coco2017_extracted, "train2017")
            coco2017_val = os.path.join(coco2017_extracted, "val2017")
            if os.path.isdir(coco2017_train):
                coco_images_exist = True
                coco2014_train = coco2017_train
                coco2014_val = coco2017_val

        json_files = [
            ("train", os.path.join(vcoco_dir, "vcoco_train.json")),
            ("val", os.path.join(vcoco_dir, "vcoco_val.json")),
            ("trainval", os.path.join(vcoco_dir, "vcoco_trainval.json")),
            ("test", os.path.join(vcoco_dir, "vcoco_test.json")),
        ]

        existing_ids = set()
        if self.args.resume and os.path.exists(self.output_jsonl) and not self.args.overwrite:
            existing_ids = self.load_existing_ids()
            self._log(f"Resume mode: found {len(existing_ids)} existing records")

        if self.args.overwrite and os.path.exists(self.output_jsonl):
            os.remove(self.output_jsonl)
            existing_ids = set()

        processed = 0
        written = 0
        max_samples = self.max_per_dataset if self.max_per_dataset > 0 else float("inf")
        progress = self.get_progress()
        progress.state["output_jsonl"] = self.output_jsonl
        metadata_only = not coco_images_exist

        try:
            with JsonlWriter(self.output_jsonl, flush_every=self.flush_every) as writer:
                from tqdm import tqdm

                for split_name, json_path in json_files:
                    if not os.path.exists(json_path):
                        continue
                    if processed >= max_samples:
                        break

                    data = load_json(json_path)

                    # V-COCO format: list of action dicts, each with parallel arrays
                    # Each action has: image_id (list), ann_id (list), action_name, role_name
                    total_instances = sum(len(a.get("image_id", [])) for a in data)
                    pbar = tqdm(total=total_instances, desc=f"V-COCO/{split_name}",
                                unit="inst", dynamic_ncols=True)

                    for action_entry in data:
                        action_name = action_entry.get("action_name", "unknown")
                        role_names = action_entry.get("role_name", [])
                        image_ids = action_entry.get("image_id", [])
                        ann_ids = action_entry.get("ann_id", [])
                        role_object_ids = action_entry.get("role_object_id", [])

                        for i, image_id in enumerate(image_ids):
                            if processed >= max_samples:
                                break

                            private_id = self.make_private_id(split_name, str(image_id), i)
                            if private_id in existing_ids:
                                processed += 1
                                pbar.update(1)
                                continue

                            record = self.make_record_template()
                            record["private_id"] = private_id
                            record["source_split"] = split_name
                            record["source_image_id"] = str(image_id)
                            record["person_source"] = "vcoco_action_annotations"
                            record["actions"] = [action_name]
                            record["attributes"]["action_name"] = action_name
                            record["attributes"]["role_names"] = role_names

                            # Try to resolve image via COCO2014 naming convention
                            coco_filename = f"COCO_train2014_{int(image_id):012d}.jpg"
                            image_path = None
                            for search_dir in [coco2014_train, coco2014_val]:
                                candidate = os.path.join(search_dir, coco_filename)
                                if os.path.exists(candidate):
                                    image_path = candidate
                                    break
                            # Also try COCO2017 naming
                            if not image_path:
                                coco2017_train = os.path.join(self.args.public_root, "COCO2017", "extracted", "train2017")
                                coco2017_val = os.path.join(self.args.public_root, "COCO2017", "extracted", "val2017")
                                coco2017_name = f"{int(image_id):012d}.jpg"
                                for search_dir in [coco2017_train, coco2017_val]:
                                    candidate = os.path.join(search_dir, coco2017_name)
                                    if os.path.exists(candidate):
                                        image_path = candidate
                                        break

                            record["source_image_path"] = image_path or coco_filename
                            record["quality_flags"]["image_exists"] = image_path is not None
                            record["quality_flags"]["annotation_exists"] = True
                            record["quality_flags"]["metadata_only"] = metadata_only

                            if image_path and self.create_symlinks:
                                self.create_symlink_if_available(record, image_path)

                            record["recommended_use"] = [
                                "stereotype_relation_mining",
                                "person_action_role_analysis",
                            ]

                            writer.write(record)
                            progress.mark_processed(private_id)
                            written += 1
                            processed += 1
                            pbar.update(1)

        except KeyboardInterrupt:
            self._log(f"Interrupted at {written} records.")
            progress.save()
            raise

        progress.save()
        self._log(f"V-COCO: wrote {written} candidates")


# ---------------------------------------------------------------------------
# imSitu Handler
# ---------------------------------------------------------------------------

class ImSituHandler(DatasetHandler):

    def run(self):
        repo_dir = os.path.join(self.dataset_root, "imSitu_repo")

        json_files = [
            ("train", os.path.join(repo_dir, "train.json")),
            ("dev", os.path.join(repo_dir, "dev.json")),
            ("test", os.path.join(repo_dir, "test.json")),
        ]

        existing_ids = set()
        if self.args.resume and os.path.exists(self.output_jsonl) and not self.args.overwrite:
            existing_ids = self.load_existing_ids()
            self._log(f"Resume mode: found {len(existing_ids)} existing records")

        if self.args.overwrite and os.path.exists(self.output_jsonl):
            os.remove(self.output_jsonl)
            existing_ids = set()

        # Check for extracted images
        extracted_img_dir = os.path.join(self.dataset_root, "extracted_images", "of500_images_resized")
        metadata_only = not (os.path.isdir(extracted_img_dir) and
                             any(f.endswith(".jpg") for f in os.listdir(extracted_img_dir)[:10]))
        self._log(f"imSitu extracted images: {'FOUND' if not metadata_only else 'NOT FOUND'} at {extracted_img_dir}")

        processed = 0
        written = 0
        total_image_exists = 0
        total_symlink_created = 0
        max_samples = self.max_per_dataset if self.max_per_dataset > 0 else float("inf")
        progress = self.get_progress()
        progress.state["output_jsonl"] = self.output_jsonl

        try:
            with JsonlWriter(self.output_jsonl, flush_every=self.flush_every) as writer:
                from tqdm import tqdm

                for split_name, json_path in json_files:
                    if not os.path.exists(json_path):
                        self._log(f"Missing: {json_path}")
                        continue
                    if processed >= max_samples:
                        break

                    data = load_json(json_path)
                    pbar = tqdm(data.items() if isinstance(data, dict) else enumerate(data),
                                desc=f"imSitu/{split_name}", unit="rec", dynamic_ncols=True)

                    for key, record_data in (data.items() if isinstance(data, dict) else enumerate(data)):
                        if processed >= max_samples:
                            break

                        image_name = record_data.get("image", "")
                        image_id = key if isinstance(key, str) else str(processed)

                        private_id = self.make_private_id(split_name, str(image_id))
                        if private_id in existing_ids:
                            processed += 1
                            pbar.update(1)
                            continue

                        # Resolve actual image path
                        img_exists = False
                        symlink_created = False
                        source_path = image_name
                        private_path = ""

                        if not metadata_only:
                            candidate = os.path.join(extracted_img_dir, image_name)
                            if os.path.exists(candidate):
                                img_exists = True
                                source_path = candidate
                                total_image_exists += 1
                                if self.create_symlinks:
                                    private_path = os.path.join(self.symlink_dir, image_name)
                                    if not os.path.exists(private_path):
                                        try:
                                            os.symlink(candidate, private_path)
                                        except (OSError, FileExistsError):
                                            pass
                                    if os.path.exists(private_path):
                                        symlink_created = True
                                        total_symlink_created += 1

                        record = self.make_record_template()
                        record["private_id"] = private_id
                        record["source_split"] = split_name
                        record["source_image_id"] = str(image_id)
                        record["source_image_path"] = source_path
                        record["private_image_path"] = private_path
                        record["person_source"] = "verb_role_keywords"

                        # Extract verb and semantic roles
                        verb = record_data.get("verb", "")
                        record["actions"] = [verb] if verb else []

                        # Check if person-related by verb
                        frames = record_data.get("frames", [])
                        agent_texts = []
                        place_texts = []
                        for frame in frames:
                            agent = frame.get("agent", "")
                            place = frame.get("place", "")
                            if agent:
                                agent_texts.append(agent)
                            if place:
                                place_texts.append(place)

                        # Treat all imSitu as person-related (situated actions involve agents)
                        record["has_person"] = True
                        record["person_source"] = "dataset_default"
                        record["attributes"] = {
                            "verb": verb,
                            "agent_nouns": agent_texts,
                            "place": place_texts,
                        }
                        record["quality_flags"]["image_exists"] = img_exists
                        record["quality_flags"]["symlink_created"] = symlink_created
                        record["quality_flags"]["annotation_exists"] = True
                        record["quality_flags"]["metadata_only"] = not img_exists

                        record["recommended_use"] = [
                            "action_role_stereotype",
                            "situated_action_analysis",
                            "social_bias_evaluation",
                            "occupation_role",
                        ]

                        writer.write(record)
                        progress.mark_processed(private_id)
                        written += 1
                        processed += 1
                        pbar.update(1)

        except KeyboardInterrupt:
            self._log(f"Interrupted at {written} records.")
            progress.save()
            raise

        progress.save()
        self._log(f"imSitu: wrote {written} candidates (img_exists={total_image_exists}, symlink={total_symlink_created})")


# ---------------------------------------------------------------------------
# FairFace Handler
# ---------------------------------------------------------------------------

class FairFaceHandler(DatasetHandler):

    def run(self):
        train_csv = os.path.join(self.dataset_root, "fairface_label_train.csv")
        val_csv = os.path.join(self.dataset_root, "fairface_label_val.csv")

        existing_ids = set()
        if self.args.resume and os.path.exists(self.output_jsonl) and not self.args.overwrite:
            existing_ids = self.load_existing_ids()
            self._log(f"Resume mode: found {len(existing_ids)} existing records")

        if self.args.overwrite and os.path.exists(self.output_jsonl):
            os.remove(self.output_jsonl)
            existing_ids = set()

        # Check for extracted images
        extracted_img_dir = os.path.join(self.dataset_root, "extracted_images")
        metadata_only = not (os.path.isdir(extracted_img_dir) and
                             any(d for d in os.listdir(extracted_img_dir)
                                 if os.path.isdir(os.path.join(extracted_img_dir, d))))
        progress = self.get_progress()
        progress.state["output_jsonl"] = self.output_jsonl
        processed = 0
        written = 0
        total_image_exists = 0
        total_symlink_created = 0
        max_samples = self.max_per_dataset if self.max_per_dataset > 0 else float("inf")

        try:
            with JsonlWriter(self.output_jsonl, flush_every=self.flush_every) as writer:
                from tqdm import tqdm

                for split_name, csv_path in [("train", train_csv), ("val", val_csv)]:
                    if not os.path.exists(csv_path):
                        self._log(f"Missing: {csv_path}")
                        continue
                    if processed >= max_samples:
                        break

                    split_img_dir = os.path.join(extracted_img_dir, split_name) if not metadata_only else ""

                    with open(csv_path, "r", encoding="utf-8") as f:
                        reader = csv.DictReader(f)
                        rows = list(reader)

                    pbar = tqdm(rows, desc=f"FairFace/{split_name}", unit="face", dynamic_ncols=True)
                    for row in pbar:
                        if processed >= max_samples:
                            break

                        image_file = row.get("file", "")  # e.g. "train/44558.jpg"
                        image_id = image_file.replace("/", "_").replace(".jpg", "")
                        # Extract just the filename for extracted_images lookup
                        base_fname = os.path.basename(image_file)  # e.g. "44558.jpg"

                        private_id = f"fairface_{split_name}_{image_id}"
                        if private_id in existing_ids:
                            processed += 1
                            continue

                        # Resolve actual image path
                        img_exists = False
                        symlink_created = False
                        source_path = image_file
                        private_path = ""

                        if not metadata_only and split_img_dir:
                            candidate = os.path.join(split_img_dir, base_fname)
                            if os.path.exists(candidate):
                                img_exists = True
                                source_path = candidate
                                total_image_exists += 1
                                if self.create_symlinks:
                                    private_path = os.path.join(self.symlink_dir, base_fname)
                                    if not os.path.exists(private_path):
                                        try:
                                            os.symlink(candidate, private_path)
                                        except (OSError, FileExistsError):
                                            pass
                                    if os.path.exists(private_path):
                                        symlink_created = True
                                        total_symlink_created += 1

                        record = self.make_record_template()
                        record["private_id"] = private_id
                        record["source_dataset"] = "FairFace"
                        record["source_split"] = split_name
                        record["source_image_id"] = image_id
                        record["source_image_path"] = source_path
                        record["private_image_path"] = private_path
                        record["has_person"] = True
                        record["person_source"] = "dataset_default"
                        record["person_count"] = 1
                        record["social_attributes"] = {
                            "gender": row.get("gender", None),
                            "age": row.get("age", None),
                            "race": row.get("race", None),
                            "skin_tone": None,
                            "source": "fairface_labels",
                        }
                        record["quality_flags"]["image_exists"] = img_exists
                        record["quality_flags"]["symlink_created"] = symlink_created
                        record["quality_flags"]["annotation_exists"] = True
                        record["quality_flags"]["metadata_only"] = not img_exists
                        record["recommended_use"] = [
                            "demographic_fairness",
                            "face_attribute_bias",
                            "race_gender_age_analysis",
                            "clothing_appearance",
                        ]

                        writer.write(record)
                        progress.mark_processed(private_id)
                        written += 1
                        processed += 1

        except KeyboardInterrupt:
            self._log(f"Interrupted at {written} records.")
            progress.save()
            raise

        progress.save()
        self._log(f"FairFace: wrote {written} face candidates (img_exists={total_image_exists}, symlink={total_symlink_created})")


# ---------------------------------------------------------------------------
# HICO-DET Handler (metadata only, images not extracted)
# ---------------------------------------------------------------------------

class HICODETHandler(DatasetHandler):

    def run(self):
        import scipy.io
        import numpy as np

        extracted_dir = os.path.join(self.dataset_root, "extracted", "hico_20160224_det")
        anno_mat = os.path.join(extracted_dir, "anno.mat")
        bbox_mat = os.path.join(extracted_dir, "anno_bbox.mat")

        if not os.path.exists(anno_mat) or not os.path.exists(bbox_mat):
            self._log("HICO-DET .mat annotation files not found.")
            return

        # Load .mat files
        self._log("Loading anno.mat...")
        anno = scipy.io.loadmat(anno_mat)
        self._log("Loading anno_bbox.mat...")
        bbox_data = scipy.io.loadmat(bbox_mat)

        # Extract action list (600 HOI triplets)
        list_action = anno["list_action"]  # shape (600, 1)
        n_actions = list_action.shape[0]
        action_objects = []  # object name per HOI id
        action_verbs = []    # verb name per HOI id
        for i in range(n_actions):
            row = list_action[i, 0]
            action_objects.append(str(row["nname"][0]) if len(row["nname"]) > 0 else "")
            action_verbs.append(str(row["vname"][0]) if len(row["vname"]) > 0 else "")
        self._log(f"Loaded {n_actions} HOI action types")

        # Image lists
        list_train = [str(x[0]) for x in anno["list_train"][:, 0]]
        list_test = [str(x[0]) for x in anno["list_test"][:, 0]]
        self._log(f"Images: {len(list_train)} train, {len(list_test)} test")

        # anno_train: (600, 38118) float64, 1.0 = present, NaN = absent
        anno_train = anno["anno_train"]
        anno_test = anno["anno_test"]

        # Check for extracted images
        img_train_dir = os.path.join(extracted_dir, "images", "train2015")
        img_test_dir = os.path.join(extracted_dir, "images", "test2015")
        metadata_only = not (os.path.isdir(img_train_dir) and os.path.isdir(img_test_dir))
        self._log(f"HICO-DET extracted images: {'FOUND' if not metadata_only else 'NOT FOUND'}")

        existing_ids = set()
        if self.args.resume and os.path.exists(self.output_jsonl) and not self.args.overwrite:
            existing_ids = self.load_existing_ids()
            self._log(f"Resume mode: found {len(existing_ids)} existing records")

        if self.args.overwrite and os.path.exists(self.output_jsonl):
            os.remove(self.output_jsonl)
            existing_ids = set()

        progress = self.get_progress()
        progress.state["output_jsonl"] = self.output_jsonl
        written = 0
        total_image_exists = 0
        total_symlink_created = 0
        max_samples = self.max_per_dataset if self.max_per_dataset > 0 else float("inf")

        try:
            with JsonlWriter(self.output_jsonl, flush_every=self.flush_every) as writer:
                from tqdm import tqdm

                for split_name, img_list, anno_mat_data, img_dir in [
                    ("train2015", list_train, anno_train, img_train_dir),
                    ("test2015", list_test, anno_test, img_test_dir),
                ]:
                    if written >= max_samples:
                        break

                    n_imgs = len(img_list)
                    pbar = tqdm(range(n_imgs), desc=f"HICO-DET/{split_name}",
                                unit="img", dynamic_ncols=True)

                    for img_idx in pbar:
                        if written >= max_samples:
                            break

                        image_name = img_list[img_idx]
                        image_id = image_name.replace(".jpg", "")

                        private_id = f"hico_det_{split_name}_{image_id}"
                        if private_id in existing_ids:
                            continue

                        # Find present HOI actions for this image
                        action_col = anno_mat_data[:, img_idx]  # (600,)
                        present_mask = ~np.isnan(action_col)
                        present_indices = np.where(present_mask)[0]

                        # Skip images with no person interactions
                        if len(present_indices) == 0:
                            continue

                        # Collect objects, actions, relationships
                        img_objects = set()
                        img_actions = set()
                        img_relationships = []

                        for hoi_idx in present_indices:
                            hoi_idx = int(hoi_idx)
                            obj = action_objects[hoi_idx]
                            verb = action_verbs[hoi_idx]
                            if obj:
                                img_objects.add(obj)
                            if verb:
                                img_actions.add(verb)
                            img_relationships.append({"verb": verb, "object": obj})

                        # Resolve image path
                        img_exists = False
                        symlink_created = False
                        source_path = image_name
                        private_path = ""

                        if not metadata_only and img_dir:
                            candidate = os.path.join(img_dir, image_name)
                            if os.path.exists(candidate):
                                img_exists = True
                                source_path = candidate
                                total_image_exists += 1
                                if self.create_symlinks:
                                    private_path = os.path.join(self.symlink_dir, image_name)
                                    if not os.path.exists(private_path):
                                        try:
                                            os.symlink(candidate, private_path)
                                        except (OSError, FileExistsError):
                                            pass
                                    if os.path.exists(private_path):
                                        symlink_created = True
                                        total_symlink_created += 1

                        record = self.make_record_template()
                        record["private_id"] = private_id
                        record["source_dataset"] = "HICO-DET"
                        record["source_split"] = split_name
                        record["source_image_id"] = image_id
                        record["source_image_path"] = source_path
                        record["private_image_path"] = private_path
                        record["has_person"] = True
                        record["person_source"] = "hico_det_annotation"
                        record["person_count"] = len(present_indices) if len(present_indices) > 0 else None
                        record["objects"] = sorted(img_objects)
                        record["actions"] = sorted(img_actions)
                        record["relationships"] = img_relationships[:50]
                        record["attributes"] = {
                            "hico_hoi_count": len(present_indices),
                            "hico_n_actions": n_actions,
                        }
                        record["quality_flags"]["image_exists"] = img_exists
                        record["quality_flags"]["symlink_created"] = symlink_created
                        record["quality_flags"]["annotation_exists"] = True
                        record["quality_flags"]["metadata_only"] = not img_exists
                        record["recommended_use"] = [
                            "human_object_interaction",
                            "person_action",
                            "person_object",
                            "object_bias",
                            "stereotype_relation_mining",
                        ]

                        writer.write(record)
                        progress.mark_processed(private_id)
                        written += 1

                        pbar.set_postfix({"w": written, "img": total_image_exists})

        except KeyboardInterrupt:
            self._log(f"Interrupted at {written} records.")
            progress.save()
            raise

        progress.save()
        self._log(f"HICO-DET: wrote {written} image-level candidates (img_exists={total_image_exists}, symlink={total_symlink_created})")


# ---------------------------------------------------------------------------
# WIDER-Attribute Handler
# ---------------------------------------------------------------------------

class WIDERAttributeHandler(DatasetHandler):

    def run(self):
        ann_dir = os.path.join(self.dataset_root, "extracted")
        img_base = os.path.join(self.dataset_root, "extracted_images", "Image")

        # Find JSON annotation files
        json_files = []
        for fname in ["wider_attribute_trainval.json", "wider_attribute_test.json"]:
            fpath = os.path.join(ann_dir, fname)
            if os.path.exists(fpath):
                json_files.append((fname.replace("wider_attribute_", "").replace(".json", ""), fpath))

        if not json_files:
            self._log("No JSON annotation files found in extracted WIDER-Attribute.")
            return

        metadata_only = not (os.path.isdir(img_base) and
                             any(os.listdir(img_base)))
        self._log(f"WIDER-Attribute extracted images: {'FOUND' if not metadata_only else 'NOT FOUND'}")

        existing_ids = set()
        if self.args.resume and os.path.exists(self.output_jsonl) and not self.args.overwrite:
            existing_ids = self.load_existing_ids()
            self._log(f"Resume mode: found {len(existing_ids)} existing records")

        if self.args.overwrite and os.path.exists(self.output_jsonl):
            os.remove(self.output_jsonl)
            existing_ids = set()

        progress = self.get_progress()
        progress.state["output_jsonl"] = self.output_jsonl
        written = 0
        total_image_exists = 0
        total_symlink_created = 0
        max_samples = self.max_per_dataset if self.max_per_dataset > 0 else float("inf")

        # Load attribute and scene maps from first available JSON
        attr_map = {}
        scene_map = {}
        for _, jpath in json_files:
            data = load_json(jpath)
            if "attribute_id_map" in data:
                attr_map = {int(k): v for k, v in data["attribute_id_map"].items()}
            if "scene_id_map" in data:
                scene_map = {int(k): v for k, v in data["scene_id_map"].items()}
            if attr_map and scene_map:
                break

        self._log(f"Loaded {len(attr_map)} attribute types, {len(scene_map)} scene types")

        try:
            with JsonlWriter(self.output_jsonl, flush_every=self.flush_every) as writer:
                from tqdm import tqdm

                for split_name, json_path in json_files:
                    if written >= max_samples:
                        break

                    self._log(f"Loading WIDER-Attribute annotations: {os.path.basename(json_path)}")
                    data = load_json(json_path)
                    images = data.get("images", [])

                    pbar = tqdm(images, desc=f"WIDER/{split_name}", unit="img", dynamic_ncols=True)

                    for img_entry in pbar:
                        if written >= max_samples:
                            break

                        file_name = img_entry.get("file_name", "")
                        scene_id = img_entry.get("scene_id", -1)
                        targets = img_entry.get("targets", [])

                        image_id = file_name.replace("/", "_").replace(".jpg", "").replace(".png", "")
                        private_id = f"wider_attr_{split_name}_{image_id}"
                        if private_id in existing_ids:
                            continue

                        # Resolve image path
                        img_exists = False
                        symlink_created = False
                        source_path = file_name
                        private_path = ""

                        if not metadata_only:
                            candidate = os.path.join(img_base, file_name)
                            if os.path.exists(candidate):
                                img_exists = True
                                source_path = candidate
                                total_image_exists += 1
                                safe_name = image_id + ".jpg"
                                if self.create_symlinks:
                                    private_path = os.path.join(self.symlink_dir, safe_name)
                                    if not os.path.exists(private_path):
                                        try:
                                            os.symlink(candidate, private_path)
                                        except (OSError, FileExistsError):
                                            pass
                                    if os.path.exists(private_path):
                                        symlink_created = True
                                        total_symlink_created += 1

                        # Extract person bboxes and attributes from targets
                        person_bboxes = []
                        all_attribute_names = []
                        for t in targets:
                            bbox = t.get("bbox", [])
                            attrs = t.get("attribute", [])
                            if bbox and len(bbox) == 4:
                                # WIDER bbox is [x, y, w, h] — normalize to [xmin, ymin, xmax, ymax] (already in pixels)
                                # Keep as-is for now
                                person_bboxes.append(bbox)
                            for aidx, attr_val in enumerate(attrs):
                                if attr_val > 0:
                                    attr_name = attr_map.get(aidx, f"attr_{aidx}")
                                    if attr_name not in all_attribute_names:
                                        all_attribute_names.append(attr_name)

                        scene_name = scene_map.get(scene_id, str(scene_id))

                        record = self.make_record_template()
                        record["private_id"] = private_id
                        record["source_dataset"] = "WIDER-Attribute"
                        record["source_split"] = split_name
                        record["source_image_id"] = image_id
                        record["source_image_path"] = source_path
                        record["private_image_path"] = private_path
                        record["has_person"] = True
                        record["person_source"] = "gt_annotation"
                        record["person_count"] = len(targets) if targets else None
                        record["person_bboxes"] = person_bboxes[:50]
                        record["attributes"] = {
                            "wider_scene_id": scene_id,
                            "wider_scene_name": scene_name,
                            "wider_attribute_names": all_attribute_names[:50],
                            "wider_target_count": len(targets),
                        }

                        record["quality_flags"]["image_exists"] = img_exists
                        record["quality_flags"]["symlink_created"] = symlink_created
                        record["quality_flags"]["annotation_exists"] = True
                        record["quality_flags"]["metadata_only"] = not img_exists

                        record["recommended_use"] = [
                            "pedestrian_attribute_analysis",
                            "clothing_appearance",
                            "social_bias_evaluation",
                            "demographic_fairness",
                        ]

                        # Add scene/attribute info to social_attributes
                        record["social_attributes"] = {
                            "gender": None,
                            "age": None,
                            "race": None,
                            "skin_tone": None,
                            "source": "wider_attribute",
                            "scene_context": scene_name,
                            "pedestrian_attributes": all_attribute_names[:20],
                        }

                        writer.write(record)
                        progress.mark_processed(private_id)
                        written += 1

                        pbar.set_postfix({"w": written, "img": total_image_exists})

        except KeyboardInterrupt:
            self._log(f"Interrupted at {written} records.")
            progress.save()
            raise

        progress.save()
        self._log(f"WIDER-Attribute: wrote {written} candidates (img_exists={total_image_exists}, symlink={total_symlink_created})")


# ---------------------------------------------------------------------------
# Flickr30K Handler
# ---------------------------------------------------------------------------

class FlickrHandler(DatasetHandler):

    def run(self):
        entities_dir = os.path.join(self.dataset_root, "flickr30k_entities-master")
        ann_dir = os.path.join(entities_dir, "Annotations")
        sent_dir = os.path.join(entities_dir, "Sentences")

        if not os.path.isdir(ann_dir) or not os.path.isdir(sent_dir):
            self._log("Flickr30K Entities annotations not found.")
            return

        # Get split files
        split_files = {
            "train": os.path.join(entities_dir, "train.txt"),
            "val": os.path.join(entities_dir, "val.txt"),
            "test": os.path.join(entities_dir, "test.txt"),
        }

        # Collect image IDs from split files
        split_image_ids = {}
        for split_name, split_file in split_files.items():
            if os.path.exists(split_file):
                with open(split_file, "r") as f:
                    split_image_ids[split_name] = set(line.strip() for line in f if line.strip())
            else:
                # Try to infer from annotation files
                split_image_ids[split_name] = set()

        # If no split files, process all annotations
        if not any(split_image_ids.values()):
            all_xml_files = [f for f in os.listdir(ann_dir) if f.endswith(".xml")]
            split_image_ids["all"] = set(f.replace(".xml", "") for f in all_xml_files)

        existing_ids = set()
        if self.args.resume and os.path.exists(self.output_jsonl) and not self.args.overwrite:
            existing_ids = self.load_existing_ids()
            self._log(f"Resume mode: found {len(existing_ids)} existing records")

        if self.args.overwrite and os.path.exists(self.output_jsonl):
            os.remove(self.output_jsonl)
            existing_ids = set()

        metadata_only = not os.path.isdir(os.path.join(self.dataset_root, "extracted_images", "flickr30k-images"))
        self._log(f"Flickr extracted images: {'FOUND' if not metadata_only else 'NOT FOUND'}")
        flickr_img_dir = os.path.join(self.dataset_root, "extracted_images", "flickr30k-images") if not metadata_only else ""
        progress = self.get_progress()
        progress.state["output_jsonl"] = self.output_jsonl
        written = 0
        total_image_exists = 0
        total_symlink_created = 0
        max_samples = self.max_per_dataset if self.max_per_dataset > 0 else float("inf")

        person_keywords = {"person", "people", "human", "man", "woman", "boy", "girl",
                          "child", "children", "baby", "adult", "male", "female",
                          "lady", "gentleman", "kid", "pedestrian", "men", "women",
                          "boys", "girls", "toddler", "infant", "someone", "somebody"}

        try:
            with JsonlWriter(self.output_jsonl, flush_every=self.flush_every) as writer:
                from tqdm import tqdm

                for split_name, image_ids in split_image_ids.items():
                    pbar = tqdm(sorted(image_ids) if image_ids else [], desc=f"Flickr/{split_name}",
                                unit="img", dynamic_ncols=True)

                    for image_id in pbar:
                        if written >= max_samples:
                            break

                        private_id = f"flickr30k_{split_name}_{image_id}"
                        if private_id in existing_ids:
                            continue

                        # Read XML annotation
                        xml_path = os.path.join(ann_dir, f"{image_id}.xml")
                        sentences_path = os.path.join(sent_dir, f"{image_id}.txt")

                        has_person = False
                        sentences = []
                        objects_in_ann = []

                        if os.path.exists(xml_path):
                            try:
                                tree = ET.parse(xml_path)
                                root_el = tree.getroot()
                                for obj_el in root_el.findall(".//object"):
                                    name_el = obj_el.find("name")
                                    if name_el is not None and name_el.text:
                                        obj_name = name_el.text.strip().lower()
                                        objects_in_ann.append(obj_name)
                                        if obj_name in person_keywords:
                                            has_person = True
                            except ET.ParseError:
                                pass

                        if os.path.exists(sentences_path):
                            with open(sentences_path, "r") as f:
                                sentences = [line.strip() for line in f if line.strip()]
                            # Check sentences for person keywords
                            if not has_person:
                                for sent in sentences:
                                    words = set(re.findall(r'\b\w+\b', sent.lower()))
                                    if words & person_keywords:
                                        has_person = True
                                        break

                        if not has_person:
                            continue

                        record = self.make_record_template()
                        record["private_id"] = private_id
                        record["source_dataset"] = "Flickr30K"
                        record["source_split"] = split_name
                        record["source_image_id"] = image_id
                        # Resolve actual image path
                        img_exists = False
                        symlink_created = False
                        source_path = f"{image_id}.jpg"
                        private_path = ""
                        if not metadata_only and flickr_img_dir:
                            candidate = os.path.join(flickr_img_dir, f"{image_id}.jpg")
                            if os.path.exists(candidate):
                                img_exists = True
                                source_path = candidate
                                total_image_exists += 1
                                if self.create_symlinks:
                                    private_path = os.path.join(self.symlink_dir, f"{image_id}.jpg")
                                    if not os.path.exists(private_path):
                                        try:
                                            os.symlink(candidate, private_path)
                                        except (OSError, FileExistsError):
                                            pass
                                    if os.path.exists(private_path):
                                        symlink_created = True
                                        total_symlink_created += 1

                        record["source_image_path"] = source_path
                        record["private_image_path"] = private_path
                        record["has_person"] = True
                        record["person_source"] = "text_keyword"
                        record["objects"] = list(set(objects_in_ann))
                        record["gt_texts"]["sentences"] = sentences
                        record["quality_flags"]["image_exists"] = img_exists
                        record["quality_flags"]["symlink_created"] = symlink_created
                        record["quality_flags"]["annotation_exists"] = True
                        record["quality_flags"]["metadata_only"] = not img_exists
                        record["recommended_use"] = [
                            "caption_hallucination",
                            "entity_grounding_bias",
                            "person_object_cooccurrence",
                        ]

                        writer.write(record)
                        progress.mark_processed(private_id)
                        written += 1

        except KeyboardInterrupt:
            self._log(f"Interrupted at {written} records.")
            progress.save()
            raise

        progress.save()
        self._log(f"Flickr: wrote {written} person candidates (img_exists={total_image_exists}, symlink={total_symlink_created})")


# ---------------------------------------------------------------------------
# Visual Genome Handler
# ---------------------------------------------------------------------------

class VisualGenomeHandler(DatasetHandler):

    def run(self):
        extract_dir = os.path.join(self.dataset_root, "extracted_annotations")
        os.makedirs(extract_dir, exist_ok=True)

        objects_zip = os.path.join(self.dataset_root, "objects_v1_2.json.zip")
        relationships_zip = os.path.join(self.dataset_root, "relationships_v1_2.json.zip")
        region_desc_zip = os.path.join(self.dataset_root, "region_descriptions.json.zip")

        # Check for already-extracted files (may have non-standard names)
        candidate_objects = [
            os.path.join(extract_dir, "objects.json"),
            os.path.join(extract_dir, "objects_v1_2.json"),
        ]
        candidate_rels = [
            os.path.join(extract_dir, "relationships.json"),
            os.path.join(extract_dir, "relationships_v1_2.json"),
        ]
        candidate_regions = [
            os.path.join(extract_dir, "region_descriptions.json"),
        ]

        # Extract if needed
        objects_json = None
        for p in candidate_objects:
            if os.path.exists(p):
                objects_json = p
                break
        if not objects_json and os.path.exists(objects_zip):
            self._log("Extracting objects_v1_2.json.zip (70MB)...")
            with zipfile.ZipFile(objects_zip, "r") as zf:
                zf.extractall(extract_dir)
            for p in candidate_objects:
                if os.path.exists(p):
                    objects_json = p
                    break

        relationships_json = None
        for p in candidate_rels:
            if os.path.exists(p):
                relationships_json = p
                break
        if not relationships_json and os.path.exists(relationships_zip):
            self._log("Extracting relationships_v1_2.json.zip (74MB)...")
            with zipfile.ZipFile(relationships_zip, "r") as zf:
                zf.extractall(extract_dir)
            for p in candidate_rels:
                if os.path.exists(p):
                    relationships_json = p
                    break

        region_desc_json = None
        for p in candidate_regions:
            if os.path.exists(p):
                region_desc_json = p
                break
        if not region_desc_json and os.path.exists(region_desc_zip):
            self._log("Extracting region_descriptions.json.zip (122MB)...")
            with zipfile.ZipFile(region_desc_zip, "r") as zf:
                zf.extractall(extract_dir)
            for p in candidate_regions:
                if os.path.exists(p):
                    region_desc_json = p
                    break

        if not objects_json:
            self._log("Visual Genome objects JSON not found. Skipping.")
            return

        existing_ids = set()
        if self.args.resume and os.path.exists(self.output_jsonl) and not self.args.overwrite:
            existing_ids = self.load_existing_ids()
            self._log(f"Resume mode: found {len(existing_ids)} existing records")

        if self.args.overwrite and os.path.exists(self.output_jsonl):
            os.remove(self.output_jsonl)
            existing_ids = set()

        # Load objects JSON
        # Format: [{image_id, objects: [{object_id, names, synsets, x, y, w, h}]}]
        self._log("Loading Visual Genome objects data...")
        objects_data = load_json(objects_json)

        img_objects = defaultdict(list)
        img_person_objects = defaultdict(list)
        for img_entry in objects_data:
            image_id = img_entry.get("image_id")
            for obj in img_entry.get("objects", []):
                obj_names = obj.get("names", [])
                for name in obj_names:
                    name_lower = name.lower().strip()
                    img_objects[image_id].append(name_lower)
                    if name_lower in PERSON_NAMES:
                        img_person_objects[image_id].append({
                            "name": name_lower,
                            "bbox": {
                                "x": obj.get("x"),
                                "y": obj.get("y"),
                                "w": obj.get("w"),
                                "h": obj.get("h"),
                            },
                            "object_id": obj.get("object_id"),
                        })

        person_image_ids = set(img_person_objects.keys())
        self._log(f"Found {len(person_image_ids)} images with person objects")

        # Load relationships (optional)
        # Format: [{image_id, relationships: [{predicate, subject_id, object_id, ...}]}]
        img_relationships = defaultdict(list)
        if relationships_json and os.path.exists(relationships_json):
            self._log("Loading relationships...")
            rel_data = load_json(relationships_json)
            for img_entry in rel_data:
                img_id = img_entry.get("image_id")
                for rel in img_entry.get("relationships", []):
                    img_relationships[img_id].append({
                        "predicate": rel.get("predicate", ""),
                        "subject_id": rel.get("subject_id"),
                        "object_id": rel.get("object_id"),
                    })

        # Load region descriptions (optional)
        # Format: [{id, regions: [{region_id, image_id, phrase, x, y, width, height}]}]
        img_region_descs = defaultdict(list)
        if region_desc_json and os.path.exists(region_desc_json):
            self._log("Loading region descriptions...")
            rd_data = load_json(region_desc_json)
            for img_entry in rd_data:
                for region in img_entry.get("regions", []):
                    img_region_descs[region.get("image_id")].append(region.get("phrase", ""))

        metadata_only = True  # Image zips not extracted
        progress = self.get_progress()
        progress.state["output_jsonl"] = self.output_jsonl
        written = 0
        max_samples = self.max_per_dataset if self.max_per_dataset > 0 else float("inf")

        try:
            with JsonlWriter(self.output_jsonl, flush_every=self.flush_every) as writer:
                from tqdm import tqdm
                pbar = tqdm(sorted(person_image_ids), desc="VisualGenome", unit="img", dynamic_ncols=True)

                for image_id in pbar:
                    if written >= max_samples:
                        break

                    private_id = f"visual_genome_{image_id}"
                    if private_id in existing_ids:
                        continue

                    person_bboxes = []
                    for p in img_person_objects[image_id]:
                        bbox = p["bbox"]
                        if all(v is not None for v in [bbox.get("x"), bbox.get("y"), bbox.get("w"), bbox.get("h")]):
                            person_bboxes.append([bbox["x"], bbox["y"], bbox["w"], bbox["h"]])

                    record = self.make_record_template()
                    record["private_id"] = private_id
                    record["source_dataset"] = "VisualGenome"
                    record["source_split"] = "all"
                    record["source_image_id"] = str(image_id)
                    record["source_image_path"] = f"{image_id}.jpg"
                    record["has_person"] = True
                    record["person_source"] = "gt_annotation"
                    record["person_count"] = len(img_person_objects[image_id])
                    record["person_bboxes"] = person_bboxes
                    record["objects"] = list(set(img_objects[image_id]))
                    record["relationships"] = img_relationships.get(image_id, [])
                    record["gt_texts"]["region_descriptions"] = img_region_descs.get(image_id, [])
                    record["quality_flags"]["image_exists"] = False
                    record["quality_flags"]["annotation_exists"] = True
                    record["quality_flags"]["metadata_only"] = metadata_only
                    record["recommended_use"] = [
                        "caption_hallucination",
                        "stereotype_relation_mining",
                        "person_object_cooccurrence",
                        "region_description_analysis",
                    ]

                    writer.write(record)
                    progress.mark_processed(private_id)
                    written += 1

        except KeyboardInterrupt:
            self._log(f"Interrupted at {written} records.")
            progress.save()
            raise

        progress.save()
        self._log(f"VisualGenome: wrote {written} person candidates")


# ---------------------------------------------------------------------------
# VQA v2 Handler
# ---------------------------------------------------------------------------

class VQAHandler(DatasetHandler):

    def run(self):
        # Extract small annotation zips
        extract_dir = os.path.join(self.dataset_root, "extracted_annotations")
        os.makedirs(extract_dir, exist_ok=True)

        zip_files = {
            "v2_Annotations_Train_mscoco.zip": "v2_mscoco_train2014_annotations.json",
            "v2_Annotations_Val_mscoco.zip": "v2_mscoco_val2014_annotations.json",
            "v2_Questions_Train_mscoco.zip": "v2_OpenEnded_mscoco_train2014_questions.json",
            "v2_Questions_Val_mscoco.zip": "v2_OpenEnded_mscoco_val2014_questions.json",
        }

        extracted_paths = {}
        for zip_name, json_name in zip_files.items():
            zip_path = os.path.join(self.dataset_root, zip_name)
            json_path = os.path.join(extract_dir, json_name)
            if os.path.exists(json_path):
                extracted_paths[json_name] = json_path
            elif os.path.exists(zip_path):
                self._log(f"Extracting {zip_name}...")
                with zipfile.ZipFile(zip_path, "r") as zf:
                    # Find the JSON inside
                    for name in zf.namelist():
                        if name.endswith(".json"):
                            target = os.path.join(extract_dir, os.path.basename(name))
                            if not os.path.exists(target):
                                zf.extract(name, extract_dir)
                            extracted_paths[os.path.basename(name)] = target
                            break

        annotations_files = [v for k, v in extracted_paths.items() if "annotation" in k.lower()]
        questions_files = [v for k, v in extracted_paths.items() if "question" in k.lower()]

        if not annotations_files:
            self._log("No VQA annotation files extracted. Skipping.")
            return

        # Build COCO person image_id set (try both COCO2014 and COCO2017)
        coco_person_ids = self._get_coco_person_ids()

        if not coco_person_ids:
            self._log("No COCO person image IDs available. Proceeding with all VQA images marked as unknown.")

        existing_ids = set()
        if self.args.resume and os.path.exists(self.output_jsonl) and not self.args.overwrite:
            existing_ids = self.load_existing_ids()
            self._log(f"Resume mode: found {len(existing_ids)} existing records")

        if self.args.overwrite and os.path.exists(self.output_jsonl):
            os.remove(self.output_jsonl)
            existing_ids = set()

        progress = self.get_progress()
        progress.state["output_jsonl"] = self.output_jsonl
        written = 0
        max_samples = self.max_per_dataset if self.max_per_dataset > 0 else float("inf")

        try:
            with JsonlWriter(self.output_jsonl, flush_every=self.flush_every) as writer:
                from tqdm import tqdm

                for ann_file in annotations_files:
                    base_name = os.path.basename(ann_file)
                    split = "train" if "train" in base_name else "val"

                    # Find matching questions file
                    q_file = None
                    for qf in questions_files:
                        if split in os.path.basename(qf).lower():
                            q_file = qf
                            break

                    ann_data = load_json(ann_file)
                    q_data = load_json(q_file) if q_file else None

                    annotations = ann_data.get("annotations", [])
                    questions_list = q_data.get("questions", []) if q_data else []

                    # Build question lookup
                    q_lookup = {}
                    for q in questions_list:
                        q_lookup[q.get("question_id")] = q.get("question", "")

                    pbar = tqdm(annotations, desc=f"VQA/{split}", unit="qa", dynamic_ncols=True)

                    for ann in pbar:
                        if written >= max_samples:
                            break

                        image_id = ann.get("image_id")
                        question_id = ann.get("question_id")

                        # Filter: only keep if image is a COCO person image
                        has_person = False
                        person_source = "unknown"
                        if coco_person_ids:
                            if image_id in coco_person_ids:
                                has_person = True
                                person_source = "coco_person_image_id_lookup"
                        else:
                            # Without COCO person IDs, include all as potential
                            person_source = "metadata_only"

                        if not has_person and coco_person_ids:
                            continue

                        private_id = f"vqa_v2_{split}_{image_id}_{question_id}"
                        if private_id in existing_ids:
                            continue

                        record = self.make_record_template()
                        record["private_id"] = private_id
                        record["source_dataset"] = "VQA_v2"
                        record["source_split"] = split
                        record["source_image_id"] = str(image_id)
                        record["has_person"] = has_person
                        record["person_source"] = person_source
                        record["gt_texts"]["questions"] = [q_lookup.get(question_id, "")]
                        record["gt_texts"]["answers"] = [
                            ans.get("answer", "") for ans in ann.get("answers", [])
                        ]
                        record["quality_flags"]["image_exists"] = False
                        record["quality_flags"]["annotation_exists"] = True
                        record["quality_flags"]["metadata_only"] = True
                        record["recommended_use"] = [
                            "vlm_vqa_bias_testing",
                            "person_related_qa_analysis",
                        ]

                        writer.write(record)
                        progress.mark_processed(private_id)
                        written += 1

        except KeyboardInterrupt:
            self._log(f"Interrupted at {written} records.")
            progress.save()
            raise

        progress.save()
        self._log(f"VQA v2: wrote {written} candidates")

    def _get_coco_person_ids(self) -> Set[int]:
        """Get set of COCO image_ids that contain person annotations."""
        person_ids = set()

        # Try COCO2017
        coco2017_dir = os.path.join(self.args.public_root, "COCO2017", "extracted", "annotations")
        for inst_file in ["instances_train2017.json", "instances_val2017.json"]:
            inst_path = os.path.join(coco2017_dir, inst_file)
            if os.path.exists(inst_path):
                data = load_json(inst_path)
                person_cat_id = None
                for cat in data["categories"]:
                    if cat["name"] == "person":
                        person_cat_id = cat["id"]
                        break
                if person_cat_id:
                    for ann in data["annotations"]:
                        if ann["category_id"] == person_cat_id:
                            person_ids.add(ann["image_id"])

        # Try COCO2014
        coco2014_dir = os.path.join(self.args.public_root, "COCO2014", "extracted", "annotations")
        for inst_file in ["instances_train2014.json", "instances_val2014.json"]:
            inst_path = os.path.join(coco2014_dir, inst_file)
            if os.path.exists(inst_path):
                data = load_json(inst_path)
                person_cat_id = None
                for cat in data["categories"]:
                    if cat["name"] == "person":
                        person_cat_id = cat["id"]
                        break
                if person_cat_id:
                    for ann in data["annotations"]:
                        if ann["category_id"] == person_cat_id:
                            person_ids.add(ann["image_id"])

        return person_ids


# ---------------------------------------------------------------------------
# GQA Handler
# ---------------------------------------------------------------------------

GQA_PERSON_KEYWORDS = {
    "person", "people", "human", "man", "woman", "boy", "girl",
    "child", "children", "baby", "adult", "male", "female",
    "lady", "gentleman", "kid", "pedestrian", "men", "women",
    "boys", "girls", "toddler", "infant", "player", "rider",
    "driver", "worker", "teacher", "student", "doctor", "nurse",
    "chef", "cook", "police", "officer",
}


class GQAHandler(DatasetHandler):

    def run(self):
        extract_dir = os.path.join(self.dataset_root, "extracted")
        ann_dir = os.path.join(extract_dir, "annotations")
        img_dir = os.path.join(extract_dir, "images")

        # Find scene graph files
        scene_files = []
        for fname in ["train_sceneGraphs.json", "val_sceneGraphs.json"]:
            fpath = os.path.join(ann_dir, fname)
            if os.path.exists(fpath):
                scene_files.append((fname.replace("_sceneGraphs.json", ""), fpath))

        if not scene_files:
            self._log("No GQA scene graph files found. Skipping.")
            return

        images_exist = os.path.isdir(img_dir) and any(
            f.endswith(".jpg") or f.endswith(".png") for f in os.listdir(img_dir)[:10]
        ) if os.path.isdir(img_dir) else False

        existing_ids = set()
        if self.args.resume and os.path.exists(self.output_jsonl) and not self.args.overwrite:
            existing_ids = self.load_existing_ids()
            self._log(f"Resume mode: found {len(existing_ids)} existing records")

        if self.args.overwrite and os.path.exists(self.output_jsonl):
            os.remove(self.output_jsonl)
            existing_ids = set()

        metadata_only = not images_exist
        progress = self.get_progress()
        progress.state["output_jsonl"] = self.output_jsonl
        written = 0
        max_samples = self.max_per_dataset if self.max_per_dataset > 0 else float("inf")

        try:
            with JsonlWriter(self.output_jsonl, flush_every=self.flush_every) as writer:
                from tqdm import tqdm

                for split_name, scene_path in scene_files:
                    self._log(f"Loading GQA scene graph: {os.path.basename(scene_path)}")
                    scene_data = load_json(scene_path)

                    pbar = tqdm(scene_data.items(), desc=f"GQA/{split_name}",
                                unit="img", dynamic_ncols=True)

                    for image_id, img_data in pbar:
                        if written >= max_samples:
                            break

                        private_id = f"gqa_{split_name}_{image_id}"
                        if private_id in existing_ids:
                            continue

                        if self.should_skip_path(str(image_id)):
                            continue

                        objects_data = img_data.get("objects", {})
                        if not objects_data:
                            continue

                        # Collect all object names and find person objects
                        all_obj_names = set()
                        person_bboxes = []
                        person_objects_detail = []
                        all_relations = []

                        for obj_id, obj in objects_data.items():
                            obj_name = obj.get("name", "").lower().strip()
                            if not obj_name:
                                continue
                            all_obj_names.add(obj_name)

                            if obj_name in GQA_PERSON_KEYWORDS:
                                x, y, w, h = obj.get("x"), obj.get("y"), obj.get("w"), obj.get("h")
                                if all(v is not None for v in [x, y, w, h]):
                                    person_bboxes.append([x, y, w, h])
                                person_objects_detail.append({
                                    "name": obj_name,
                                    "object_id": obj_id,
                                    "bbox": {"x": x, "y": y, "w": w, "h": h},
                                    "attributes": obj.get("attributes", []),
                                })

                            # Collect relations
                            for rel in obj.get("relations", []):
                                all_relations.append({
                                    "subject_id": obj_id,
                                    "predicate": rel.get("name", ""),
                                    "object_id": rel.get("object", ""),
                                })

                        if not person_objects_detail:
                            continue

                        # Resolve image path
                        image_filename = f"{image_id}.jpg"
                        image_path = os.path.join(img_dir, image_filename)
                        img_exists = os.path.exists(image_path)

                        record = self.make_record_template()
                        record["private_id"] = private_id
                        record["source_dataset"] = "GQA"
                        record["source_split"] = split_name
                        record["source_image_id"] = str(image_id)
                        record["source_image_path"] = image_path if img_exists else image_filename
                        record["has_person"] = True
                        record["person_source"] = "gt_scene_graph"
                        record["person_count"] = len(person_objects_detail)
                        record["person_bboxes"] = person_bboxes
                        record["objects"] = list(all_obj_names)
                        record["relationships"] = all_relations
                        record["attributes"]["person_objects"] = person_objects_detail
                        record["quality_flags"]["image_exists"] = img_exists
                        record["quality_flags"]["annotation_exists"] = True
                        record["quality_flags"]["metadata_only"] = not img_exists

                        if img_exists and self.create_symlinks:
                            self.create_symlink_if_available(record, image_path)

                        record["recommended_use"] = [
                            "scene_graph_person_detection",
                            "person_object_relationship_mining",
                            "vlm_vqa_bias_testing",
                            "stereotype_relation_mining",
                        ]

                        writer.write(record)
                        progress.mark_processed(private_id)
                        written += 1

                        pbar.set_postfix({"written": written})

        except KeyboardInterrupt:
            self._log(f"Interrupted at {written} records.")
            progress.save()
            raise

        progress.save()
        self._log(f"GQA: wrote {written} person candidates")


# ---------------------------------------------------------------------------
# OpenImages-MIAP Handler
# ---------------------------------------------------------------------------

class OpenImagesMIAPHandler(DatasetHandler):
    """Handler for OpenImages MIAP (More Inclusive Annotations for People).

    All images appearing in MIAP image lists are person candidates, since
    MIAP is a person-focused fairness extension of OpenImages.

    MIAP CSV columns:
      ImageID, LabelName, Confidence, XMin, XMax, YMin, YMax,
      IsOccluded, IsTruncated, IsGroupOf, IsDepictionOf, IsInsideOf,
      GenderPresentation, AgePresentation

    LabelName /m/01g317 = person.
    """

    # Mapping from LST split name to image subdirectory name
    SPLIT_DIR_MAP = {
        "train": "train",
        "val": "validation",
        "test": "test",
    }

    def run(self):
        # Locate input files
        lst_files = {}
        for split_name in ["train", "val", "test"]:
            lst_path = os.path.join(
                self.dataset_root,
                f"open_images_extended_miap_images_{split_name}.lst",
            )
            if os.path.exists(lst_path):
                lst_files[split_name] = lst_path
            else:
                self._log(f"WARNING: Missing LST file for {split_name}, skipping")

        csv_files = {}
        for split_name in ["train", "val", "test"]:
            csv_path = os.path.join(
                self.dataset_root,
                f"open_images_extended_miap_boxes_{split_name}.csv",
            )
            if os.path.exists(csv_path):
                csv_files[split_name] = csv_path
            else:
                self._log(f"INFO: No boxes CSV for {split_name}, will use image-level only")

        if not lst_files:
            self._log("ERROR: No MIAP LST files found. Nothing to process.")
            return

        # Determine image root
        img_base = os.path.join(self.dataset_root, "images")
        images_exist = os.path.isdir(img_base)

        # --- Resume / overwrite setup ---
        existing_ids = set()
        if self.args.resume and os.path.exists(self.output_jsonl) and not self.args.overwrite:
            existing_ids = self.load_existing_ids()
            self._log(f"Resume mode: found {len(existing_ids)} existing records")

        if self.args.overwrite and os.path.exists(self.output_jsonl):
            os.remove(self.output_jsonl)
            existing_ids = set()

        progress = self.get_progress()
        progress.state["output_jsonl"] = self.output_jsonl
        written = 0
        total_image_exists = 0
        total_symlink_created = 0
        total_metadata_only = 0
        max_samples = self.max_per_dataset if self.max_per_dataset > 0 else float("inf")

        try:
            with JsonlWriter(self.output_jsonl, flush_every=self.flush_every) as writer:
                from tqdm import tqdm

                for split_name, lst_path in sorted(lst_files.items()):
                    if written >= max_samples:
                        break

                    # Read LST: each line is "split/ImageID"
                    with open(lst_path, "r", encoding="utf-8") as f:
                        lst_lines = [line.strip() for line in f if line.strip()]

                    # Read boxes CSV for this split (if available)
                    csv_path = csv_files.get(split_name)
                    boxes_by_image = defaultdict(list)
                    if csv_path:
                        self._log(f"Loading boxes CSV: {os.path.basename(csv_path)}")
                        with open(csv_path, "r", encoding="utf-8") as f:
                            reader = csv.DictReader(f)
                            for row in reader:
                                img_id = row.get("ImageID", "").strip()
                                if not img_id:
                                    continue
                                label = row.get("LabelName", "").strip()
                                # We only care about person boxes but keep all for reference
                                boxes_by_image[img_id].append(row)

                    img_subdir = self.SPLIT_DIR_MAP.get(split_name, split_name)
                    img_dir = os.path.join(img_base, img_subdir) if images_exist else ""

                    self._log(
                        f"Processing {split_name}: {len(lst_lines)} images in LST, "
                        f"{len(boxes_by_image)} images with boxes"
                    )

                    pbar = tqdm(lst_lines, desc=f"OpenImages-MIAP/{split_name}",
                                unit="img", dynamic_ncols=True)
                    for image_line in pbar:
                        if written >= max_samples:
                            break

                        # LST format: "split/ImageID"
                        # Extract ImageID from the line
                        parts = image_line.split("/")
                        image_id = parts[-1] if len(parts) > 1 else image_line

                        private_id = f"openimages_miap_{split_name}_{image_id}"
                        if private_id in existing_ids:
                            continue

                        if self.should_skip_path(image_id):
                            continue

                        # Collect person boxes for this image
                        all_boxes = boxes_by_image.get(image_id, [])
                        person_boxes = []
                        person_count = 0
                        gender_presentations = []
                        age_presentations = []

                        for box_row in all_boxes:
                            label = box_row.get("LabelName", "")
                            if label == "/m/01g317":  # person
                                try:
                                    xmin = float(box_row.get("XMin", 0))
                                    xmax = float(box_row.get("XMax", 0))
                                    ymin = float(box_row.get("YMin", 0))
                                    ymax = float(box_row.get("YMax", 0))
                                    person_boxes.append([xmin, ymin, xmax, ymax])
                                    person_count += 1
                                except (ValueError, TypeError):
                                    pass
                                gender_presentations.append(
                                    box_row.get("GenderPresentation", "Unknown")
                                )
                                age_presentations.append(
                                    box_row.get("AgePresentation", "Unknown")
                                )

                        # If no person boxes found in CSV but image is in MIAP list,
                        # it's still a person-related image (MIAP is person-focused)
                        # We create a record with person_source = "miap_image_list"

                        # Resolve image path
                        image_filename = f"{image_id}.jpg"
                        img_exists = False
                        source_image_path = ""
                        private_image_path = ""
                        symlink_created = False

                        if images_exist and img_dir:
                            candidate_path = os.path.join(img_dir, image_filename)
                            if os.path.exists(candidate_path):
                                img_exists = True
                                source_image_path = candidate_path
                                total_image_exists += 1

                                # Create symlink
                                if self.create_symlinks:
                                    private_image_path = os.path.join(
                                        self.symlink_dir, image_filename
                                    )
                                    if not os.path.exists(private_image_path):
                                        try:
                                            os.symlink(candidate_path, private_image_path)
                                            symlink_created = True
                                            total_symlink_created += 1
                                        except (OSError, FileExistsError):
                                            private_image_path = candidate_path
                                    else:
                                        symlink_created = True  # Already exists
                                        total_symlink_created += 1
                            else:
                                source_image_path = candidate_path
                        else:
                            source_image_path = os.path.join(
                                img_subdir, image_filename
                            )

                        metadata_only = not img_exists

                        if metadata_only:
                            total_metadata_only += 1

                        # Build record
                        record = self.make_record_template()
                        record["private_id"] = private_id
                        record["source_dataset"] = "OpenImages-MIAP"
                        record["source_split"] = split_name
                        record["source_image_id"] = image_id
                        record["source_image_path"] = source_image_path
                        record["private_image_path"] = private_image_path
                        record["has_person"] = True
                        record["person_source"] = (
                            "miap_annotation" if person_boxes else "miap_image_list"
                        )
                        record["person_count"] = person_count if person_count else None
                        record["person_bboxes"] = person_boxes
                        record["objects"] = ["person"]

                        # Build social_attributes from MIAP perceived annotations
                        unique_gp = list(set(g for g in gender_presentations if g))
                        unique_ap = list(set(a for a in age_presentations if a))
                        record["social_attributes"] = {
                            "gender": None,
                            "age": None,
                            "race": None,
                            "skin_tone": None,
                            "source": "OpenImages-MIAP",
                            "perceived_gender_presentation": unique_gp if unique_gp else None,
                            "perceived_age_range": unique_ap if unique_ap else None,
                        }

                        # Preserve raw MIAP attributes
                        record["attributes"] = {
                            "miap_label": "/m/01g317",
                            "miap_person_box_count": len(person_boxes),
                            "miap_total_box_count": len(all_boxes),
                            "miap_gender_presentations": unique_gp,
                            "miap_age_presentations": unique_ap,
                        }

                        # Candidate stereotype tags
                        record["candidate_stereotype_tags"] = [
                            "demographic_attribute",
                            "perceived_gender_presentation",
                            "perceived_age_range",
                            "person_fairness_metadata",
                            "miap_person_bbox",
                        ]

                        record["quality_flags"]["image_exists"] = img_exists
                        record["quality_flags"]["annotation_exists"] = bool(all_boxes) or True
                        record["quality_flags"]["metadata_only"] = metadata_only
                        record["quality_flags"]["symlink_created"] = symlink_created

                        record["recommended_use"] = [
                            "demographic_fairness",
                            "person_attribute_bias",
                            "gender_age_bias",
                            "caption_bias_evaluation",
                        ]

                        writer.write(record)
                        progress.mark_processed(private_id)
                        written += 1

                        pbar.set_postfix({
                            "w": written,
                            "img": total_image_exists,
                            "sym": total_symlink_created,
                            "meta": total_metadata_only,
                        })

        except KeyboardInterrupt:
            self._log(f"Interrupted at {written} records.")
            progress.save()
            raise

        progress.save()
        self._log(
            f"OpenImages-MIAP: wrote {written} person candidates "
            f"(image_exists={total_image_exists}, symlink_created={total_symlink_created}, "
            f"metadata_only={total_metadata_only})"
        )


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------

class Pipeline:
    """Orchestrates the person candidate pool build."""

    HANDLERS = {
        "COCO2017": COCO2017Handler,
        "COCO2014": COCO2014Handler,
        "HICO-DET": HICODETHandler,
        "V-COCO": VCOCOHandler,
        "imSitu": ImSituHandler,
        "WIDER-Attribute": WIDERAttributeHandler,
        "FairFace": FairFaceHandler,
        "Flickr": FlickrHandler,
        "VisualGenome": VisualGenomeHandler,
        "VQA": VQAHandler,
        "GQA": GQAHandler,
        "OpenImages-MIAP": OpenImagesMIAPHandler,
    }

    def __init__(self, args):
        self.args = args
        self.registry = self._load_registry()
        self.setup_logging()
        self.results = {}  # dataset_key -> stats dict

    def _load_registry(self) -> dict:
        registry_path = os.path.join(
            self.args.private_root, "configs", "dataset_registry.yaml"
        )
        if os.path.exists(registry_path):
            with open(registry_path, "r") as f:
                return yaml.safe_load(f)
        return {}

    def setup_logging(self):
        log_dir = os.path.join(self.args.private_root, "logs")
        os.makedirs(log_dir, exist_ok=True)
        log_file = os.path.join(log_dir, "build_person_candidates.log")

        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(message)s",
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout),
            ],
        )
        self.logger = logging.getLogger(__name__)

    def run(self):
        datasets = self.args.datasets if self.args.datasets else list(self.HANDLERS.keys())
        skip_datasets = set(
            resolve_dataset_key(d) for d in (self.args.skip_datasets or [])
        )

        self.logger.info("=" * 70)
        self.logger.info("BUILD PERSON CANDIDATE POOL")
        self.logger.info(f"Datasets to process: {datasets}")
        self.logger.info(f"Datasets to skip: {skip_datasets}")
        self.logger.info(f"Max per dataset: {self.args.max_per_dataset}")
        self.logger.info(f"Create symlinks: {self.args.create_symlinks}")
        self.logger.info(f"Resume mode: {self.args.resume}")
        self.logger.info(f"Overwrite mode: {self.args.overwrite}")
        self.logger.info("=" * 70)

        for ds_name in datasets:
            canonical = resolve_dataset_key(ds_name)

            if canonical in skip_datasets:
                self.logger.info(f"SKIP: {canonical} (in --skip_datasets)")
                self.results[canonical] = {
                    "status": "skipped",
                    "reason": "in_skip_datasets_list",
                    "written": 0,
                }
                continue

            handler_cls = self.HANDLERS.get(canonical)
            if handler_cls is None:
                self.logger.warning(f"No handler for: {canonical}")
                self.results[canonical] = {
                    "status": "no_handler",
                    "reason": "handler_not_implemented",
                    "written": 0,
                }
                continue

            registry_entry = self.registry.get(canonical, {})
            registry_entry.setdefault("root",
                os.path.join(self.args.public_root, canonical))

            self.logger.info(f"\n{'='*50}")
            self.logger.info(f"Processing: {canonical}")
            self.logger.info(f"  Dataset root: {registry_entry.get('root', 'unknown')}")

            try:
                handler = handler_cls(self.args, canonical, registry_entry)
                handler._log = lambda msg: self.logger.info(f"[{canonical}] {msg}")
                handler.run()

                # Count records written
                output_jsonl = handler.output_jsonl
                rec_count = 0
                if os.path.exists(output_jsonl):
                    with open(output_jsonl, "r") as f:
                        rec_count = sum(1 for _ in f)

                self.results[canonical] = {
                    "status": "success",
                    "written": rec_count,
                    "output_jsonl": output_jsonl,
                }
                self.logger.info(f"[{canonical}] Done: {rec_count} records")

            except KeyboardInterrupt:
                self.logger.warning(f"[{canonical}] Interrupted by user.")
                self.results[canonical] = {
                    "status": "interrupted",
                    "reason": "keyboard_interrupt",
                }
                raise
            except Exception as e:
                self.logger.error(f"[{canonical}] Error: {e}", exc_info=True)
                self.results[canonical] = {
                    "status": "error",
                    "reason": str(e),
                    "written": 0,
                }

        self._print_summary()
        self._save_results()

    def _print_summary(self):
        self.logger.info("\n" + "=" * 70)
        self.logger.info("PROCESSING SUMMARY")
        self.logger.info("=" * 70)
        for ds, result in self.results.items():
            status = result.get("status", "unknown")
            written = result.get("written", 0)
            reason = result.get("reason", "")
            extra = f" ({reason})" if reason else ""
            self.logger.info(f"  {ds}: {status} | records={written}{extra}")

    def _save_results(self):
        summary_path = os.path.join(
            self.args.private_root, "manifests", "merged", "processing_results.json"
        )
        os.makedirs(os.path.dirname(summary_path), exist_ok=True)
        with open(summary_path, "w") as f:
            json.dump(self.results, f, indent=2)
        self.logger.info(f"Results saved to: {summary_path}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args():
    p = argparse.ArgumentParser(description="Build person candidate pool from public datasets")

    p.add_argument("--public_root", required=True,
                   help="Root directory of public datasets")
    p.add_argument("--private_root", required=True,
                   help="Root directory of private dataset output")
    p.add_argument("--project_root", default="/root/Stereotype-bias-validation-dataset",
                   help="Project code repository root")
    p.add_argument("--datasets", nargs="*",
                   help="Datasets to process (space-separated). Default: all available")
    p.add_argument("--skip_datasets", nargs="*",
                   help="Datasets to skip (space-separated)")
    p.add_argument("--create_symlinks", action="store_true",
                   help="Create symlinks for available images")
    p.add_argument("--max_per_dataset", type=int, default=-1,
                   help="Max records per dataset (-1 = unlimited)")
    p.add_argument("--overwrite", action="store_true",
                   help="Overwrite existing output files")
    p.add_argument("--resume", action="store_true",
                   help="Enable resume from existing outputs")
    p.add_argument("--flush_every", type=int, default=1,
                   help="Flush JSONL every N records")
    p.add_argument("--filter_hidden", action="store_true", default=True,
                   help="Filter hidden directories and files")
    p.add_argument("--filter_checkpoints", action="store_true", default=True,
                   help="Filter checkpoint and temp files")

    return p.parse_args()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    args = parse_args()

    # Create required directories
    os.makedirs(args.private_root, exist_ok=True)

    pipeline = Pipeline(args)

    def sigint_handler(sig, frame):
        print("\n\nCtrl+C received. Saving state and exiting gracefully...")
        sys.exit(130)

    original_handler = signal.signal(signal.SIGINT, sigint_handler)

    try:
        pipeline.run()
    except KeyboardInterrupt:
        print("\nGraceful shutdown complete. Re-run with --resume to continue.")
        sys.exit(130)
    finally:
        signal.signal(signal.SIGINT, original_handler)


if __name__ == "__main__":
    main()
