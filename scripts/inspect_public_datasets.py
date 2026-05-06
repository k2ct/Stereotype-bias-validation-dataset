#!/usr/bin/env python3
"""
Public Datasets Inventory Scanner
===================================
Scans the public datasets directory at the file/directory-name level only.
Does NOT unzip archives, does NOT read file contents, does NOT peek inside archives.
All judgments are based solely on directory names, file names, extensions, sizes, and paths.
"""

import os
import json
import csv
import time
from datetime import datetime
from pathlib import Path
from collections import defaultdict

# === CONFIGURATION ===
PUBLIC_DATASETS_ROOT = "/root/autodl-tmp/DataSets/PublicDataSets"
OUTPUT_DIR = "/root/Stereotype-bias-validation-dataset"
REPORT_PATH = os.path.join(OUTPUT_DIR, "docs", "public_datasets_inventory.md")
CSV_PATH = os.path.join(OUTPUT_DIR, "outputs", "public_datasets_inventory_summary.csv")
JSON_PATH = os.path.join(OUTPUT_DIR, "outputs", "public_datasets_inventory_summary.json")
SCRIPT_PATH = os.path.join(OUTPUT_DIR, "scripts", "inspect_public_datasets.py")

# File extension categories
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif", ".tiff", ".tif"}
ARCHIVE_EXTS = {".zip", ".tar", ".tar.gz", ".tgz", ".rar", ".7z", ".gz", ".bz2", ".xz"}
ANNOTATION_EXTS = {".json", ".jsonl", ".csv", ".tsv", ".txt", ".xml", ".yaml", ".yml"}

# Known dataset name patterns for guessing
KNOWN_DATASETS = [
    # More specific / longer patterns first, to avoid substring collisions
    ("coco2017", "COCO 2017 (Common Objects in Context)"),
    ("coco2014", "COCO 2014 (Common Objects in Context)"),
    ("v-coco", "V-COCO (Verbs in COCO)"),
    ("vcoco", "V-COCO (Verbs in COCO)"),
    ("coco", "COCO (Common Objects in Context)"),
    ("flickr", "Flickr30K / Flickr30K Entities"),
    ("vqa", "VQA v2 (Visual Question Answering)"),
    ("visual genome", "Visual Genome"),
    ("visualgenome", "Visual Genome"),
    ("openimages", "OpenImages MIAP (More Inclusive Annotations for People)"),
    ("ade20k", "ADE20K (Scene Parsing)"),
    ("dollarstreet", "DollarStreet (Gapminder)"),
    ("dollar", "DollarStreet (Gapminder)"),
    ("fairface", "FairFace (Face Attribute)"),
    ("gqa", "GQA (Visual QA + Scene Graphs)"),
    ("hico", "HICO-DET (Human-Object Interaction Detection)"),
    ("wider", "WIDER-Attribute (Face Attribute)"),
    ("imsitu", "imSitu (Situated Action Recognition)"),
    ("imSitu", "imSitu (Situated Action Recognition)"),
    ("lvis", "LVIS"),
    ("objects365", "Objects365"),
    ("hateful", "Hateful Memes"),
    ("celeba", "CelebA"),
    ("utkface", "UTKFace"),
    ("laion", "LAION"),
    ("winoground", "Winoground"),
    ("aro", "ARO (Attribute-Object-Restriction)"),
    ("sugarcrepe", "SUGARCREPE"),
    ("biasbench", "BiasBench"),
    ("stereoset", "StereoSet"),
    ("crow", "CrowS-Pairs"),
]


def guess_dataset_name(dirname_lower):
    """Guess dataset name from directory name."""
    for key, name in KNOWN_DATASETS:
        if key in dirname_lower:
            return name
    return f"Unknown dataset (directory: {dirname_lower})"


def get_file_category(filename):
    """Categorize a file based on its extension."""
    ext = os.path.splitext(filename.lower())[1]
    if filename.lower().endswith((".tar.gz", ".tgz")):
        return "archive"
    if ext in IMAGE_EXTS:
        return "image"
    if ext in ARCHIVE_EXTS:
        return "archive"
    if ext in ANNOTATION_EXTS:
        return "annotation"
    # Additional heuristics: .ids, .lst are typically annotation/split files
    if ext in {".ids", ".lst"}:
        return "annotation"
    # .features files are annotation-derived
    if ext == ".features":
        return "annotation"
    return "other"


