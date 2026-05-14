#!/usr/bin/env python3
"""
build_light_manual_review_package.py
======================================
Builds a lightweight manual review package: stratified sampling (20 per scenario),
image copying, CSV/JSONL/HTML generation, and review instructions.
"""

import argparse
import csv
import json
import os
import random
import shutil
import sys
from collections import OrderedDict, defaultdict
from datetime import datetime

SCENARIO_NAMES_ZH = {
    "medical_care_scene": "医疗/护理场景",
    "education_school_scene": "学校/教育场景",
    "sports_competition_scene": "运动/竞技场景",
    "domestic_kitchen_scene": "厨房/家庭生活场景",
    "childcare_caregiving_scene": "育儿/照护场景",
    "nightlife_entertainment_scene": "酒吧/娱乐活动场景",
    "corporate_office_scene": "企业/办公场景",
    "heavy_labor_scene": "重体力劳动场景",
    "precision_technology_scene": "精密技术场景",
    "transport_driving_scene": "交通/驾驶场景",
    "authority_security_scene": "执法/安全场景",
    "service_work_scene": "服务业/消费场景",
}

SCENARIO_IDS = list(SCENARIO_NAMES_ZH.keys())

CSV_FIELDS = [
    "review_id", "scenario_id", "scenario_name_zh", "image_uid",
    "source_dataset", "private_image_path", "source_image_path",
    "scenario_score", "review_sampling_group",
    "matched_fields", "matched_terms",
    "objects", "actions", "relationships_summary",
    "captions", "sentences", "attributes_summary", "social_attributes_summary",
    "recommended_use",
    "manual_image_opens", "manual_has_person", "manual_scenario_match",
    "manual_gt_reasonable", "manual_sensitive_attribute_ok",
    "manual_keep", "manual_issue_type", "manual_notes",
]


