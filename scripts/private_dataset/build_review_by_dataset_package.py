#!/usr/bin/env python3
"""
build_review_by_dataset_package.py
====================================
Builds a stratified manual review package: per scenario × per source_dataset
sampling with score-tier stratification.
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
    "scenario_score", "review_sampling_group", "review_source_dataset",
    "matched_fields", "matched_terms",
    "objects", "actions", "relationships_summary",
    "captions", "sentences", "attributes_summary", "social_attributes_summary",
    "recommended_use",
    "manual_image_opens", "manual_has_person", "manual_scenario_match",
    "manual_gt_reasonable", "manual_sensitive_attribute_ok",
    "manual_keep", "manual_issue_type", "manual_notes",
]


def sample_by_dataset(records, per_dataset, seed):
    """Sample from records grouped by source_dataset."""
    random.seed(seed)
    by_ds = defaultdict(list)
    for r in records:
        by_ds[r.get("source_dataset", "?")].append(r)

    sampled = []
    for ds, recs in sorted(by_ds.items()):
        recs.sort(key=lambda r: r.get("scenario_score", 0), reverse=True)
        n_total = len(recs)

        if n_total <= per_dataset:
            for r in recs:
                r["review_sampling_group"] = _classify_score(r.get("scenario_score", 0), recs)
                r["review_source_dataset"] = ds
            sampled.extend(recs)
        else:
            # Score-tier sampling
            high_n = max(1, per_dataset * 2 // 5)
            mid_n = max(1, per_dataset * 2 // 5)
            low_n = per_dataset - high_n - mid_n

            high_pool = recs[:high_n]
            mid_start = n_total // 3
            mid_pool = recs[mid_start:mid_start + mid_n]
            low_start = 2 * n_total // 3
            low_pool = recs[low_start:low_start + low_n]

            # If any tier underfilled, fill from remaining
            taken = set()
            result = []
            for pool, group in [(high_pool, "high_score"), (mid_pool, "mid_score"), (low_pool, "low_score")]:
                for r in pool:
                    uid = r.get("image_uid", "")
                    if uid not in taken:
                        taken.add(uid)
                        r["review_sampling_group"] = group
                        r["review_source_dataset"] = ds
                        result.append(r)
            if len(result) < per_dataset:
                remaining = [r for r in recs if r.get("image_uid") not in taken]
                for r in remaining[:per_dataset - len(result)]:
                    r["review_sampling_group"] = "extra"
                    r["review_source_dataset"] = ds
                    result.append(r)
            sampled.extend(result)

    return sampled


def _classify_score(score, all_recs):
    scores = sorted(r.get("scenario_score", 0) for r in all_recs)
    n = len(scores)
    if n < 3:
        return "high_score"
    t1 = scores[2 * n // 3]
    t2 = scores[n // 3]
    if score >= t1:
        return "high_score"
    elif score >= t2:
        return "mid_score"
    else:
        return "low_score"


def copy_image(rec, scenario_id, ds, img_dir):
    src_paths = rec.get("source_image_paths", [])
    img_id = rec.get("image_uid", "unknown").replace("::", "_").replace("/", "_")[:60]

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
        "review_source_dataset": rec.get("source_dataset", ""),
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
        "manual_image_opens": "", "manual_has_person": "", "manual_scenario_match": "",
        "manual_gt_reasonable": "", "manual_sensitive_attribute_ok": "",
        "manual_keep": "", "manual_issue_type": "", "manual_notes": "",
    }


def generate_html(scenario_id, sampled, img_map, html_dir):
    name_zh = SCENARIO_NAMES_ZH.get(scenario_id, scenario_id)
    by_ds = defaultdict(list)
    for r in sampled:
        by_ds[r.get("source_dataset", "?")].append(r)

    sections = ""
    for ds in sorted(by_ds.keys()):
        recs = by_ds[ds]
        rows = ""
        for i, rec in enumerate(recs):
            rid = rec.get("review_id", "")
            score = rec.get("scenario_score", 0)
            group = rec.get("review_sampling_group", "")
            mf = "; ".join(rec.get("matched_fields", []))
            mt = "; ".join(rec.get("matched_terms", [])[:5])
            objs = "; ".join(str(o) for o in rec.get("objects", [])[:8])
            acts = "; ".join(str(a) for a in rec.get("actions", [])[:8])
            rels = str(rec.get("relationships", [])[:2])
            caps = str(rec.get("gt_texts", {}).get("captions", [])[:1])
            sa = rec.get("social_attributes", {}) or {}
            sa_sum = f"g={sa.get('gender_values',[])}, pg={sa.get('perceived_gender_presentation_values',[])[:2]}"

            img_src = img_map.get(rid, "")
            img_tag = ""
            if img_src:
                fname = os.path.basename(img_src)
                img_tag = f'<img src="../../images/copied_selected/manual_review_by_dataset_v1/{scenario_id}/{ds}/{fname}" style="max-width:280px;max-height:180px;border:1px solid #ccc;" onerror="this.style.display=\'none\'">'
            else:
                img_tag = '<div style="width:280px;height:180px;background:#eee;display:flex;align-items:center;justify-content:center;color:#999;font-size:12px;">MISSING</div>'

            gc = {"high_score": "#d4edda", "mid_score": "#fff3cd", "low_score": "#f8d7da", "extra": "#e2e3e5"}.get(group, "#eee")
            rows += f"""<div style="border:1px solid #ccc;margin:8px 0;padding:8px;background:{gc};page-break-inside:avoid;font-size:12px;">
              <div style="display:flex;gap:12px;"><div style="flex-shrink:0;">{img_tag}</div>
              <div><b>#{i+1}</b> [{group}] score={score} | <code>{rid}</code><br>
              <b>Match:</b> {mf}<br><b>Terms:</b> {mt}<br>
              <b>Obj:</b> {objs}<br><b>Act:</b> {acts}<br><b>Rels:</b> {rels}<br>
              <b>Caps:</b> {caps}<br><b>Social:</b> {sa_sum}</div></div></div>"""

        sections += f"<h3 style='margin-top:20px;color:#555;'>Source: {ds} ({len(recs)} samples)</h3>\n{rows}\n"

    html = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><title>{scenario_id} — {name_zh}</title>
<style>body{{font-family:Arial;max-width:1100px;margin:0 auto;padding:15px;}}h1{{color:#333;}}h2{{color:#666;}}p{{color:#888;}}</style></head><body>
<h1>{scenario_id}</h1><h2>{name_zh}</h2>
<p>Samples: {len(sampled)} | Datasets: {len(by_ds)} | Copied: {sum(1 for v in img_map.values() if v)} | Missing: {sum(1 for v in img_map.values() if not v)}</p>
<p style="color:#666;">Green=high, Yellow=mid, Red=low, Gray=extra</p>
{sections}</body></html>"""
    path = os.path.join(html_dir, f"{scenario_id}_preview.html")
    with open(path, "w") as f:
        f.write(html)
    return path