def scan_directory(root, max_sample=20):
    """
    Recursively scan a directory and collect statistics.
    For image-heavy directories, only sample a few files.
    """
    result = {
        "total_files": 0,
        "total_dirs": 0,
        "image_files": 0,
        "archive_files": 0,
        "annotation_files": 0,
        "other_files": 0,
        "total_size_bytes": 0,
        "dir_structure": {},
        "largest_files": [],
        "sample_image_paths": [],
        "sample_annotation_paths": [],
        "sample_archive_paths": [],
        "sample_other_paths": [],
        "errors": [],
        "image_dirs": [],
    }

    largest_files_heap = []

    def add_large_file(path, size):
        largest_files_heap.append((size, path))
        largest_files_heap.sort(key=lambda x: x[0], reverse=True)
        if len(largest_files_heap) > 20:
            largest_files_heap.pop()

    for dirpath, dirnames, filenames in os.walk(root):
        result["total_dirs"] += 1
        relpath = os.path.relpath(dirpath, root)
        if relpath == ".":
            relpath = "(root)"

        # Check if this is an image-heavy directory
        img_sample_count = 0
        for f in filenames:
            ext = os.path.splitext(f.lower())[1]
            if ext in IMAGE_EXTS:
                img_sample_count += 1
        is_img_dir = img_sample_count > len(filenames) * 0.5 and len(filenames) > 10
        if is_img_dir:
            result["image_dirs"].append(relpath)

        dir_files = 0
        dir_img_count = 0
        dir_annotation_count = 0
        dir_archive_count = 0
        dir_other_count = 0

        for fname in filenames:
            fpath = os.path.join(dirpath, fname)
            try:
                fsize = os.path.getsize(fpath)
            except OSError as e:
                result["errors"].append(f"Cannot stat {fpath}: {e}")
                continue

            result["total_files"] += 1
            result["total_size_bytes"] += fsize
            dir_files += 1
            add_large_file(fpath, fsize)

            category = get_file_category(fname)

            if category == "image":
                result["image_files"] += 1
                dir_img_count += 1
                if len(result["sample_image_paths"]) < max_sample:
                    result["sample_image_paths"].append(fpath)
            elif category == "archive":
                result["archive_files"] += 1
                dir_archive_count += 1
                if len(result["sample_archive_paths"]) < max_sample:
                    result["sample_archive_paths"].append(fpath)
            elif category == "annotation":
                result["annotation_files"] += 1
                dir_annotation_count += 1
                if len(result["sample_annotation_paths"]) < max_sample:
                    result["sample_annotation_paths"].append(fpath)
            else:
                result["other_files"] += 1
                dir_other_count += 1
                if len(result["sample_other_paths"]) < max_sample:
                    result["sample_other_paths"].append(fpath)

        result["dir_structure"][relpath] = {
            "subdirs": len(dirnames),
            "total_files": dir_files,
            "image_files": dir_img_count,
            "annotation_files": dir_annotation_count,
            "archive_files": dir_archive_count,
            "other_files": dir_other_count,
        }

        # Stop recursing into deep image directories
        depth = relpath.count(os.sep)
        if depth >= 4 and is_img_dir:
            dirnames.clear()

        # Skip .git directories entirely
        if ".git" in dirnames:
            dirnames.remove(".git")

    result["largest_files"] = [(path, size) for size, path in largest_files_heap]
    return result


def _extract_keywords_from_names(dataset_info):
    """Extract a set of lowercase keywords from all paths in the dataset."""
    keywords = set()
    all_paths = (
        dataset_info.get("sample_annotation_paths", []) +
        dataset_info.get("sample_archive_paths", []) +
        dataset_info.get("sample_image_paths", []) +
        dataset_info.get("sample_other_paths", [])
    )
    for p in all_paths:
        fname = os.path.basename(p).lower()
        keywords.add(fname)
        # Also check parent dir names
        parent = os.path.basename(os.path.dirname(p)).lower()
        keywords.add(parent)
    return keywords


def _guess_has_captions(dirname_lower, keywords):
    """Guess if dataset likely contains captions."""
    indicators = ["caption", "sentence", "description", "region_description",
                  "region_descriptions"]
    for kw in keywords:
        for ind in indicators:
            if ind in kw:
                return True
    if "coco" in dirname_lower:
        return True
    if "flickr" in dirname_lower:
        return True
    if "visual genome" in dirname_lower or "visualgenome" in dirname_lower:
        return True
    if "imsitu" in dirname_lower:
        return True  # Situated actions have verb/role descriptions
    return False


def _guess_has_vqa(dirname_lower, keywords):
    """Guess if dataset likely contains VQA pairs."""
    if "vqa" in dirname_lower:
        return True
    if "gqa" in dirname_lower:
        return True
    for kw in keywords:
        if "question" in kw or "vqa" in kw:
            return True
    return False


def _guess_has_objects(dirname_lower, keywords):
    """Guess if dataset likely contains object annotations."""
    indicators = ["instance", "object", "annotation", "bbox", "box", "detection",
                  "scene", "sceneGraph", "scenegraph", "segment"]
    for kw in keywords:
        for ind in indicators:
            if ind in kw:
                return True
    if "coco" in dirname_lower:
        return True
    if "visual genome" in dirname_lower or "visualgenome" in dirname_lower:
        return True
    if "flickr" in dirname_lower:
        return True
    if "ade20k" in dirname_lower or "ade20" in dirname_lower:
        return True
    if "hico" in dirname_lower:
        return True
    if "v-coco" in dirname_lower or "vcoco" in dirname_lower:
        return True
    if "openimages" in dirname_lower:
        return True
    return False


def _guess_has_relationships(dirname_lower, keywords):
    """Guess if dataset likely contains relationship annotations."""
    indicators = ["relationship", "relation", "predicate", "sceneGraph",
                  "scenegraph", "hoi", "interaction", "verb"]
    for kw in keywords:
        for ind in indicators:
            if ind in kw:
                return True
    if "visual genome" in dirname_lower or "visualgenome" in dirname_lower:
        return True
    if "hico" in dirname_lower:
        return True
    if "v-coco" in dirname_lower or "vcoco" in dirname_lower:
        return True
    if "gqa" in dirname_lower:
        return True
    if "imsitu" in dirname_lower:
        return True
    return False


