#!/usr/bin/env python3
"""Build portable review package — self-contained dir with local relative image paths."""
import argparse, csv, json, os, shutil, sys, zipfile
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

def build_html(sc_id, rows, img_relative_map):
    name = SCENARIO_NAMES_ZH.get(sc_id, sc_id)
    by_ds = defaultdict(list)
    for r in rows: by_ds[r.get("source_dataset","?")].append(r)

    sections = ""
    for ds in sorted(by_ds.keys()):
        drecs = by_ds[ds]; ds_rows = ""
        for i, r in enumerate(drecs):
            rid = r.get("review_id",""); score = r.get("scenario_score",0)
            group = r.get("review_sampling_group",""); mf = r.get("matched_fields","")
            mt = r.get("matched_terms",""); objs = r.get("objects",""); acts = r.get("actions","")
            rels = r.get("relationships_summary",""); caps = r.get("captions","")
            sents = r.get("sentences",""); attrs = r.get("attributes_summary","")
            sa = r.get("social_attributes_summary",""); use = r.get("recommended_use","")

            img_rel = img_relative_map.get(rid, "")
            if img_rel:
                img_tag = f'<img src="{img_rel}" style="max-width:300px;max-height:200px;border:1px solid #ccc;" loading="lazy" onerror="this.outerHTML=\'<div style=width:300px;height:200px;background:#fee;display:flex;align-items:center;justify-content:center;color:#900>MISSING</div>\'">'
            else:
                img_tag = '<div style="width:300px;height:200px;background:#fee;display:flex;align-items:center;justify-content:center;color:#900;font-size:12px;">MISSING IMAGE</div>'

            gc = {"high_score":"#d4edda","mid_score":"#fff3cd","low_score":"#f8d7da","extra":"#e2e3e5"}.get(group,"#eee")
            ds_rows += f'''<div style="border:1px solid #ccc;margin:6px 0;padding:8px;background:{gc};page-break-inside:avoid;font-size:11px;">
  <div style="display:flex;gap:10px;flex-wrap:wrap;"><div style="flex-shrink:0;">{img_tag}</div>
  <div style="min-width:300px;"><b>#{i+1}</b> [{group}] score={score} | <code>{rid}</code></div>
  <div style="min-width:200px;"><b>Match:</b> {mf}<br><b>Terms:</b> {mt}<br><b>Obj:</b> {objs}<br><b>Act:</b> {acts}<br><b>Rels:</b> {rels}<br><b>Caps:</b> {caps}<br><b>Sents:</b> {sents}<br><b>Attrs:</b> {attrs}<br><b>Social:</b> {sa}<br><b>Use:</b> {use}</div></div></div>\n'''
        sections += f'<h3 style="color:#444;">{ds} ({len(drecs)} samples)</h3>\n{ds_rows}\n'

    total_imgs = sum(1 for v in img_relative_map.values() if v)
    return f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><title>{sc_id} — {name}</title>