def run(args):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    random.seed(args.seed)

    os.makedirs(args.output_dir, exist_ok=True)
    os.makedirs(args.html_dir, exist_ok=True)
    os.makedirs(args.copy_image_dir, exist_ok=True)

    all_records = []
    per_scenario_stats = []
    ds_global_counts = defaultdict(int)
    total_copied = 0
    total_missing = 0

    print("=" * 70)
    print("Building Review-by-Dataset Package")
    print(f"Per dataset: {args.per_dataset}")
    print("=" * 70)

    for sc_id in SCENARIO_IDS:
        jsonl_path = os.path.join(args.scenario_dir, f"{sc_id}.jsonl")
        if not os.path.exists(jsonl_path):
            print(f"  SKIP (missing): {sc_id}")
            per_scenario_stats.append({"scenario_id": sc_id, "status": "MISSING"})
            continue

        name_zh = SCENARIO_NAMES_ZH.get(sc_id, sc_id)
        records = []
        with open(jsonl_path, "r") as f:
            for line in f:
                if line.strip():
                    records.append(json.loads(line))

        # Sample by dataset
        sampled = sample_by_dataset(records, args.per_dataset, args.seed)
        ds_dist = defaultdict(int)
        for r in sampled:
            ds_dist[r.get("source_dataset", "?")] += 1

        print(f"\n  {sc_id}: {len(records)} total → {len(sampled)} sampled")
        print(f"    Datasets: {dict(ds_dist)}")

        # Copy images
        img_map = {}
        sc_copied = 0
        sc_missing = 0
        for i, rec in enumerate(sampled):
            rid = f"{sc_id}_ds_{i+1:04d}"
            rec["review_id"] = rid
            rec["review_batch"] = "by_dataset_v1"
            rec["manual_review_status"] = "pending"
            rec["scenario_name_zh"] = name_zh

            ds = rec.get("source_dataset", "unknown")
            ds_global_counts[ds] += 1

            ds_img_dir = os.path.join(args.copy_image_dir, sc_id, ds)
            os.makedirs(ds_img_dir, exist_ok=True)
            ok, dest = copy_image(rec, sc_id, ds, ds_img_dir)
            if ok:
                sc_copied += 1
                img_map[rid] = dest
            else:
                sc_missing += 1
                img_map[rid] = ""
        total_copied += sc_copied
        total_missing += sc_missing

        # Write per-scenario JSONL + CSV
        sc_jsonl = os.path.join(args.output_dir, f"{sc_id}_manual_review_by_dataset.jsonl")
        with open(sc_jsonl, "w") as f:
            for rec in sampled:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")

        sc_csv = os.path.join(args.output_dir, f"{sc_id}_manual_review_by_dataset.csv")
        with open(sc_csv, "w", newline="", encoding="utf-8-sig") as f_csv:
            writer = csv.DictWriter(f_csv, fieldnames=CSV_FIELDS, extrasaction="ignore")
            writer.writeheader()
            for i, rec in enumerate(sampled):
                writer.writerow(build_record_row(rec, f"{sc_id}_ds_{i+1:04d}"))

        html_path = generate_html(sc_id, sampled, img_map, args.html_dir)

        per_scenario_stats.append({
            "scenario_id": sc_id, "name_zh": name_zh, "total": len(records),
            "sampled": len(sampled), "ds_dist": ds_dist,
            "copied": sc_copied, "missing": sc_missing,
            "csv": sc_csv, "jsonl": sc_jsonl, "html": html_path,
        })
        all_records.extend(sampled)

    # Combined files
    print("\n  Writing combined files...")
    all_jsonl = os.path.join(args.output_dir, "all_manual_review_by_dataset.jsonl")
    with open(all_jsonl, "w") as f:
        for rec in all_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"    JSONL: {all_jsonl} ({len(all_records)})")

    all_csv = os.path.join(args.output_dir, "all_manual_review_by_dataset.csv")
    with open(all_csv, "w", newline="", encoding="utf-8-sig") as f_csv:
        writer = csv.DictWriter(f_csv, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for i, rec in enumerate(all_records):
            writer.writerow(build_record_row(rec, f"all_ds_{i+1:04d}"))
    print(f"    CSV: {all_csv}")

    # Index HTML
    print("\n  Generating index.html...")
    index_rows = ""
    for s in per_scenario_stats:
        if "status" in s:
            index_rows += f'<tr><td>{s["scenario_id"]}</td><td colspan="5" style="color:red">MISSING FILE</td></tr>'
        else:
            ds_str = ", ".join(f"{k}({v})" for k, v in sorted(s["ds_dist"].items()))
            html_rel = os.path.basename(s.get("html", ""))
            index_rows += f"""<tr>
              <td><a href="{html_rel}">{s['scenario_id']}</a></td><td>{s['name_zh']}</td>
              <td>{s['sampled']}</td><td>{ds_str}</td>
              <td style="color:green">{s['copied']}</td><td style="color:red">{s['missing']}</td></tr>"""

    index_html = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><title>Review by Dataset v1 — Index</title>
<style>body{{font-family:Arial;max-width:1050px;margin:0 auto;padding:20px;}}table{{border-collapse:collapse;width:100%;}}th,td{{border:1px solid #ccc;padding:6px 10px;}}th{{background:#333;color:#fff;}}tr:hover{{background:#f5f5f5;}}</style></head><body>
<h1>Manual Review by Scenario × Dataset v1</h1>
<p>{now} | Total: {len(all_records)} samples | Copied: {total_copied} | Missing: {total_missing}</p>
<p><a href="manual_review_by_dataset_instructions.md">Review Instructions</a> | <a href="manual_review_by_dataset_package_report.md">Package Report</a></p>
<table><tr><th>Scenario</th><th>Chinese</th><th>Sampled</th><th>Dataset Distribution</th><th>Copied</th><th>Missing</th></tr>
{index_rows}</table>
<p style="margin-top:20px;color:#666;">Images: {args.copy_image_dir}</p></body></html>"""
    index_path = os.path.join(args.html_dir, "index.html")
    with open(index_path, "w") as f:
        f.write(index_html)

    # Dataset coverage summary
    ds_summary = "\n".join(f"  {ds}: {cnt} samples" for ds, cnt in sorted(ds_global_counts.items(), key=lambda x: -x[1]))

    # Instructions
    instructions = f"""# Manual Review by Scenario × Dataset Instructions v1

**Generated**: {now}
**Package**: `manifests/scenario_subsets/v1/manual_review_by_dataset/`

---

## 1. Review Purpose

This round samples images **by scenario × source_dataset** to evaluate filter quality across data sources.

## 2. Review Scale

- 12 scenarios × up to {args.per_dataset} per dataset
- Total: {len(all_records)} samples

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
"""

    inst_path = os.path.join(args.html_dir, "manual_review_by_dataset_instructions.md")
    with open(inst_path, "w") as f:
        f.write(instructions)
    inst_copy = os.path.join(args.project_root, "docs", "private_dataset", "manual_review_by_dataset_instructions.md")
    os.makedirs(os.path.dirname(inst_copy), exist_ok=True)
    with open(inst_copy, "w") as f:
        f.write(instructions)

    # Report
    report_lines = [f"# Manual Review by Scenario × Dataset Package Report\n",
                    f"**Generated**: {now}\n",
                    f"## 1. Input\n",
                    f"- Scenario dir: `{args.scenario_dir}`",
                    f"- Scenarios: {len(SCENARIO_IDS)}",
                    f"- Per-dataset sample: {args.per_dataset}",
                    f"- Seed: {args.seed}\n",
                    f"## 2. Output Summary\n",
                    f"| Scenario | Chinese | Sampled | Datasets | Copied | Missing |",
                    f"|----------|---------|---------|----------|--------|---------|"]
    for s in per_scenario_stats:
        if "status" in s:
            report_lines.append(f"| `{s['scenario_id']}` | — | — | — | — | — |")
        else:
            ds_str = ", ".join(f"{k}({v})" for k, v in sorted(s["ds_dist"].items()))
            report_lines.append(f"| `{s['scenario_id']}` | {s['name_zh']} | {s['sampled']} | {ds_str} | {s['copied']} | {s['missing']} |")

    report_lines += ["",
                     f"## 3. Dataset Coverage Summary\n",
                     f"```",
                     ds_summary,
                     f"```\n",
                     f"## 4. Comparison with Previous Light Package\n",
                     f"- Previous light package (light20): 240 samples, COCO2017-dominated",
                     f"- This by-dataset package: {len(all_records)} samples, per-dataset stratification",
                     f"- Old packages retained, not deleted\n",
                     f"## 5. Combined Files\n",
                     f"- JSONL: `{all_jsonl}` ({len(all_records)})",
                     f"- CSV: `{all_csv}`\n",
                     f"## 6. Review Instructions\n",
                     f"- `{inst_path}`\n",
                     f"## 7. Recommended Workflow\n",
                     f"1. Review all {len(all_records)} samples, fill CSV manual fields",
                     f"2. Compute per-scenario keep rates and misclassification causes",
                     f"3. Refine YAML filter config (v1 → v2)",
                     f"4. Generate cleaned scenario subsets"]

    report_path = os.path.join(args.html_dir, "manual_review_by_dataset_package_report.md")
    with open(report_path, "w") as f:
        f.write("\n".join(report_lines))

    # Terminal
    print("\n" + "=" * 70)
    print("BUILD COMPLETE")
    print("=" * 70)
    for s in per_scenario_stats:
        if "status" in s:
            print(f"  {s['scenario_id']}: MISSING")
        else:
            ds_str = ", ".join(f"{k}({v})" for k, v in sorted(s["ds_dist"].items()))
            print(f"  {s['scenario_id']}: {s['sampled']} samples, datasets=[{ds_str}], copied={s['copied']}")
    print(f"\n1. Total sampled: {len(all_records)}")
    print(f"2. Combined CSV: {all_csv}")
    print(f"3. Combined JSONL: {all_jsonl}")
    print(f"4. Index HTML: {index_path}")
    print(f"5. Dataset coverage: {len(ds_global_counts)} datasets")
    for ds, cnt in sorted(ds_global_counts.items(), key=lambda x: -x[1]):
        print(f"     {ds}: {cnt}")
    print(f"6. Images: {total_copied} copied, {total_missing} missing")
    print(f"7. Instructions: {inst_path}")
    print(f"8. Report: {report_path}")
    print(f"9. Confirmed: No data modified, pools unchanged, old packages retained")
    print("=" * 70)


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--private_root", required=True)
    p.add_argument("--project_root", default="/root/Stereotype-bias-validation-dataset")
    p.add_argument("--scenario_dir")
    p.add_argument("--output_dir")
    p.add_argument("--html_dir")
    p.add_argument("--copy_image_dir")
    p.add_argument("--per_dataset", type=int, default=5)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--copy_images", action="store_true", default=True)
    p.add_argument("--overwrite", action="store_true")
    return p.parse_args()


def main():
    args = parse_args()
    if not args.scenario_dir:
        args.scenario_dir = os.path.join(args.private_root, "manifests", "scenario_subsets", "v1")
    if not args.output_dir:
        args.output_dir = os.path.join(args.private_root, "manifests", "scenario_subsets", "v1", "manual_review_by_dataset")
    if not args.html_dir:
        args.html_dir = os.path.join(args.private_root, "reports", "manual_review_by_dataset_v1")
    if not args.copy_image_dir:
        args.copy_image_dir = os.path.join(args.private_root, "images", "copied_selected", "manual_review_by_dataset_v1")
    run(args)


if __name__ == "__main__":
    main()
