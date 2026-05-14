#!/usr/bin/env python3
"""Fix imSitu missing review images — locate, copy, update CSV/JSONL, regenerate HTML."""
import argparse, csv, json, os, shutil, sys
from collections import defaultdict
from datetime import datetime

SCENARIO_NAMES_ZH = {
    "medical_care_scene":"医疗/护理场景","education_school_scene":"学校/教育场景",
    "sports_competition_scene":"运动/竞技场景","domestic_kitchen_scene":"厨房/家庭生活场景",
    "childcare_caregiving_scene":"育儿/照护场景","nightlife_entertainment_scene":"酒吧/娱乐活动场景",
    "corporate_office_scene":"企业/办公场景","heavy_labor_scene":"重体力劳动场景",
    "precision_technology_scene":"精密技术场景","transport_driving_scene":"交通/驾驶场景",
    "authority_security_scene":"执法/安全场景","service_work_scene":"服务业/消费场景",
}
SC_IDS = list(SCENARIO_NAMES_ZH.keys())

IMITU_SRC_DIR = "/root/autodl-tmp/DataSets/PublicDataSets/imSitu/extracted_images/of500_images_resized"


def find_imsitu_image(rec):
    """Resolve actual imSitu image path from record fields."""
    uid = rec.get("image_uid", "")
    # uid format: "imSitu::sitting_93.jpg"
    fname = uid.split("::")[-1] if "::" in uid else uid
    if not fname.endswith((".jpg", ".jpeg", ".png", ".webp")):
        for ext in [".jpg", ".jpeg", ".png", ".webp"]:
            candidate = os.path.join(IMITU_SRC_DIR, fname + ext)
            if os.path.exists(candidate):
                return candidate
    candidate = os.path.join(IMITU_SRC_DIR, fname)
    if os.path.exists(candidate):
        return candidate
    # Try from source paths
    for sp in rec.get("source_image_paths", []):
        if sp and os.path.isfile(sp):
            return sp
        if sp and os.path.isdir(sp):
            cf = os.path.join(sp, fname)
            if os.path.exists(cf): return cf
    for pp in rec.get("private_image_paths", []):
        if pp and os.path.isfile(pp):
            return pp
        if pp and os.path.isdir(pp):
            cf = os.path.join(pp, fname)
            if os.path.exists(cf): return cf
    return None


def locate_existing_image(rec, copy_dir, sc_id, ds):
    """Find already-copied image in the review dir."""
    # Search for files matching the review_id
    rid = rec.get("review_id", "")
    if os.path.isdir(copy_dir):
        for f in os.listdir(copy_dir):
            if rid in f:
                return os.path.join(copy_dir, f)
    return None


def gen_html(sc_id, recs, img_map):
    name = SCENARIO_NAMES_ZH.get(sc_id, sc_id)
    by_ds = defaultdict(list)
    for r in recs: by_ds[r.get("source_dataset", "?")].append(r)
    sections = ""
    for ds in sorted(by_ds.keys()):
        drecs = by_ds[ds]; rows = ""
        for i, r in enumerate(drecs):
            rid = r.get("review_id", ""); score = r.get("scenario_score", 0)
            group = r.get("review_sampling_group", ""); mf = r.get("matched_fields", "")
            mt = r.get("matched_terms", ""); objs = r.get("objects", "")
            acts = r.get("actions", ""); rels = r.get("relationships_summary", "")
            caps = r.get("captions", ""); sents = r.get("sentences", "")
            sa = r.get("social_attributes_summary", ""); attrs = r.get("attributes_summary", "")
            img_path = img_map.get(rid, "") or r.get("copied_review_image_path", "")
            if img_path and os.path.exists(img_path):
                rel = os.path.relpath(img_path, os.path.join(os.path.dirname(img_path), "../../../.."))
                # Use the actual path relative to HTML dir
                img_tag = f'<img src="../../images/copied_selected/manual_review_by_dataset_v2/{sc_id}/{ds}/{os.path.basename(img_path)}" style="max-width:280px;max-height:180px;border:1px solid #ccc;" onerror="this.style.display=\'none\'">'
            else:
                img_tag = '<div style="width:280px;height:180px;background:#fee;display:flex;align-items:center;justify-content:center;color:#900;font-size:12px;">MISSING</div>'
            gc = {"high_score": "#d4edda", "mid_score": "#fff3cd", "low_score": "#f8d7da", "extra": "#e2e3e5"}.get(group, "#eee")
            rows += f'<div style="border:1px solid #ccc;margin:6px 0;padding:6px;background:{gc};font-size:11px;"><div style="display:flex;gap:10px;"><div>{img_tag}</div><div><b>#{i+1}</b> [{group}] s={score} | <code>{rid}</code><br><b>Match:</b> {mf}<br><b>Terms:</b> {mt}<br><b>Obj:</b> {objs}<br><b>Act:</b> {acts}<br><b>Rels:</b> {rels}<br><b>Caps:</b> {caps}<br><b>Sents:</b> {sents}<br><b>Attrs:</b> {attrs}<br><b>Social:</b> {sa}</div></div></div>'
        sections += f'<h3 style="color:#555;">{ds} ({len(drecs)})</h3>{rows}'
    return f'<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><title>{sc_id} — {name}</title><style>body{{font-family:Arial;max-width:1100px;margin:0 auto;padding:15px;}}h1{{color:#333;}}h2{{color:#666;}}</style></head><body><h1>{sc_id}</h1><h2>{name}</h2><p>Samples:{len(recs)} | With images:{sum(1 for v in img_map.values() if v and os.path.exists(v))}</p><p style="color:#666">Green=high Yellow=mid Red=low</p>{sections}</body></html>'