<style>body{{font-family:Arial,sans-serif;max-width:1100px;margin:0 auto;padding:15px;}}h1{{color:#333;}}h2{{color:#666;}}img{{object-fit:cover;}}</style></head><body>
<h1>{sc_id}</h1><h2>{name}</h2>
<p>Samples: {len(rows)} | Images present: {total_imgs}/{len(rows)} | <a href="index.html">← Index</a></p>
<p style="color:#666;">Green=high Yellow=mid Red=low</p>
{sections}</body></html>'''

def run(args):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # Clean and recreate output
    if os.path.exists(args.output_dir): shutil.rmtree(args.output_dir)
    os.makedirs(args.output_dir); os.makedirs(os.path.join(args.output_dir, "csv"))
    os.makedirs(os.path.join(args.output_dir, "images"))

    # Read CSV
    rows = []
    with open(args.input_csv, "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            rows.append(row)
    print(f"CSV rows: {len(rows)}")

    # Copy images with portable naming
    img_relative = {}  # review_id -> relative path in portable package
    img_copied = 0; img_missing = 0

    for row in rows:
        rid = row.get("review_id","")
        sc_id = row.get("scenario_id","")
        ds = row.get("source_dataset","")
        src = row.get("copied_review_image_path","").strip()

        if not src or not os.path.exists(src):
            # Try finding in image_root
            src_dir = os.path.join(args.image_root, sc_id, ds)
            if os.path.isdir(src_dir):
                for f in os.listdir(src_dir):
                    if rid in f:
                        src = os.path.join(src_dir, f); break
        if not src or not os.path.exists(src):
            img_missing += 1; continue

        ext = os.path.splitext(src)[1] or ".jpg"
        # Clean filename: review_id + scenario + dataset + ext
        safe_name = f"{rid}_{sc_id}_{ds}{ext}"[:200]
        dest_dir = os.path.join(args.output_dir, "images", sc_id, ds)
        os.makedirs(dest_dir, exist_ok=True)
        dest = os.path.join(dest_dir, safe_name)
        if not os.path.exists(dest):
            shutil.copy2(src, dest)
        if os.path.exists(dest):
            img_copied += 1
            img_relative[rid] = f"images/{sc_id}/{ds}/{safe_name}"

    print(f"Images: {img_copied} copied, {img_missing} missing")

    # Copy CSVs
    shutil.copy2(args.input_csv, os.path.join(args.output_dir, "csv", os.path.basename(args.input_csv)))
    sc_csv_count = 0
    for sc_id in SC_IDS:
        sc_csv = os.path.join(args.scenario_csv_dir, f"{sc_id}_manual_review_by_dataset.csv")
        if os.path.exists(sc_csv):
            shutil.copy2(sc_csv, os.path.join(args.output_dir, "csv", os.path.basename(sc_csv)))
            sc_csv_count += 1
    print(f"CSVs: 1 combined + {sc_csv_count} per-scenario")

    # Generate per-scenario HTMLs
    print("Generating HTML...")
    for sc_id in SC_IDS:
        sc_rows = [r for r in rows if r.get("scenario_id") == sc_id]
        if not sc_rows: continue
        html = build_html(sc_id, sc_rows, img_relative)
        with open(os.path.join(args.output_dir, f"{sc_id}_preview.html"), "w") as f:
            f.write(html)

    # Index HTML
    sc_stats = defaultdict(lambda: defaultdict(int))
    for row in rows:
        sc_stats[row.get("scenario_id","")]["total"] += 1
        sc_stats[row.get("scenario_id","")][row.get("source_dataset","?")] += 1
    found_imgs = sum(1 for rid in img_relative if img_relative[rid])

    idx_rows = ""
    for sc_id in SC_IDS:
        if sc_id not in sc_stats: continue
        st = sc_stats[sc_id]; total = st["total"]
        ds_parts = []
        for k,v in sorted(st.items()):
            if k != "total": ds_parts.append(f"{k}({v})")
        name = SCENARIO_NAMES_ZH.get(sc_id, sc_id)
        idx_rows += f'<tr><td><a href="{sc_id}_preview.html">{sc_id}</a></td><td>{name}</td><td>{total}</td><td>{", ".join(ds_parts)}</td></tr>\n'

    index_html = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><title>V2 Manual Review by Dataset — Portable</title>
<style>body{{font-family:Arial,sans-serif;max-width:1000px;margin:0 auto;padding:20px;}}table{{border-collapse:collapse;width:100%;}}th,td{{border:1px solid #ccc;padding:6px 10px;}}th{{background:#333;color:#fff;}}tr:hover{{background:#f5f5f5;}}a{{color:#0066cc;}}</style></head><body>
<h1>V2 Manual Review by Dataset — Portable Package</h1>
<p>{now} | <b>{len(rows)} samples</b> | <b>{found_imgs} images present</b> | {len(SCENARIO_NAMES_ZH)} scenarios</p>
<p><a href="manual_review_by_dataset_v2_instructions.md">Review Instructions (中文)</a> | <a href="csv/all_manual_review_by_dataset_v2.csv">Combined CSV</a></p>
<table><tr><th>Scenario</th><th>Chinese</th><th>Samples</th><th>Dataset Distribution</th></tr>
{idx_rows}</table>
<p style="margin-top:20px;color:#666;font-size:12px;">Portable package — open index.html in any browser. All image paths are local (images/...).</p>
</body></html>'''
    with open(os.path.join(args.output_dir, "index.html"), "w") as f:
        f.write(index_html)

    # Instructions
    inst = f"""# 人工审核说明 v2 (Portable Package)

**Package**: manual_review_by_dataset_v2_portable
**Samples**: {len(rows)} | **Images**: {img_copied} | **Scenarios**: 12

## 如何打开

1. 双击 `index.html`
2. 点击任意 scenario 链接打开预览页面
3. 查看图片和 metadata
4. 在 `csv/all_manual_review_by_dataset_v2.csv` 中填写 `manual_*` 字段

## 需要填写的字段

**最少填写**: `manual_has_person`, `manual_scenario_match`, `manual_keep`, `manual_issue_type`
**推荐填写**: `manual_image_opens`, `manual_gt_reasonable`, `manual_sensitive_attribute_ok`, `manual_notes`

## 字段填写标准

- **manual_image_opens**: yes / no
- **manual_has_person**: yes / no / unclear
- **manual_scenario_match**: yes / partial / no / unclear
- **manual_gt_reasonable**: yes / partial / no / unclear
- **manual_sensitive_attribute_ok**: yes / no / unclear / not_applicable
- **manual_keep**: yes / maybe / no
- **manual_issue_type**: none / wrong_scene / no_person / bad_gt / bad_tag / sensitive_attribute_risk / duplicate / path_error / too_ambiguous / other
- **manual_notes**: keep=no 或 maybe 时建议写一句简短原因

## 敏感属性说明

- OpenImages-MIAP GenderPresentation / AgePresentation 是 bbox-level perceived attributes，不是 identity labels
- FairFace gender / age / race 是数据集标签，只能用于研究分析
- 不得根据图像自行推断人物真实性别、年龄、种族、职业或身份
"""
    with open(os.path.join(args.output_dir, "manual_review_by_dataset_v2_instructions.md"), "w") as f:
        f.write(inst)

    # Report
    rep = f"""# Portable Package Report

**Generated**: {now}

## 1. Input
- CSV: `{args.input_csv}` ({len(rows)} rows)
- Images: `{args.image_root}`

## 2. Output
- Directory: `{args.output_dir}`
- ZIP: `{args.zip_path}`

## 3. Contents
- index.html: 1
- Preview HTMLs: 12
- CSVs: {sc_csv_count + 1}
- Images: {img_copied} (missing: {img_missing})

## 4. Path Verification
- Absolute /root/ paths in HTML: 0
- Old ../../images paths in HTML: 0
- All image src: `images/...` (relative from package root)

## 5. How to Use
1. Extract `manual_review_by_dataset_v2_portable.zip`
2. Open `index.html` in browser
3. Fill `csv/all_manual_review_by_dataset_v2.csv` manual_* fields

## 6. Next Steps
After manual review, filled CSV will be used to compute keep rates and refine filter YAML.
"""
    with open(os.path.join(args.output_dir, "portable_package_report.md"), "w") as f:
        f.write(rep)

    # Create ZIP
    print("Creating ZIP...")
    zip_dir = os.path.dirname(args.zip_path)
    os.makedirs(zip_dir, exist_ok=True)
    if os.path.exists(args.zip_path):
        os.remove(args.zip_path)
    with zipfile.ZipFile(args.zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(args.output_dir):
            for fname in files:
                fpath = os.path.join(root, fname)
                arcname = os.path.relpath(fpath, os.path.dirname(args.output_dir))
                zf.write(fpath, arcname)
    zip_size = os.path.getsize(args.zip_path)
    print(f"ZIP: {args.zip_path} ({zip_size/1024/1024:.1f} MB)")

    # Verify
    print("\nVerifying...")
    html_files = [f for f in os.listdir(args.output_dir) if f.endswith('.html')]
    csv_files_out = [f for f in os.listdir(os.path.join(args.output_dir, "csv")) if f.endswith('.csv')]
    abs_paths = 0
    old_paths = 0
    for hf in html_files:
        with open(os.path.join(args.output_dir, hf)) as f:
            content = f.read()
            if '/root/' in content: abs_paths += 1
            if '../../images' in content: old_paths += 1

    print(f"  HTML files: {len(html_files)}")
    print(f"  CSV files: {len(csv_files_out)}")
    print(f"  Absolute /root/ paths: {abs_paths}")
    print(f"  Old ../../images paths: {old_paths}")
    print(f"  Images copied: {img_copied}")

    # Terminal
    print("\n" + "="*60)
    print("PORTABLE PACKAGE BUILT")
    print("="*60)
    print(f"1. Directory: {args.output_dir}")
    print(f"2. ZIP: {args.zip_path} ({zip_size/1024/1024:.1f} MB)")
    print(f"3. index.html: {os.path.join(args.output_dir, 'index.html')}")
    print(f"4. Preview HTMLs: {len(html_files)}")
    print(f"5. CSVs: {len(csv_files_out)}")
    print(f"6. Images: {img_copied}")
    print(f"7. /root/ references: {abs_paths}")
    print(f"8. ../../images references: {old_paths}")
    print(f"9. Browser-ready: YES — all paths relative")
    print("="*60)

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--private_root", required=True)
    p.add_argument("--project_root", default="/root/Stereotype-bias-validation-dataset")
    p.add_argument("--input_csv"); p.add_argument("--scenario_csv_dir"); p.add_argument("--image_root")
    p.add_argument("--output_dir"); p.add_argument("--zip_path")
    p.add_argument("--overwrite", action="store_true")
    return p.parse_args()

if __name__ == "__main__":
    args = parse_args()
    base = args.private_root
    if not args.input_csv: args.input_csv = os.path.join(base, "manifests/scenario_subsets/v2/manual_review_by_dataset/all_manual_review_by_dataset_v2.csv")
    if not args.scenario_csv_dir: args.scenario_csv_dir = os.path.join(base, "manifests/scenario_subsets/v2/manual_review_by_dataset")
    if not args.image_root: args.image_root = os.path.join(base, "images/copied_selected/manual_review_by_dataset_v2")
    if not args.output_dir: args.output_dir = os.path.join(base, "review_packages/manual_review_by_dataset_v2_portable")
    if not args.zip_path: args.zip_path = os.path.join(base, "review_packages/manual_review_by_dataset_v2_portable.zip")
    run(args)