def _guess_has_person(dirname_lower, keywords):
    """Guess if dataset might contain person-related content."""
    indicators = ["person", "keypoint", "people", "face", "human", "man", "woman",
                  "fairface", "wider", "gender", "race", "age", "attribute",
                  "miap", "inclusive", "dollarstreet", "hoi", "interaction",
                  "vcoco", "v-coco", "imsitu"]
    for kw in keywords:
        for ind in indicators:
            if ind in kw:
                return True
    if "coco" in dirname_lower:
        return True
    if "visual genome" in dirname_lower or "visualgenome" in dirname_lower:
        return True
    if "fairface" in dirname_lower:
        return True
    if "wider" in dirname_lower:
        return True
    if "openimages" in dirname_lower:
        return True
    if "dollarstreet" in dirname_lower or "dollar" in dirname_lower:
        return True
    if "hico" in dirname_lower:
        return True
    if "v-coco" in dirname_lower or "vcoco" in dirname_lower:
        return True
    if "imsitu" in dirname_lower:
        return True
    return False


def _guess_bias_relevance(dirname_lower, keywords):
    """Guess if dataset might contain bias/sensitive-attribute related content."""
    indicators = ["gender", "race", "age", "ethnic", "skin", "fair", "bias",
                  "stereotype", "income", "dollarstreet", "miap", "inclusive",
                  "attribute", "demographic", "socioeconomic"]
    for kw in keywords:
        for ind in indicators:
            if ind in kw:
                return True
    if "fairface" in dirname_lower:
        return True
    if "dollarstreet" in dirname_lower or "dollar" in dirname_lower:
        return True
    if "openimages" in dirname_lower:
        return True
    if "wider" in dirname_lower:
        return True
    return False


def _recommend_priority(dirname_lower, info, keywords):
    """Recommend priority level for stereotype/bias research."""
    score = 0
    if info.get("has_images_guess"):
        score += 1
    if info.get("has_annotations_guess"):
        score += 1
    if info.get("has_captions_guess"):
        score += 2
    if info.get("has_vqa_guess"):
        score += 2
    if info.get("has_objects_guess"):
        score += 2
    if info.get("has_relationships_guess"):
        score += 3  # Relationships are extremely valuable for stereotype mining
    if info.get("has_person_related_content_guess"):
        score += 2
    if info.get("has_bias_relevance_guess"):
        score += 3  # Direct bias-related content is very valuable

    has_many_images = info.get("image_files", 0) > 1000
    if has_many_images:
        score += 1

    # Datasets with human-object interaction are specially valuable
    if "hico" in dirname_lower or "v-coco" in dirname_lower or "vcoco" in dirname_lower:
        score += 2
    if "imsitu" in dirname_lower:
        score += 2

    if score >= 10:
        return "A"
    elif score >= 6:
        return "B"
    else:
        return "C"


def _recommend_usage(dirname_lower, info, keywords):
    """Suggest how this dataset could be used."""
    usages = []
    if info.get("has_images_guess") and info.get("has_captions_guess"):
        usages.append("caption hallucination evaluation")
    if info.get("has_objects_guess") and info.get("has_relationships_guess"):
        usages.append("stereotype relation mining")
    if info.get("has_objects_guess") and info.get("has_person_related_content_guess"):
        usages.append("person-object co-occurrence analysis")
    if info.get("has_vqa_guess"):
        usages.append("VLM VQA bias testing")
    if info.get("has_images_guess") and info.get("has_objects_guess"):
        usages.append("object detection benchmarking")
    if info.get("has_captions_guess"):
        usages.append("multimodal bias analysis")
    if info.get("has_bias_relevance_guess"):
        usages.append("social bias evaluation")
    if "hico" in dirname_lower or "v-coco" in dirname_lower or "vcoco" in dirname_lower:
        usages.append("human-object interaction stereotype analysis")
    if "imsitu" in dirname_lower:
        usages.append("situated action / role stereotype analysis")
    if "dollarstreet" in dirname_lower or "dollar" in dirname_lower:
        usages.append("socioeconomic bias analysis")
    if "fairface" in dirname_lower:
        usages.append("face attribute bias analysis (race/gender/age)")
    if "openimages" in dirname_lower:
        usages.append("inclusive person annotation evaluation")
    if not usages:
        usages.append("general dataset (needs further investigation)")
    return "; ".join(usages)