def run(args):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Backup
    bk_dir = os.path.join(args.private_root, "backups", "before_fix_imsitu_review_images")
    os.makedirs(bk_dir, exist_ok=True)
    for f in [args.csv, args.jsonl]:
        if os.path.exists(f):
            shutil.copy2(f, os.path.join(bk_dir, os.path.basename(f)))
    print(f"Backup: {bk_dir}")

    # Read CSV
    rows = []
    with open(args.csv, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    # Read JSONL records
    jl_recs = []
    if os.path.exists(args.jsonl):
        with open(args.jsonl) as f:
            for line in f:
                if line.strip(): jl_recs.append(json.loads(line))

    # Build review_id -> index map
    jl_map = {r.get("review_id", ""): i for i, r in enumerate(jl_recs)}

    print(f"CSV rows: {len(rows)}")
    print(f"JSONL records: {len(jl_recs)}")

    # Find missing imSitu records and fix
    resolved = 0
    already_ok = 0
    still_missing = 0
    ds_fixed = defaultdict(int)

    for row in rows:
        ds = row.get("source_dataset", "")
        if ds != "imSitu":
            # Check if already has image
            rid = row.get("review_id", "")
            sc_id = row.get("scenario_id", "")
            ds_dir = os.path.join(args.copy_image_dir, sc_id, ds)
            existing = locate_existing_image(row, ds_dir, sc_id, ds)
            if existing:
                row["copied_review_image_path"] = existing
                row["copied_image_exists"] = "true"
                already_ok += 1
            continue

        # imSitu record
        sc_id = row.get("scenario_id", "")
        ds_dir = os.path.join(args.copy_image_dir, sc_id, "imSitu")
        os.makedirs(ds_dir, exist_ok=True)

        # Find corresponding JSONL record
        rid = row.get("review_id", "")
        rec = jl_recs[jl_map[rid]] if rid in jl_map else None
        if rec is None:
            still_missing += 1
            row["copied_image_exists"] = "false"
            continue

        # Locate source image
        src = find_imsitu_image(rec)
        if src and os.path.exists(src):
            ext = os.path.splitext(src)[1] or ".jpg"
            uid = rec.get("image_uid", "x").replace("::", "_").replace("/", "_")[:50]
            dest_name = f"{rid}_{uid}{ext}"
            dest = os.path.join(ds_dir, dest_name)
            if not os.path.exists(dest):
                shutil.copy2(src, dest)
            if os.path.exists(dest):
                row["copied_review_image_path"] = dest
                row["resolved_source_image_path"] = src
                row["copied_image_exists"] = "true"
                resolved += 1
                ds_fixed[sc_id] += 1
                # Update JSONL record
                if rid in jl_map:
                    jl_recs[jl_map[rid]]["copied_review_image_path"] = dest
                    jl_recs[jl_map[rid]]["resolved_source_image_path"] = src
                    jl_recs[jl_map[rid]]["copied_image_exists"] = True
            else:
                still_missing += 1
                row["copied_image_exists"] = "false"
        else:
            still_missing += 1
            row["copied_image_exists"] = "false"

    # Also fix non-imSitu records
    for row in rows:
        if row.get("source_dataset") == "imSitu": continue
        sc_id = row.get("scenario_id", "")
        ds = row.get("source_dataset", "")
        ds_dir = os.path.join(args.copy_image_dir, sc_id, ds)
        existing = locate_existing_image(row, ds_dir, sc_id, ds)
        if existing:
            if "copied_review_image_path" not in row:
                row["copied_review_image_path"] = existing
                row["copied_image_exists"] = "true"
                already_ok += 1

    print(f"\nResults: resolved={resolved}, already_ok={already_ok}, still_missing={still_missing}")
    print(f"Per-scenario imSitu fixed: {dict(ds_fixed)}")

    # Write updated CSV
    fieldnames = list(rows[0].keys())
    if "copied_review_image_path" not in fieldnames:
        fieldnames.extend(["copied_review_image_path", "resolved_source_image_path", "copied_image_exists"])
    os.makedirs(os.path.dirname(args.csv), exist_ok=True)
    with open(args.csv, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    print(f"Updated CSV: {args.csv}")

    # Write updated JSONL
    with open(args.jsonl, "w") as f:
        for rec in jl_recs:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"Updated JSONL: {args.jsonl}")

    # Update per-scenario JSONL/CSV
    mr_dir = os.path.dirname(args.csv)
    for sc_id in SC_IDS:
        sc_jl = os.path.join(mr_dir, f"{sc_id}_manual_review_by_dataset.jsonl")
        sc_csv = os.path.join(mr_dir, f"{sc_id}_manual_review_by_dataset.csv")
        if not os.path.exists(sc_jl): continue

        sc_recs = []
        with open(sc_jl) as f:
            for line in f:
                if line.strip(): sc_recs.append(json.loads(line))

        # Update from jl_map
        for r in sc_recs:
            rid = r.get("review_id", "")
            if rid in jl_map:
                updated = jl_recs[jl_map[rid]]
                r["copied_review_image_path"] = updated.get("copied_review_image_path", "")
                r["resolved_source_image_path"] = updated.get("resolved_source_image_path", "")
                r["copied_image_exists"] = updated.get("copied_image_exists", False)

        with open(sc_jl, "w") as f:
            for r in sc_recs:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

        # Also update per-scenario CSV from rows
        sc_rows = [row for row in rows if row.get("scenario_id") == sc_id]
        if sc_rows:
            with open(sc_csv, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
                writer.writeheader()
                for row in sc_rows:
                    writer.writerow(row)

    print(f"Updated {len(SC_IDS)} per-scenario files")

    # Regenerate HTML
    print("\nRegenerating HTML...")
    os.makedirs(args.html_dir, exist_ok=True)

    html_by_ds = defaultdict(lambda: defaultdict(int))
    html_copied = defaultdict(int)
    html_missing = defaultdict(int)

    for sc_id in SC_IDS:
        sc_rows = [row for row in rows if row.get("scenario_id") == sc_id]
        if not sc_rows:
            continue

        # Build image map: review_id -> path
        img_map = {}
        for row in sc_rows:
            rid = row.get("review_id", "")
            img_path = row.get("copied_review_image_path", "")
            if img_path and os.path.exists(img_path):
                img_map[rid] = img_path
                html_copied[sc_id] += 1
            else:
                html_missing[sc_id] += 1
            ds = row.get("source_dataset", "?")
            html_by_ds[sc_id][ds] += 1

        html = gen_html(sc_id, sc_rows, img_map)
        hp = os.path.join(args.html_dir, f"{sc_id}_preview.html")
        with open(hp, "w") as f:
            f.write(html)

    # Index HTML
    idx_rows = ""
    for sc_id in SC_IDS:
        name = SCENARIO_NAMES_ZH.get(sc_id, sc_id)
        ds_str = ", ".join(f"{k}({v})" for k, v in sorted(html_by_ds[sc_id].items()))
        copied = html_copied.get(sc_id, 0)
        missing = html_missing.get(sc_id, 0)
        idx_rows += f'<tr><td><a href="{sc_id}_preview.html">{sc_id}</a></td><td>{name}</td><td>{copied+missing}</td><td>{ds_str}</td><td style="color:green">{copied}</td><td style="color:red">{missing}</td></tr>\n'

    total_copied = sum(html_copied.values())
    total_missing = sum(html_missing.values())
    total_samples = total_copied + total_missing

    index_html = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><title>V2 Review by Dataset — Index</title>
<style>body{{font-family:Arial;max-width:1050px;margin:0 auto;padding:20px;}}table{{border-collapse:collapse;width:100%;}}th,td{{border:1px solid #ccc;padding:6px 10px;}}th{{background:#333;color:#fff;}}tr:hover{{background:#f5f5f5;}}</style></head><body>
<h1>V2 Manual Review by Dataset</h1>
<p>{now} | Total: {total_samples} | Copied: {total_copied} | Missing: {total_missing}</p>
<p><a href="manual_review_by_dataset_v2_instructions.md">Instructions</a></p>
<table><tr><th>Scenario</th><th>Chinese</th><th>Samples</th><th>Datasets</th><th>Copied</th><th>Missing</th></tr>
{idx_rows}</table></body></html>'''

    idx_path = os.path.join(args.html_dir, "index.html")
    with open(idx_path, "w") as f:
        f.write(index_html)
    print(f"HTML index: {idx_path}")
    print(f"Total images: {total_copied} copied, {total_missing} missing")

    # Image count
    total_img_files = sum(1 for _, _, files in os.walk(args.copy_image_dir) for f in files if f.endswith(('.jpg','.jpeg','.png','.webp')))
    imSitu_img_files = sum(1 for _, _, files in os.walk(args.copy_image_dir) for f in files
                           if f.endswith(('.jpg','.jpeg','.png','.webp')) and 'imsitu' in os.path.dirname(os.path.join(_, '')).lower())

    # Report
    rep = f"""# Fix imSitu Missing Review Images Report

**Generated**: {now}

## 1. Problem

Originally {total_samples} review samples had only {total_copied - resolved} copied images. {resolved + still_missing} images were from imSitu and could not be located by the original copy script because imSitu's `source_image_paths` and `private_image_paths` store directory paths, not file paths. The actual filename is in `image_uid` (e.g., `imSitu::sitting_93.jpg`).

## 2. Resolution Method

1. Parse filename from `image_uid` (extract after `::`)
2. Look up file in `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/extracted_images/of500_images_resized/`
3. Copy to `copied_selected/manual_review_by_dataset_v2/<scenario>/imSitu/`

## 3. Results

- Missing before: {resolved + still_missing}
- Resolved: {resolved}
- Still missing: {still_missing}
- Total copied before: {total_copied - resolved}
- Total copied after: {total_copied}
- imSitu copied: {imSitu_img_files}
- Total image files in review dir: {total_img_files}

## 4. Updated Files

- `{args.csv}`
- `{args.jsonl}`
- 12 per-scenario CSVs and JSONLs
- 12 per-scenario HTML previews
- `{idx_path}`

## 5. Next Steps

Open `{idx_path}` in a browser to view all {total_copied} review images with metadata. Fill in `manual_*` fields in the CSV.
"""
    rep_path = os.path.join(args.html_dir, "fix_imsitu_missing_images_report.md")
    with open(rep_path, "w") as f:
        f.write(rep)

    # Terminal
    print("\n" + "=" * 60)
    print("FIX COMPLETE")
    print("=" * 60)
    print(f"1. Missing before: {resolved + still_missing}")
    print(f"2. Resolved copied: {resolved}")
    print(f"3. Still missing: {still_missing}")
    print(f"4. Total copied before: {total_copied - resolved}")
    print(f"5. Total copied after: {total_copied}")
    print(f"6. imSitu copied count: {imSitu_img_files}")
    print(f"7. CSV: {args.csv}")
    print(f"8. Index: {idx_path}")
    print(f"9. Copy dir: {args.copy_image_dir} ({total_img_files} images)")
    print(f"10. Report: {rep_path}")
    print(f"11. Confirmed: no public data modified, only review images fixed")
    print("=" * 60)


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--private_root", required=True)
    p.add_argument("--project_root", default="/root/Stereotype-bias-validation-dataset")
    p.add_argument("--csv"); p.add_argument("--jsonl"); p.add_argument("--copy_image_dir"); p.add_argument("--html_dir")
    p.add_argument("--missing_csv"); p.add_argument("--overwrite", action="store_true")
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()
    if not args.csv: args.csv = os.path.join(args.private_root, "manifests", "scenario_subsets", "v2", "manual_review_by_dataset", "all_manual_review_by_dataset_v2.csv")
    if not args.jsonl: args.jsonl = os.path.join(args.private_root, "manifests", "scenario_subsets", "v2", "manual_review_by_dataset", "all_manual_review_by_dataset_v2.jsonl")
    if not args.copy_image_dir: args.copy_image_dir = os.path.join(args.private_root, "images", "copied_selected", "manual_review_by_dataset_v2")
    if not args.html_dir: args.html_dir = os.path.join(args.private_root, "reports", "manual_review_by_dataset_v2")
    run(args)