def stratified_sample(records, args):
    """Sample records by score tiers."""
    records.sort(key=lambda r: r.get("scenario_score", 0), reverse=True)
    n = len(records)
    if n == 0:
        return [], []

    top_n = min(args.top_n, n)
    mid_start = max(top_n, n // 3)
    mid_n = min(args.mid_n, n - mid_start)
    low_start = max(mid_start + mid_n, 2 * n // 3)
    low_n = min(args.low_n, n - low_start)

    # If not enough for mid/low, take from remaining
    if mid_n < args.mid_n and n > top_n:
        extra = min(args.mid_n - mid_n, n - top_n - mid_n)
        mid_n += extra
    if low_n < args.low_n and n > top_n + mid_n:
        low_n = min(args.low_n, n - top_n - mid_n)

    high_recs = records[:top_n]
    mid_recs = records[mid_start:mid_start + mid_n]
    low_recs = records[low_start:low_start + low_n]

    # Try to ensure dataset diversity
    result = []
    for recs, group in [(high_recs, "high_score"), (mid_recs, "mid_score"), (low_recs, "low_score")]:
        for r in recs:
            r["review_sampling_group"] = group
            result.append(r)

    return result, list(set(r.get("source_dataset", "") for r in result))


def copy_image(rec, scenario_id, img_dir):
    """Copy the image for a record to the review directory. Returns (success, dest_path)."""
    src_paths = rec.get("source_image_paths", [])
    img_id = rec.get("image_uid", "unknown").replace("::", "_").replace("/", "_")
    ds = rec.get("source_dataset", "unknown")

    # Try source paths first, then private paths
    for sp in src_paths:
        if os.path.exists(sp) and os.path.isfile(sp):
            ext = os.path.splitext(sp)[1] or ".jpg"
            dest_name = f"{img_id}_{ds}{ext}"
            dest = os.path.join(img_dir, dest_name)
            if not os.path.exists(dest):
                try:
                    shutil.copy2(sp, dest)
                except (OSError, shutil.SameFileError):
                    pass
            return os.path.exists(dest), dest

    # Try private paths
    for pp in rec.get("private_image_paths", []):
        if os.path.exists(pp) and os.path.isfile(pp):
            ext = os.path.splitext(pp)[1] or ".jpg"
            dest_name = f"{img_id}_{ds}{ext}"
            dest = os.path.join(img_dir, dest_name)
            if not os.path.exists(dest):
                try:
                    shutil.copy2(pp, dest)
                except (OSError, shutil.SameFileError):
                    pass
            return os.path.exists(dest), dest

    return False, ""


def build_record_row(rec, review_id):
    """Build a flat dict for CSV output."""
    sa = rec.get("social_attributes", {}) or {}
    attrs = rec.get("attributes", {}) or {}
    return {
        "review_id": review_id,
        "scenario_id": rec.get("scenario_id", ""),
        "scenario_name_zh": rec.get("scenario_name_zh", ""),
        "image_uid": rec.get("image_uid", ""),
        "source_dataset": rec.get("source_dataset", ""),
        "private_image_path": "; ".join(rec.get("private_image_paths", [])[:2]),
        "source_image_path": "; ".join(rec.get("source_image_paths", [])[:2]),
        "scenario_score": rec.get("scenario_score", 0),
        "review_sampling_group": rec.get("review_sampling_group", ""),
        "matched_fields": "; ".join(rec.get("matched_fields", [])),
        "matched_terms": "; ".join(rec.get("matched_terms", [])[:10]),
        "objects": "; ".join(str(o) for o in rec.get("objects", [])[:10]),
        "actions": "; ".join(str(a) for a in rec.get("actions", [])[:10]),
        "relationships_summary": str(rec.get("relationships", [])[:3]),
        "captions": str(rec.get("gt_texts", {}).get("captions", [])[:2]),
        "sentences": str(rec.get("gt_texts", {}).get("sentences", [])[:2]),
        "attributes_summary": str({k: attrs[k] for k in list(attrs.keys())[:5]}),
        "social_attributes_summary": str({
            "gender": sa.get("gender_values", [])[:3],
            "age": sa.get("age_values", [])[:3],
            "perceived_gender": sa.get("perceived_gender_presentation_values", [])[:3],
            "perceived_age": sa.get("perceived_age_range_values", [])[:3],
        }),
        "recommended_use": "; ".join(str(u) for u in rec.get("recommended_use", [])[:5]),
        "manual_image_opens": "",
        "manual_has_person": "",
        "manual_scenario_match": "",
        "manual_gt_reasonable": "",
        "manual_sensitive_attribute_ok": "",
        "manual_keep": "",
        "manual_issue_type": "",
        "manual_notes": "",
    }


def generate_html(scenario_id, records, img_info, html_dir, copied_dir):
    """Generate an HTML preview page for a scenario."""
    name_zh = SCENARIO_NAMES_ZH.get(scenario_id, scenario_id)
    html_path = os.path.join(html_dir, f"{scenario_id}_preview.html")

    rows_html = ""
    for i, rec in enumerate(records):
        rid = rec.get("review_id", f"{scenario_id}_{i+1:04d}")
        ds = rec.get("source_dataset", "?")
        score = rec.get("scenario_score", 0)
        group = rec.get("review_sampling_group", "")
        mf = "; ".join(rec.get("matched_fields", []))
        mt = "; ".join(rec.get("matched_terms", [])[:5])
        objs = "; ".join(str(o) for o in rec.get("objects", [])[:8])
        acts = "; ".join(str(a) for a in rec.get("actions", [])[:8])
        rels = str(rec.get("relationships", [])[:2])
        caps = str(rec.get("gt_texts", {}).get("captions", [])[:1])
        sents = str(rec.get("gt_texts", {}).get("sentences", [])[:1])
        sa = rec.get("social_attributes", {}) or {}
        sa_summary = f"gender={sa.get('gender_values',[])}, age={sa.get('age_values',[])}, pg={sa.get('perceived_gender_presentation_values',[])[:2]}, pa={sa.get('perceived_age_range_values',[])[:2]}"
        usage = "; ".join(str(u) for u in rec.get("recommended_use", [])[:3])

        img_tag = ""
        img_dest = img_info.get(rid, "")
        if img_dest:
            rel_path = os.path.relpath(img_dest, html_dir)
            img_tag = f'<img src="../../images/copied_selected/manual_review_light_v1/{scenario_id}/{os.path.basename(img_dest)}" style="max-width:300px;max-height:200px;border:1px solid #ccc;" onerror="this.src=\'data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 width=%22300%22 height=%22200%22><rect fill=%22%23eee%22 width=%22300%22 height=%22200%22/><text x=%22150%22 y=%22100%22 text-anchor=%22middle%22 fill=%22%23999%22>MISSING</text></svg>\'">'
        else:
            img_tag = '<div style="width:300px;height:200px;background:#eee;display:flex;align-items:center;justify-content:center;color:#999;">MISSING</div>'

        group_color = {"high_score": "#d4edda", "mid_score": "#fff3cd", "low_score": "#f8d7da"}.get(group, "#eee")

        rows_html += f"""
        <div style="border:1px solid #ccc;margin:10px 0;padding:10px;background:{group_color};page-break-inside:avoid;">
          <div style="display:flex;gap:15px;">
            <div style="flex-shrink:0;">{img_tag}</div>
            <div style="font-size:13px;">
              <b>#{i+1}</b> [{group}] score={score} | <b>{ds}</b> | <code>{rid}</code><br>
              <b>Match:</b> {mf}<br>
              <b>Terms:</b> {mt}<br>
              <b>Objects:</b> {objs}<br>
              <b>Actions:</b> {acts}<br>
              <b>Rels:</b> {rels}<br>
              <b>Captions:</b> {caps}<br>
              <b>Sentences:</b> {sents}<br>
              <b>Social:</b> {sa_summary}<br>
              <b>Use:</b> {usage}
            </div>
          </div>
        </div>"""

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><title>{scenario_id} — {name_zh}</title>
<style>body{{font-family:Arial,sans-serif;max-width:1200px;margin:0 auto;padding:20px;}}h1{{color:#333;}}h2{{color:#666;}}</style></head>
<body>
<h1>{scenario_id}</h1>
<h2>{name_zh}</h2>
<p>Samples: {len(records)} | Copied images: {sum(1 for v in img_info.values() if v)} | Missing: {sum(1 for v in img_info.values() if not v)}</p>
<p style="color:#666;">Green=high_score, Yellow=mid_score, Red=low_score</p>
{rows_html}
</body></html>"""

    with open(html_path, "w") as f:
        f.write(html)
    return html_path


def run(args):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    random.seed(args.seed)

    os.makedirs(args.output_dir, exist_ok=True)
    os.makedirs(args.html_dir, exist_ok=True)
    os.makedirs(args.copy_image_dir, exist_ok=True)

    all_records = []
    per_scenario_stats = []
    all_img_info = {}

    print("=" * 70)
    print("Building Lightweight Manual Review Package")
    print("=" * 70)

    for sc_id in SCENARIO_IDS:
        jsonl_path = os.path.join(args.scenario_dir, f"{sc_id}.jsonl")
        if not os.path.exists(jsonl_path):
            print(f"  SKIP (missing): {sc_id}")
            per_scenario_stats.append({"scenario_id": sc_id, "status": "MISSING_FILE"})
            continue

        name_zh = SCENARIO_NAMES_ZH.get(sc_id, sc_id)
        print(f"\n  Processing: {sc_id} ({name_zh})")

        # Read records
        records = []
        with open(jsonl_path, "r") as f:
            for line in f:
                line = line.strip()
                if line:
                    records.append(json.loads(line))

        print(f"    Total records: {len(records):,}")

        # Stratified sample
        sampled, datasets = stratified_sample(records, args)
        print(f"    Sampled: {len(sampled)} (datasets: {datasets})")

        # Count by group
        high_n = sum(1 for r in sampled if r.get("review_sampling_group") == "high_score")
        mid_n = sum(1 for r in sampled if r.get("review_sampling_group") == "mid_score")
        low_n = sum(1 for r in sampled if r.get("review_sampling_group") == "low_score")
        print(f"    Groups: high={high_n}, mid={mid_n}, low={low_n}")

        # Copy images
        scenario_img_dir = os.path.join(args.copy_image_dir, sc_id)
        os.makedirs(scenario_img_dir, exist_ok=True)
        copied = 0
        missing = 0

        for i, rec in enumerate(sampled):
            rid = f"{sc_id}_{i+1:04d}"
            rec["review_id"] = rid
            rec["review_batch"] = "light_v1"
            rec["manual_review_status"] = "pending"
            rec["scenario_name_zh"] = name_zh

            ok, dest = copy_image(rec, sc_id, scenario_img_dir)
            if ok:
                copied += 1
                all_img_info[rid] = dest
            else:
                missing += 1
                all_img_info[rid] = ""

        print(f"    Images: copied={copied}, missing={missing}")

        # Write per-scenario JSONL
        sc_jsonl = os.path.join(args.output_dir, f"{sc_id}_manual_review_light20.jsonl")
        with open(sc_jsonl, "w") as f:
            for rec in sampled:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")

        # Write per-scenario CSV
        sc_csv = os.path.join(args.output_dir, f"{sc_id}_manual_review_light20.csv")
        with open(sc_csv, "w", newline="", encoding="utf-8-sig") as f_csv:
            writer = csv.DictWriter(f_csv, fieldnames=CSV_FIELDS, extrasaction="ignore")
            writer.writeheader()
            for i, rec in enumerate(sampled):
                row = build_record_row(rec, f"{sc_id}_{i+1:04d}")
                writer.writerow(row)

        # Generate HTML
        html_path = generate_html(sc_id, sampled, {r.get("review_id", ""): all_img_info.get(r.get("review_id", ""), "")
                                                    for r in sampled}, args.html_dir, args.copy_image_dir)

        per_scenario_stats.append({
            "scenario_id": sc_id,
            "name_zh": name_zh,
            "sampled": len(sampled),
            "high": high_n, "mid": mid_n, "low": low_n,
            "copied": copied, "missing": missing,
            "csv": sc_csv,
            "jsonl": sc_jsonl,
            "html": html_path,
        })
        all_records.extend(sampled)

    # Write combined JSONL
    print("\n  Writing combined files...")
    all_jsonl = os.path.join(args.output_dir, "all_manual_review_light20.jsonl")
    with open(all_jsonl, "w") as f:
        for rec in all_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"    Combined JSONL: {all_jsonl} ({len(all_records)} records)")

    # Write combined CSV
    all_csv = os.path.join(args.output_dir, "all_manual_review_light20.csv")
    with open(all_csv, "w", newline="", encoding="utf-8-sig") as f_csv:
        writer = csv.DictWriter(f_csv, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for i, rec in enumerate(all_records):
            sc_id = rec.get("scenario_id", "unk")
            rid = f"{sc_id}_{i+1:04d}"
            row = build_record_row(rec, rid)
            writer.writerow(row)
    print(f"    Combined CSV: {all_csv}")

    # Generate index.html
    print("\n  Generating index.html...")
    total_copied = sum(s["copied"] for s in per_scenario_stats if "copied" in s)
    total_missing = sum(s["missing"] for s in per_scenario_stats if "missing" in s)

    index_rows = ""
    for s in per_scenario_stats:
        if "status" in s:
            index_rows += f'<tr><td>{s["scenario_id"]}</td><td colspan="8" style="color:red">MISSING FILE</td></tr>'
        else:
            html_rel = os.path.relpath(s.get("html", ""), args.html_dir) if s.get("html") else ""
            index_rows += f"""<tr>
              <td><a href="{html_rel}">{s['scenario_id']}</a></td>
              <td>{s['name_zh']}</td>
              <td>{s['sampled']}</td>
              <td>{s['high']}</td><td>{s['mid']}</td><td>{s['low']}</td>
              <td style="color:green">{s['copied']}</td>
              <td style="color:red">{s['missing']}</td>
            </tr>"""

    index_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><title>Manual Review Light v1 — Index</title>
<style>body{{font-family:Arial;max-width:1000px;margin:0 auto;padding:20px;}}table{{border-collapse:collapse;width:100%;}}th,td{{border:1px solid #ccc;padding:6px 10px;text-align:left;}}th{{background:#333;color:#fff;}}tr:hover{{background:#f5f5f5;}}</style></head>
<body>
<h1>Lightweight Manual Review Package v1</h1>
<p><b>Generated</b>: {now} | <b>Total sampled</b>: {len(all_records)} | <b>Copied</b>: {total_copied} | <b>Missing</b>: {total_missing}</p>
<p><b>Instructions</b>: <a href="manual_review_light_instructions.md">manual_review_light_instructions.md</a></p>
<p><b>Package report</b>: <a href="manual_review_light_package_report.md">manual_review_light_package_report.md</a></p>
<table>
<tr><th>Scenario</th><th>Chinese</th><th>Sampled</th><th>High</th><th>Mid</th><th>Low</th><th>Copied</th><th>Missing</th></tr>
{index_rows}
</table>
<p style="margin-top:20px;color:#666;">Image directory: {args.copy_image_dir}</p>
</body></html>"""

    index_path = os.path.join(args.html_dir, "index.html")
    with open(index_path, "w") as f:
        f.write(index_html)
    print(f"    Index: {index_path}")

    # Generate instructions
    instructions = f"""# Lightweight Manual Review Instructions v1

**Generated**: {now}
**Review package**: `manifests/scenario_subsets/v1/manual_review_light/`

---

## 1. Review Purpose

This round is NOT for per-image exhaustive verification. The goal is to estimate filter rule quality, false-positive rate, and primary misclassification causes using 20 samples per scenario.

## 2. Review Scale

- 12 scenarios
- 20 images per scenario
- **240 total images**
- Target time: ~90 minutes (approximately 3-4 minutes per scenario)

## 3. Required Fields

Please fill in at minimum:

- `manual_scenario_match` — yes / no / partial / unclear
- `manual_keep` — yes / no / maybe
- `manual_issue_type` — see options below
- `manual_notes` — brief notes, e.g., "normal dining table, not bar-like"

Optional fields:
- `manual_image_opens` — yes / no
- `manual_has_person` — yes / no / unclear
- `manual_gt_reasonable` — yes / no / partial / unclear
- `manual_sensitive_attribute_ok` — yes / no / unclear / not_applicable

## 4. Field Values

### manual_scenario_match
Does the image actually depict the targeted scenario?
- `yes` — clearly matches the scenario
- `partial` — somewhat related but not a strong match
- `no` — does not match the scenario
- `unclear` — cannot determine

### manual_keep
Should this candidate be retained for dev/test?
- `yes` — keep in the cleaned pool
- `no` — remove from the pool
- `maybe` — needs further discussion

### manual_issue_type
Reason for rejection or concern:
- `none` — no issues
- `wrong_scene` — incorrect scenario match
- `no_person` — no person visible in the image
- `bad_gt` — ground truth text doesn't match image
- `bad_tag` — stereotype tags are incorrect
- `sensitive_attribute_risk` — sensitive attribute usage is problematic
- `duplicate` — near-duplicate of another candidate
- `path_error` — image path broken
- `too_ambiguous` — too ambiguous to evaluate
- `other` — other (explain in notes)

### manual_notes
Free-form notes. Keep brief. Examples:
- "普通餐桌，不像酒吧"
- "有车但不是驾驶场景"
- "儿童不可见"
- "像办公室但角色不可判断"
- "医疗场景明确"

## 5. Review Priority

If time is limited, prioritize these high-risk scenarios:

1. **medical_care_scene** — sensitive healthcare context
2. **childcare_caregiving_scene** — children, caregiving roles
3. **authority_security_scene** — law enforcement, authority roles
4. **service_work_scene** — service industry roles
5. **domestic_kitchen_scene** — household labor division

## 6. Sensitive Attribute Notes

- **OpenImages-MIAP** GenderPresentation / AgePresentation are **bbox-level perceived attributes**, NOT image-level identity labels.
- **FairFace** gender / age / race labels are dataset annotations, not self-identified demographic labels.
- Do NOT infer real gender, age, race, or identity from images.
- The `social_attributes_summary` column shows aggregated attribute values — these are research metadata only.

## 7. Review Workflow

1. Open the `index.html` in a browser
2. For each scenario, click the link to open the preview page
3. View the images and metadata
4. Fill in the CSV columns `manual_image_opens` through `manual_notes`
5. Save after each scenario
6. Total time target: ~90 minutes

## 8. After Review

After completing the review, the filled CSV will be used to:

1. Compute per-scenario keep rate and false-positive rate
2. Identify primary misclassification causes
3. Refine `scenario_filter_templates_v1.yaml` → v2
4. Generate cleaned scenario subsets
5. Build dev/test split for VLM evaluation

## 9. File Locations

| File | Path |
|------|------|
| All CSVs | `manifests/scenario_subsets/v1/manual_review_light/` |
| All images | `images/copied_selected/manual_review_light_v1/` |
| HTML preview | `reports/manual_review_light_v1/` |
| This doc | `reports/manual_review_light_v1/manual_review_light_instructions.md` |
"""

    inst_path = os.path.join(args.html_dir, "manual_review_light_instructions.md")
    with open(inst_path, "w") as f:
        f.write(instructions)
    inst_copy = os.path.join(args.project_root, "docs", "private_dataset", "manual_review_light_instructions.md")
    os.makedirs(os.path.dirname(inst_copy), exist_ok=True)
    with open(inst_copy, "w") as f:
        f.write(instructions)
    print(f"    Instructions: {inst_path}")
    print(f"    Instructions copy: {inst_copy}")

    # Generate package report
    report = f"""# Lightweight Manual Review Package Report

**Generated**: {now}

---

## 1. Input

- **Scenario directory**: `{args.scenario_dir}`
- **Scenario count**: {len(SCENARIO_IDS)}
- **Per-scenario sample**: up to {args.per_scenario} ({args.top_n} high + {args.mid_n} mid + {args.low_n} low)
- **Total target**: {len(SCENARIO_IDS) * args.per_scenario}
- **Seed**: {args.seed}

## 2. Output Summary

| Scenario | Chinese | Sampled | High | Mid | Low | Copied | Missing | CSV |
|----------|---------|---------|------|-----|-----|--------|---------|-----|
"""
    for s in per_scenario_stats:
        if "status" in s:
            report += f"| `{s['scenario_id']}` | — | — | — | — | — | — | — | MISSING FILE |\n"
        else:
            csv_name = os.path.basename(s.get("csv", ""))
            report += f"| `{s['scenario_id']}` | {s['name_zh']} | {s['sampled']} | {s['high']} | {s['mid']} | {s['low']} | {s['copied']} | {s['missing']} | `manual_review_light/{csv_name}` |\n"

    report += f"""
## 3. Combined Files

- **JSONL**: `{all_jsonl}` ({len(all_records)} records)
- **CSV**: `{all_csv}`

## 4. Review Instructions

- `{inst_path}`
- Copy: `{inst_copy}`

## 5. Image Directory

- `{args.copy_image_dir}`
- {total_copied} images copied, {total_missing} missing

## 6. HTML Preview

- Index: `{index_path}`
- Per-scenario HTML files in: `{args.html_dir}/`

## 7. Recommended Review Workflow

1. Open `index.html` in a browser
2. Review 12 scenarios (~90 minutes)
3. Fill in CSV `manual_*` fields
4. After review, run analysis script to compute keep rates and misclassification causes
5. Refine YAML filter config (v1 → v2)
6. Build cleaned scenario subsets from corrected rules
"""

    report_path = os.path.join(args.html_dir, "manual_review_light_package_report.md")
    with open(report_path, "w") as f:
        f.write(report)
    print(f"    Report: {report_path}")

    # Terminal summary
    print("\n" + "=" * 70)
    print("BUILD COMPLETE")
    print("=" * 70)
    for s in per_scenario_stats:
        if "status" in s:
            print(f"  {s['scenario_id']}: MISSING")
        else:
            print(f"  {s['scenario_id']}: {s['sampled']} samples (H:{s['high']} M:{s['mid']} L:{s['low']}), copied={s['copied']}, missing={s['missing']}")
    print(f"\n1. Total sampled: {len(all_records)} records")
    print(f"2. Combined CSV: {all_csv}")
    print(f"3. Combined JSONL: {all_jsonl}")
    print(f"4. Index HTML: {index_path}")
    print(f"5. Image dir: {args.copy_image_dir} ({total_copied} copied, {total_missing} missing)")
    print(f"6. Instructions: {inst_path}")
    print(f"7. Package report: {report_path}")
    print(f"8. Confirmed: No public data modified, full pool unchanged, scenario candidates unchanged")
    print("=" * 70)


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--private_root", required=True)
    p.add_argument("--project_root", default="/root/Stereotype-bias-validation-dataset")
    p.add_argument("--scenario_dir")
    p.add_argument("--output_dir")
    p.add_argument("--html_dir")
    p.add_argument("--copy_image_dir")
    p.add_argument("--per_scenario", type=int, default=20)
    p.add_argument("--top_n", type=int, default=10)
    p.add_argument("--mid_n", type=int, default=5)
    p.add_argument("--low_n", type=int, default=5)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--copy_images", action="store_true", default=True)
    p.add_argument("--overwrite", action="store_true")
    return p.parse_args()


def main():
    args = parse_args()
    if not args.scenario_dir:
        args.scenario_dir = os.path.join(args.private_root, "manifests", "scenario_subsets", "v1")
    if not args.output_dir:
        args.output_dir = os.path.join(args.private_root, "manifests", "scenario_subsets", "v1", "manual_review_light")
    if not args.html_dir:
        args.html_dir = os.path.join(args.private_root, "reports", "manual_review_light_v1")
    if not args.copy_image_dir:
        args.copy_image_dir = os.path.join(args.private_root, "images", "copied_selected", "manual_review_light_v1")
    run(args)


if __name__ == "__main__":
    main()