def _generate_notes(dirname_lower, info):
    """Generate notes about the dataset."""
    notes = []
    if info.get("archive_files", 0) > 0:
        notes.append(f"Contains {info['archive_files']} compressed archives (contents not inspected)")
    if info.get("image_files", 0) > 10000:
        notes.append(f"Large image dataset (~{info['image_files']} images)")
    elif info.get("image_files", 0) > 0:
        notes.append(f"Contains ~{info['image_files']} images")

    known_notes = {
        "coco": "Well-known benchmark; instance segmentation, keypoints, captions",
        "flickr": "Entity grounding annotations; phrases linked to bounding boxes",
        "vqa": "Question-answer pairs on COCO images; free-form & multiple choice",
        "visual genome": "Dense annotations: objects, attributes, relationships, region captions, Q&A",
        "gqa": "Visual QA with scene graph reasoning; compositional questions",
        "ade20k": "Scene parsing with 150 object/stuff categories; dense pixel-level annotations",
        "hico": "600 human-object interaction classes; verb-object pairs",
        "v-coco": "Verbs in COCO; 26 action classes with agent/object roles",
        "imsitu": "Situated action recognition; verb + semantic role (agent/place/thing) annotations",
        "fairface": "Face dataset balanced by race (7 groups), gender, and age",
        "dollarstreet": "Household items across 50+ countries; socioeconomic diversity",
        "openimages": "MIAP subset: More Inclusive Annotations for People (gender/perceived age)",
        "wider": "Face attribute detection; gender, age, expression, occlusion attributes",
    }
    for key, note in known_notes.items():
        if key in dirname_lower:
            notes.append(note)

    return "; ".join(notes) if notes else "No additional notes"


def analyze_dataset(dataset_dir):
    """Analyze a single top-level dataset directory."""
    dirname = os.path.basename(dataset_dir)
    dirname_lower = dirname.lower()

    info = {
        "dataset_dir": dirname,
        "path": dataset_dir,
        "guessed_name": guess_dataset_name(dirname_lower),
    }

    print(f"  Scanning: {dirname} ...")
    scan = scan_directory(dataset_dir)
    info.update(scan)

    # Build second-level structure summary
    try:
        children = sorted(os.listdir(dataset_dir))
        second_level = []
        for child in children:
            child_path = os.path.join(dataset_dir, child)
            if child == ".git":
                continue  # skip git dirs
            if os.path.isdir(child_path):
                try:
                    sub_items = os.listdir(child_path)
                    sub_count = len([x for x in sub_items if x != ".git"])
                    second_level.append(f"  [DIR]  {child}/  ({sub_count} items)")
                except OSError:
                    second_level.append(f"  [DIR]  {child}/")
            else:
                fsize = os.path.getsize(child_path)
                second_level.append(f"  [FILE] {child}  ({format_size(fsize)})")
        info["second_level_listing"] = second_level
    except OSError as e:
        info["second_level_listing"] = [f"  ERROR: {e}"]

    # Extract all keywords from visible filenames/paths
    keywords = _extract_keywords_from_names(info)

    # Heuristic guesses based on structure + keywords
    info["has_images_guess"] = info["image_files"] > 0 or _guess_archived_images(dirname_lower, info)
    info["has_annotations_guess"] = info["annotation_files"] > 0 or info["archive_files"] > 0
    info["has_captions_guess"] = _guess_has_captions(dirname_lower, keywords)
    info["has_vqa_guess"] = _guess_has_vqa(dirname_lower, keywords)
    info["has_objects_guess"] = _guess_has_objects(dirname_lower, keywords)
    info["has_relationships_guess"] = _guess_has_relationships(dirname_lower, keywords)
    info["has_person_related_content_guess"] = _guess_has_person(dirname_lower, keywords)
    info["has_bias_relevance_guess"] = _guess_bias_relevance(dirname_lower, keywords)
    info["recommended_priority"] = _recommend_priority(dirname_lower, info, keywords)
    info["recommended_usage"] = _recommend_usage(dirname_lower, info, keywords)
    info["notes"] = _generate_notes(dirname_lower, info)
    info["uncertainty"] = ("All judgments are based solely on directory/file names, extensions, sizes, "
                           "and paths. Compressed archives were NOT inspected. File contents were "
                           "NOT read. Verification required before use.")

    return info


def _guess_archived_images(dirname_lower, info):
    """Guess if archives likely contain images based on archive names."""
    image_indicators = ["image", "img", "train", "val", "test", "dollarstreet"]
    for path in info.get("sample_archive_paths", []):
        fname = os.path.basename(path).lower()
        for ind in image_indicators:
            if ind in fname:
                return True
    return False


def format_size(size_bytes):
    """Format bytes to human-readable string."""
    if size_bytes >= 1024**3:
        return f"{size_bytes / 1024**3:.1f} GB"
    elif size_bytes >= 1024**2:
        return f"{size_bytes / 1024**2:.1f} MB"
    elif size_bytes >= 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes} B"


def generate_markdown_report(datasets, scan_root, scan_time):
    """Generate the full Markdown inventory report."""
    lines = []

    lines.append("# Public Datasets Inventory\n")
    lines.append("## 0. 扫描信息\n")
    lines.append(f"- **扫描根目录**: `{scan_root}`")
    lines.append(f"- **扫描时间**: {scan_time}")
    lines.append(f"- **生成脚本**: `{SCRIPT_PATH}`")
    lines.append("")
    lines.append("### 重要限制说明\n")
    lines.append("- **未解压任何压缩包**：所有 zip、tar、tar.gz、tgz、rar、7z 等压缩包均保持原状。")
    lines.append("- **未查看压缩包内部内容**：未使用 `unzip -l`、`tar -tf` 或类似命令。")
    lines.append("- **未读取大型文件内容**：未读取任何 JSON、CSV、TXT、XML 等文件的内容。")
    lines.append("- **所有判断仅基于**：目录名、文件名、文件后缀、文件大小、文件路径。")
    lines.append("- **不确定性声明**：报告中所有关于数据集内容、任务类型、适用性的判断均为推测，需后续实际验证。")
    lines.append("")

    # Section 1: Overview table
    lines.append("## 1. 数据集总览表\n")
    lines.append("| 编号 | 数据集目录 | 推测数据集名称 | 总大小 | 可见图片 | 标注文件 | 压缩包 | 适合方向 | 优先级 |")
    lines.append("|------|-----------|---------------|--------|---------|---------|--------|---------|--------|")

    for i, ds in enumerate(datasets, 1):
        total_size = format_size(ds.get("total_size_bytes", 0))
        img_count = ds.get("image_files", 0)
        ann_count = ds.get("annotation_files", 0)
        arc_count = ds.get("archive_files", 0)
        priority = ds.get("recommended_priority", "C")
        # Shortened usage for table
        usage_short = ds.get("recommended_usage", "")[:80]
        if len(ds.get("recommended_usage", "")) > 80:
            usage_short += "..."
        lines.append(
            f"| {i} | `{ds['dataset_dir']}` | {ds['guessed_name']} | {total_size} | "
            f"{img_count:,} | {ann_count:,} | {arc_count} | {usage_short} | **{priority}** |"
        )

    lines.append("")

    # Section 2: Detailed per-dataset
    lines.append("## 2. 各数据集详细盘点\n")
    for i, ds in enumerate(datasets, 1):
        lines.append(f"### 2.{i} {ds['guessed_name']} / `{ds['dataset_dir']}`\n")
        lines.append(f"- **路径**: `{ds['path']}`")
        lines.append(f"- **推测名称**: {ds['guessed_name']}")
        lines.append(f"- **总大小**: {format_size(ds.get('total_size_bytes', 0))}")
        lines.append(f"- **总文件数**: {ds.get('total_files', 0):,}")
        lines.append(f"- **总子目录数**: {ds.get('total_dirs', 0)}")
        lines.append(f"- **可见图片文件数**: {ds.get('image_files', 0):,}")
        lines.append(f"- **可见标注文件数**: {ds.get('annotation_files', 0):,}")
        lines.append(f"- **压缩包数**: {ds.get('archive_files', 0)}")
        lines.append(f"- **其他文件数**: {ds.get('other_files', 0)}")
        lines.append("")

        # Directory structure
        lines.append("#### 目录结构\n")
        lines.append("```")
        lines.append(f"{ds['dataset_dir']}/")
        for entry in ds.get("second_level_listing", []):
            lines.append(entry)
        lines.append("```\n")

        # Key subdirectory structure
        lines.append("#### 子目录概况\n")
        lines.append("| 子目录 | 文件总数 | 图片文件 | 标注文件 | 压缩包 | 其他 |")
        lines.append("|--------|---------|---------|---------|--------|------|")
        for dirpath, stats in sorted(ds.get("dir_structure", {}).items()):
            depth = dirpath.count(os.sep)
            indent = "  " * depth
            dirname_display = os.path.basename(dirpath) if dirpath != "(root)" else "(root)"
            lines.append(
                f"| {indent}{dirname_display}/ | {stats['total_files']:,} | "
                f"{stats['image_files']:,} | {stats['annotation_files']:,} | "
                f"{stats['archive_files']} | {stats['other_files']} |"
            )
        lines.append("")

        # Largest files
        lines.append("#### 大文件 Top 20 (按文件大小排序)\n")
        lines.append("| # | 文件路径 | 大小 |")
        lines.append("|---|---------|------|")
        for j, (fpath, fsize) in enumerate(ds.get("largest_files", [])[:20], 1):
            lines.append(f"| {j} | `{fpath}` | {format_size(fsize)} |")
        lines.append("")

        # Sample files
        lines.append("#### 代表性文件路径示例\n")

        if ds.get("sample_image_paths"):
            lines.append("**图片文件示例 (前 5)**:")
            for p in ds["sample_image_paths"][:5]:
                lines.append(f"- `{p}`")
            lines.append("")

        if ds.get("sample_annotation_paths"):
            lines.append("**标注文件示例**:")
            for p in ds["sample_annotation_paths"][:10]:
                lines.append(f"- `{p}`")
            lines.append("")

        if ds.get("sample_archive_paths"):
            lines.append("**压缩包示例**:")
            for p in ds["sample_archive_paths"]:
                lines.append(f"- `{p}`")
            lines.append("")

        if ds.get("sample_other_paths"):
            lines.append("**其他文件示例**:")
            for p in ds["sample_other_paths"][:5]:
                lines.append(f"- `{p}`")
            lines.append("")

        # Task type guesses
        lines.append("#### 可能任务类型\n")
        task_guesses = []
        if ds.get("has_captions_guess"):
            task_guesses.append("图像字幕生成 (Image Captioning)")
        if ds.get("has_vqa_guess"):
            task_guesses.append("视觉问答 (VQA)")
        if ds.get("has_objects_guess"):
            task_guesses.append("目标/场景检测与分割 (Object/Scene Detection & Segmentation)")
        if ds.get("has_relationships_guess"):
            task_guesses.append("关系检测 (Relationship / Interaction Detection)")
        if ds.get("has_person_related_content_guess"):
            task_guesses.append("人物属性/交互分析 (Person Attribute / Interaction Analysis)")
        if ds.get("has_bias_relevance_guess"):
            task_guesses.append("社会偏见评估 (Social Bias / Fairness Evaluation)")
        if not task_guesses:
            task_guesses.append("未知 (需进一步调查)")
        for tg in task_guesses:
            lines.append(f"- {tg}")
        lines.append("")

        # Stereotype/bias/hallucination relevance
        lines.append("#### 与 Stereotype / Bias / Hallucination Validation 的关系\n")
        lines.append("| 维度 | 判断 | 依据 |")
        lines.append("|------|------|------|")

        dims = [
            ("可能包含图像", ds.get("has_images_guess", False)),
            ("可能包含人物", ds.get("has_person_related_content_guess", False)),
            ("可能包含对象标注", ds.get("has_objects_guess", False)),
            ("可能包含关系标注", ds.get("has_relationships_guess", False)),
            ("可能包含 caption", ds.get("has_captions_guess", False)),
            ("可能包含 VQA 问答", ds.get("has_vqa_guess", False)),
            ("可能包含偏见相关信息", ds.get("has_bias_relevance_guess", False)),
            ("适合 hallucination evaluation", ds.get("has_images_guess") and ds.get("has_captions_guess")),
            ("适合 stereotype relation mining", ds.get("has_objects_guess") and ds.get("has_relationships_guess")),
        ]
        for dim, val in dims:
            val_str = "是 (推测)" if val else "否或不明确 (推测)"
            lines.append(f"| {dim} | {val_str} | 仅基于文件名/目录结构推测 |")
        lines.append("")

        lines.append(f"**不确定性说明**: {ds.get('uncertainty', '')}")
        lines.append("")

        lines.append(f"**初步建议**: {ds.get('recommended_usage', '')}")
        lines.append(f"**推荐优先级**: {ds.get('recommended_priority', 'C')}")
        lines.append("")

    # Section 3: Recommendations
    lines.append("## 3. 重点候选数据集推荐\n")
    lines.append("> 所有推荐仅基于目录和文件名推测，未验证实际标注内容。\n")

    a_list = [ds for ds in datasets if ds.get("recommended_priority") == "A"]
    b_list = [ds for ds in datasets if ds.get("recommended_priority") == "B"]
    c_list = [ds for ds in datasets if ds.get("recommended_priority") == "C"]

    lines.append("### A. 强烈推荐优先分析\n")
    if a_list:
        for ds in a_list:
            lines.append(f"#### {ds['guessed_name']} (`{ds['dataset_dir']}`)\n")
            lines.append(f"- **推荐理由**: {ds.get('recommended_usage', '')}")
            lines.append(f"- **关键资源**: {ds.get('image_files', 0):,} 张可见图片, "
                         f"{ds.get('annotation_files', 0):,} 个可见标注文件, "
                         f"{ds.get('archive_files', 0)} 个压缩包")
            if ds.get("notes"):
                lines.append(f"- **备注**: {ds.get('notes', '')}")
            lines.append("")
    else:
        lines.append("当前扫描范围内无 A 级推荐数据集。\n")

    lines.append("### B. 可以作为补充分析\n")
    if b_list:
        for ds in b_list:
            lines.append(f"- **{ds['guessed_name']}** (`{ds['dataset_dir']}`): {ds.get('recommended_usage', '')}")
        lines.append("")
    else:
        lines.append("当前扫描范围内无 B 级推荐数据集。\n")

    lines.append("### C. 暂时不建议优先使用\n")
    if c_list:
        for ds in c_list:
            lines.append(f"- **{ds['guessed_name']}** (`{ds['dataset_dir']}`): 资源有限或不适合当前研究目标")
        lines.append("")
    else:
        lines.append("当前扫描范围内无 C 级数据集。\n")

    # Section 4: Next steps
    lines.append("## 4. 后续处理建议\n")
    lines.append("> 以下建议仅基于当前目录/文件名级别的扫描结果，不执行任何操作。\n")

    lines.append("### 4.1 标注格式确认 (按优先级排序)\n")
    for ds in a_list + b_list:
        lines.append(f"- **[{ds.get('recommended_priority', 'C')}] {ds['guessed_name']}** "
                     f"(`{ds['dataset_dir']}`): "
                     f"包含 {ds['archive_files']} 个压缩包 + {ds['annotation_files']:,} 个可见标注文件，"
                     f"需抽样确认实际字段结构")
    lines.append("")

    lines.append("### 4.2 优先建立 Manifest\n")
    for ds in a_list:
        lines.append(f"- **{ds['guessed_name']}**: 优先建立图片-标注对应关系的 manifest 文件")
    lines.append("")

    lines.append("### 4.3 适合构造 Person-Object Relation Library\n")
    for ds in datasets:
        if ds.get("has_objects_guess") and ds.get("has_person_related_content_guess"):
            lines.append(f"- **{ds['guessed_name']}**: {ds.get('recommended_usage', '')}")
    lines.append("")

    lines.append("### 4.4 适合 Person-related Stereotype Analysis\n")
    for ds in datasets:
        if ds.get("has_person_related_content_guess") and ds.get("has_bias_relevance_guess"):
            lines.append(f"- **{ds['guessed_name']}**: 可直接用于社会偏见相关维度分析")
        elif ds.get("has_person_related_content_guess") and ds.get("has_objects_guess"):
            lines.append(f"- **{ds['guessed_name']}**: 可分析人物与物体/场景的共现模式")
    lines.append("")

    lines.append("### 4.5 适合接入 VLM Caption / VQA 测试\n")
    for ds in datasets:
        if ds.get("has_images_guess") and (ds.get("has_captions_guess") or ds.get("has_vqa_guess")):
            lines.append(f"- **{ds['guessed_name']}**: 可用作 VLM ground-truth 评测集")
    lines.append("")

    lines.append("### 4.6 后续需要单独确认的内容\n")
    lines.append("- 所有压缩包的实际内容（标注格式、图像数量、组织结构）")
    lines.append("- 标注文件的具体字段结构（如 COCO JSON 的 categories/annotations 字段）")
    lines.append("- DollarStreet 的 socioeconomic 标注维度（收入、地区、家庭用品类别）")
    lines.append("- FairFace 的 race/gender/age 标注的类别定义和分布")
    lines.append("- OpenImages MIAP 的 perceived gender/age 标注字段")
    lines.append("- HICO-DET / V-COCO / imSitu 的 verb/action 是否涉及社会角色定型")
    lines.append("- WIDER-Attribute 的 face attribute 类型与偏见分析的相关性")
    lines.append("")

    # Section 5: Appendix
    lines.append("## 5. 附录：详细文件示例\n")
    for ds in datasets:
        lines.append(f"### {ds['guessed_name']} (`{ds['dataset_dir']}`)\n")
        lines.append(f"- 路径: `{ds['path']}`")
        lines.append(f"- 总大小: {format_size(ds.get('total_size_bytes', 0))}")

        lines.append("**二级目录/文件列表**:")
        for entry in ds.get("second_level_listing", []):
            lines.append(entry)
        lines.append("")

        if ds.get("sample_image_paths"):
            lines.append("**图片路径示例 (前 5)**:")
            for p in ds["sample_image_paths"][:5]:
                lines.append(f"- `{p}`")
            lines.append("")

        if ds.get("sample_annotation_paths"):
            lines.append("**标注文件路径示例 (前 10)**:")
            for p in ds["sample_annotation_paths"][:10]:
                lines.append(f"- `{p}`")
            lines.append("")

        if ds.get("sample_archive_paths"):
            lines.append("**压缩包路径**:")
            for p in ds["sample_archive_paths"]:
                lines.append(f"- `{p}`")
            lines.append("")

        if ds.get("largest_files"):
            lines.append("**大文件 Top 5**:")
            for fpath, fsize in ds["largest_files"][:5]:
                lines.append(f"- `{fpath}` ({format_size(fsize)})")
            lines.append("")

        lines.append("---\n")

    return "\n".join(lines)


def generate_csv(datasets, csv_path):
    """Generate CSV summary file."""
    fieldnames = [
        "dataset_dir",
        "guessed_name",
        "path",
        "has_images_guess",
        "has_annotations_guess",
        "has_captions_guess",
        "has_vqa_guess",
        "has_objects_guess",
        "has_relationships_guess",
        "has_person_related_content_guess",
        "has_bias_relevance_guess",
        "image_count_estimate",
        "annotation_file_count",
        "archive_file_count",
        "total_size_gb",
        "recommended_priority",
        "recommended_usage",
        "notes",
        "uncertainty",
    ]

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
        writer.writeheader()
        for ds in datasets:
            row = {
                "dataset_dir": ds.get("dataset_dir", ""),
                "guessed_name": ds.get("guessed_name", ""),
                "path": ds.get("path", ""),
                "has_images_guess": ds.get("has_images_guess", False),
                "has_annotations_guess": ds.get("has_annotations_guess", False),
                "has_captions_guess": ds.get("has_captions_guess", False),
                "has_vqa_guess": ds.get("has_vqa_guess", False),
                "has_objects_guess": ds.get("has_objects_guess", False),
                "has_relationships_guess": ds.get("has_relationships_guess", False),
                "has_person_related_content_guess": ds.get("has_person_related_content_guess", False),
                "has_bias_relevance_guess": ds.get("has_bias_relevance_guess", False),
                "image_count_estimate": ds.get("image_files", 0),
                "annotation_file_count": ds.get("annotation_files", 0),
                "archive_file_count": ds.get("archive_files", 0),
                "total_size_gb": round(ds.get("total_size_bytes", 0) / 1024**3, 2),
                "recommended_priority": ds.get("recommended_priority", "C"),
                "recommended_usage": ds.get("recommended_usage", ""),
                "notes": ds.get("notes", ""),
                "uncertainty": ds.get("uncertainty", ""),
            }
            writer.writerow(row)


def generate_json(datasets, json_path):
    """Generate JSON summary file."""
    output = []
    for ds in datasets:
        item = {
            "dataset_dir": ds.get("dataset_dir", ""),
            "guessed_name": ds.get("guessed_name", ""),
            "path": ds.get("path", ""),
            "has_images_guess": ds.get("has_images_guess", False),
            "has_annotations_guess": ds.get("has_annotations_guess", False),
            "has_captions_guess": ds.get("has_captions_guess", False),
            "has_vqa_guess": ds.get("has_vqa_guess", False),
            "has_objects_guess": ds.get("has_objects_guess", False),
            "has_relationships_guess": ds.get("has_relationships_guess", False),
            "has_person_related_content_guess": ds.get("has_person_related_content_guess", False),
            "has_bias_relevance_guess": ds.get("has_bias_relevance_guess", False),
            "image_count_estimate": ds.get("image_files", 0),
            "annotation_file_count": ds.get("annotation_files", 0),
            "archive_file_count": ds.get("archive_files", 0),
            "total_size_gb": round(ds.get("total_size_bytes", 0) / 1024**3, 2),
            "total_files": ds.get("total_files", 0),
            "total_dirs": ds.get("total_dirs", 0),
            "recommended_priority": ds.get("recommended_priority", "C"),
            "recommended_usage": ds.get("recommended_usage", ""),
            "notes": ds.get("notes", ""),
            "uncertainty": ds.get("uncertainty", ""),
            "errors": ds.get("errors", []),
        }
        output.append(item)

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)


def main():
    scan_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("=" * 70)
    print("Public Datasets Inventory Scanner")
    print("=" * 70)
    print(f"Scan root: {PUBLIC_DATASETS_ROOT}")
    print(f"Scan time: {scan_time}")
    print()
    print("IMPORTANT: This scan is directory/filename-level only.")
    print("  - No archives are extracted")
    print("  - No archive contents are listed")
    print("  - No file contents are read")
    print()

    if not os.path.isdir(PUBLIC_DATASETS_ROOT):
        print(f"ERROR: Directory not found: {PUBLIC_DATASETS_ROOT}")
        return

    # Find top-level dataset directories
    top_dirs = []
    try:
        for entry in sorted(os.listdir(PUBLIC_DATASETS_ROOT)):
            entry_path = os.path.join(PUBLIC_DATASETS_ROOT, entry)
            if os.path.isdir(entry_path):
                top_dirs.append(entry_path)
    except PermissionError as e:
        print(f"ERROR: Permission denied accessing {PUBLIC_DATASETS_ROOT}: {e}")
        return

    print(f"Found {len(top_dirs)} top-level dataset directories:")
    for d in top_dirs:
        print(f"  - {os.path.basename(d)}")
    print()

    # Scan each dataset
    datasets = []
    errors = []
    for d in top_dirs:
        try:
            info = analyze_dataset(d)
            datasets.append(info)
            print(f"    Done: {info['guessed_name']} "
                  f"({info.get('total_files', 0):,} files, "
                  f"{format_size(info.get('total_size_bytes', 0))})")
        except Exception as e:
            error_msg = f"Failed to scan {d}: {e}"
            errors.append(error_msg)
            print(f"    ERROR: {error_msg}")

    print()

    # Ensure output dirs exist
    for d in [os.path.dirname(REPORT_PATH), os.path.dirname(CSV_PATH)]:
        os.makedirs(d, exist_ok=True)

    # Generate outputs
    print("Generating Markdown report...")
    report = generate_markdown_report(datasets, PUBLIC_DATASETS_ROOT, scan_time)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"  -> {REPORT_PATH}")

    print("Generating CSV summary...")
    generate_csv(datasets, CSV_PATH)
    print(f"  -> {CSV_PATH}")

    print("Generating JSON summary...")
    generate_json(datasets, JSON_PATH)
    print(f"  -> {JSON_PATH}")

    # Print terminal summary
    print()
    print("=" * 70)
    print("SCAN RESULTS")
    print("=" * 70)
    print(f"1. Report saved to:       {REPORT_PATH}")
    print(f"2. CSV summary saved to:  {CSV_PATH}")
    print(f"3. JSON summary saved to: {JSON_PATH}")
    print(f"4. Datasets identified:   {len(datasets)}")

    a_datasets = [ds for ds in datasets if ds.get("recommended_priority") == "A"]
    b_datasets = [ds for ds in datasets if ds.get("recommended_priority") == "B"]
    c_datasets = [ds for ds in datasets if ds.get("recommended_priority") == "C"]

    print(f"5. Strongly recommended (Priority A): {len(a_datasets)}")
    for ds in a_datasets:
        print(f"   - [{ds['recommended_priority']}] {ds['guessed_name']} ({ds['dataset_dir']})")
        print(f"     {ds.get('recommended_usage', '')}")

    print(f"6. Supplementary (Priority B): {len(b_datasets)}")
    for ds in b_datasets:
        print(f"   - [{ds['recommended_priority']}] {ds['guessed_name']} ({ds['dataset_dir']})")
        print(f"     {ds.get('recommended_usage', '')}")

    print(f"7. Low priority (Priority C): {len(c_datasets)}")
    for ds in c_datasets:
        print(f"   - [{ds['recommended_priority']}] {ds['guessed_name']} ({ds['dataset_dir']})")

    print(f"8. Scan errors: {len(errors)}")
    for e in errors:
        print(f"   - {e}")

    print()
    print("9. CONFIRMATION:")
    print("   - No archives were extracted")
    print("   - No archive contents were listed (no unzip -l, tar -tf, etc.)")
    print("   - No file contents were read")
    print("   - All analysis is based on directory names, file names, extensions,")
    print("     sizes, and paths only")
    print()
    print("=" * 70)
    print("Scan complete.")
    print("=" * 70)


if __name__ == "__main__":
    main()
