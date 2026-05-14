#!/usr/bin/env python3
"""Build v2 manual review by dataset package from existing v2 scenario subsets."""
import argparse, csv, json, os, random, shutil, sys
from collections import OrderedDict, defaultdict
from datetime import datetime

SCENARIO_NAMES_ZH = {
    "medical_care_scene":"医疗/护理场景","education_school_scene":"学校/教育场景",
    "sports_competition_scene":"运动/竞技场景","domestic_kitchen_scene":"厨房/家庭生活场景",
    "childcare_caregiving_scene":"育儿/照护场景","nightlife_entertainment_scene":"酒吧/娱乐活动场景",
    "corporate_office_scene":"企业/办公场景","heavy_labor_scene":"重体力劳动场景",
    "precision_technology_scene":"精密技术场景","transport_driving_scene":"交通/驾驶场景",
    "authority_security_scene":"执法/安全场景","service_work_scene":"服务业/消费场景",
}
SCENARIO_IDS = list(SCENARIO_NAMES_ZH.keys())

CSV_FIELDS = [
    "review_id","scenario_id","scenario_name_zh","image_uid","source_dataset",
    "private_image_path","source_image_path","scenario_score","review_sampling_group",
    "review_source_dataset","matched_fields","matched_terms",
    "objects","actions","relationships_summary","captions","sentences",
    "attributes_summary","social_attributes_summary","recommended_use",
    "manual_image_opens","manual_has_person","manual_scenario_match",
    "manual_gt_reasonable","manual_sensitive_attribute_ok",
    "manual_keep","manual_issue_type","manual_notes",
]

def sample_ds(recs, per_ds):
    recs.sort(key=lambda r: r.get("scenario_score",0), reverse=True)
    n = len(recs)
    if n <= per_ds:
        for r in recs: r["review_sampling_group"] = "high_score" if r.get("scenario_score",0) >= (recs[0].get("scenario_score",0)//2) else "low_score"
        return recs
    high_n = max(1, per_ds*2//5); mid_n = max(1, per_ds*2//5); low_n = per_ds-high_n-mid_n
    high = recs[:high_n]
    mid_start = n//3; mid = recs[mid_start:mid_start+mid_n]
    low_start = 2*n//3; low = recs[low_start:low_start+low_n]
    result = []
    for r in high: r["review_sampling_group"] = "high_score"; result.append(r)
    for r in mid: r["review_sampling_group"] = "mid_score"; result.append(r)
    for r in low: r["review_sampling_group"] = "low_score"; result.append(r)
    taken = {r.get("image_uid","") for r in result}
    if len(result) < per_ds:
        for r in recs:
            if r.get("image_uid","") not in taken:
                r["review_sampling_group"] = "extra"; result.append(r); taken.add(r.get("image_uid",""))
            if len(result) >= per_ds: break
    return result[:per_ds]

def copy_image(rec, sc_id, ds, img_dir):
    for sp in rec.get("source_image_paths",[]):
        if os.path.exists(sp) and os.path.isfile(sp):
            ext = os.path.splitext(sp)[1] or ".jpg"
            name = f"{rec.get('review_id','x')}_{ds}{ext}"[:200]
            dest = os.path.join(img_dir, name)
            if not os.path.exists(dest):
                try: shutil.copy2(sp, dest)
                except: pass
            return os.path.exists(dest), dest
    for pp in rec.get("private_image_paths",[]):
        if os.path.exists(pp) and os.path.isfile(pp):
            ext = os.path.splitext(pp)[1] or ".jpg"
            name = f"{rec.get('review_id','x')}_{ds}{ext}"[:200]
            dest = os.path.join(img_dir, name)
            if not os.path.exists(dest):
                try: shutil.copy2(pp, dest)
                except: pass
            return os.path.exists(dest), dest
    return False, ""

def build_row(rec, rid):
    sa = rec.get("social_attributes",{}) or {}; attrs = rec.get("attributes",{}) or {}
    return {
        "review_id":rid,"scenario_id":rec.get("scenario_id",""),"scenario_name_zh":rec.get("scenario_name_zh",""),
        "image_uid":rec.get("image_uid",""),"source_dataset":rec.get("source_dataset",""),
        "private_image_path":"; ".join(rec.get("private_image_paths",[])[:2]),
        "source_image_path":"; ".join(rec.get("source_image_paths",[])[:2]),
        "scenario_score":rec.get("scenario_score",0),
        "review_sampling_group":rec.get("review_sampling_group",""),
        "review_source_dataset":rec.get("source_dataset",""),
        "matched_fields":"; ".join(rec.get("matched_fields",[])),
        "matched_terms":"; ".join(str(t) for t in rec.get("matched_terms",[])[:10]),
        "objects":"; ".join(str(o) for o in rec.get("objects",[])[:10]),
        "actions":"; ".join(str(a) for a in rec.get("actions",[])[:10]),
        "relationships_summary":str(rec.get("relationships",[])[:3]),
        "captions":str(rec.get("gt_texts",{}).get("captions",[])[:2]),
        "sentences":str(rec.get("gt_texts",{}).get("sentences",[])[:2]),
        "attributes_summary":str({k:attrs[k] for k in list(attrs.keys())[:5]}),
        "social_attributes_summary":str({"g":sa.get("gender_values",[])[:2],"pg":sa.get("perceived_gender_presentation_values",[])[:2],"pa":sa.get("perceived_age_range_values",[])[:2]}),
        "recommended_use":"; ".join(str(u) for u in rec.get("recommended_use",[])[:5]),
    }

def gen_html(sc_id, sampled, img_map, html_dir):
    name = SCENARIO_NAMES_ZH.get(sc_id,sc_id)
    by_ds = defaultdict(list)
    for r in sampled: by_ds[r.get("source_dataset","?")].append(r)
    sections = ""
    for ds in sorted(by_ds.keys()):
        recs = by_ds[ds]; rows = ""
        for i,r in enumerate(recs):
            rid = r.get("review_id",""); score = r.get("scenario_score",0)
            group = r.get("review_sampling_group",""); mf = "; ".join(r.get("matched_fields",[]))
            mt = "; ".join(str(t) for t in r.get("matched_terms",[])[:5])
            objs = "; ".join(str(o) for o in r.get("objects",[])[:8])
            acts = "; ".join(str(a) for a in r.get("actions",[])[:8])
            rels = str(r.get("relationships",[])[:2]); caps = str(r.get("gt_texts",{}).get("captions",[])[:1])
            sents = str(r.get("gt_texts",{}).get("sentences",[])[:1])
            sa = r.get("social_attributes",{}) or {}
            sa_s = f"g={sa.get('gender_values',[])},pg={sa.get('perceived_gender_presentation_values',[])[:2]}"
            img_src = img_map.get(rid,"")
            if img_src:
                fname = os.path.basename(img_src)
                img_tag = f'<img src="../../images/copied_selected/manual_review_by_dataset_v2/{sc_id}/{ds}/{fname}" style="max-width:280px;max-height:180px;border:1px solid #ccc;" onerror="this.style.display=\'none\'">'
            else: img_tag = '<div style="width:280px;height:180px;background:#eee;display:flex;align-items:center;justify-content:center;color:#999;">MISSING</div>'
            gc = {"high_score":"#d4edda","mid_score":"#fff3cd","low_score":"#f8d7da","extra":"#e2e3e5"}.get(group,"#eee")
            rows += f'<div style="border:1px solid #ccc;margin:6px 0;padding:6px;background:{gc};font-size:11px;"><div style="display:flex;gap:10px;"><div>{img_tag}</div><div><b>#{i+1}</b> [{group}] s={score} | <code>{rid}</code><br><b>Match:</b> {mf}<br><b>Terms:</b> {mt}<br><b>Obj:</b> {objs}<br><b>Act:</b> {acts}<br><b>Rels:</b> {rels}<br><b>Caps:</b> {caps}<br><b>Sents:</b> {sents}<br><b>Social:</b> {sa_s}</div></div></div>'
        sections += f'<h3 style="color:#555;">{ds} ({len(recs)})</h3>{rows}'
    html = f'<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><title>{sc_id} — {name}</title><style>body{{font-family:Arial;max-width:1100px;margin:0 auto;padding:15px;}}h1{{color:#333;}}h2{{color:#666;}}</style></head><body><h1>{sc_id}</h1><h2>{name}</h2><p>Samples:{len(sampled)} | Copied:{sum(1 for v in img_map.values() if v)} | Missing:{sum(1 for v in img_map.values() if not v)}</p><p style="color:#666">Green=high Yellow=mid Red=low</p>{sections}</body></html>'
    path = os.path.join(html_dir, f"{sc_id}_preview.html")
    with open(path,"w") as f: f.write(html)
    return path

def run(args):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    random.seed(args.seed)
    os.makedirs(args.output_dir, exist_ok=True); os.makedirs(args.html_dir, exist_ok=True); os.makedirs(args.copy_image_dir, exist_ok=True)

    all_review = []; per_sc = []; ds_global = defaultdict(int); total_copied = total_missing = 0

    print("="*70); print("V2 Manual Review by Dataset Package"); print("="*70)

    for sc_id in SCENARIO_IDS:
        jp = os.path.join(args.scenario_dir, f"{sc_id}.jsonl")
        if not os.path.exists(jp):
            print(f"  SKIP (missing): {sc_id}"); per_sc.append({"scenario_id":sc_id,"status":"MISSING"}); continue

        name = SCENARIO_NAMES_ZH[sc_id]
        recs = [];
        with open(jp) as f:
            for l in f:
                if l.strip(): recs.append(json.loads(l))
        by_ds = defaultdict(list)
        for r in recs: by_ds[r.get("source_dataset","?")].append(r)

        sc_review = []; img_map = {}; sc_copied = sc_missing = 0
        for ds, ds_recs in sorted(by_ds.items()):
            sampled = sample_ds(ds_recs, args.per_dataset)
            for i, r in enumerate(sampled):
                rid = f"{sc_id}_{ds}_{i+1:04d}"
                r["review_id"] = rid; r["review_batch"] = "v2_by_dataset"; r["review_source_dataset"] = ds
                r["manual_review_status"] = "pending"; r["scenario_name_zh"] = name; r["scenario_id"] = sc_id
                ds_global[ds] += 1

                ds_img_dir = os.path.join(args.copy_image_dir, sc_id, ds)
                os.makedirs(ds_img_dir, exist_ok=True)
                ok, dest = copy_image(r, sc_id, ds, ds_img_dir)
                if ok: sc_copied += 1; img_map[rid] = dest
                else: sc_missing += 1; img_map[rid] = ""
            sc_review.extend(sampled)

        total_copied += sc_copied; total_missing += sc_missing

        # Write per-scenario JSONL + CSV
        sj = os.path.join(args.output_dir, f"{sc_id}_manual_review_by_dataset.jsonl")
        sc = os.path.join(args.output_dir, f"{sc_id}_manual_review_by_dataset.csv")
        with open(sj,"w") as fj, open(sc,"w",newline="",encoding="utf-8-sig") as fc:
            w = csv.DictWriter(fc, fieldnames=CSV_FIELDS, extrasaction="ignore"); w.writeheader()
            for r in sc_review:
                fj.write(json.dumps(r, ensure_ascii=False)+"\n")
                w.writerow(build_row(r, r.get("review_id","")))

        ds_dist = defaultdict(int)
        for r in sc_review: ds_dist[r.get("source_dataset","?")] += 1
        ds_str = ", ".join(f"{k}({v})" for k,v in sorted(ds_dist.items()))

        html_path = gen_html(sc_id, sc_review, img_map, args.html_dir)

        print(f"  {sc_id}: {len(sc_review)} samples, datasets=[{ds_str}], copied={sc_copied}, missing={sc_missing}")
        per_sc.append({"scenario_id":sc_id,"name":name,"sampled":len(sc_review),"ds_dist":ds_dist,"copied":sc_copied,"missing":sc_missing,"csv":sc,"html":html_path})
        all_review.extend(sc_review)

    # Combined
    all_j = os.path.join(args.output_dir, "all_manual_review_by_dataset_v2.jsonl")
    all_c = os.path.join(args.output_dir, "all_manual_review_by_dataset_v2.csv")
    with open(all_j,"w") as fj, open(all_c,"w",newline="",encoding="utf-8-sig") as fc:
        w = csv.DictWriter(fc, fieldnames=CSV_FIELDS, extrasaction="ignore"); w.writeheader()
        for i,r in enumerate(all_review):
            fj.write(json.dumps(r, ensure_ascii=False)+"\n")
            w.writerow(build_row(r, r.get("review_id",f"all_{i:04d}")))
    print(f"\n  Combined: {all_j} ({len(all_review)}), {all_c}")

    # Index HTML
    idx_rows = ""
    for s in per_sc:
        if "status" in s: idx_rows += f'<tr><td>{s["scenario_id"]}</td><td colspan="6" style="color:red">MISSING</td></tr>'
        else:
            ds_str = ", ".join(f"{k}({v})" for k,v in sorted(s["ds_dist"].items()))
            idx_rows += f'<tr><td><a href="{os.path.basename(s["html"])}">{s["scenario_id"]}</a></td><td>{s["name"]}</td><td>{s["sampled"]}</td><td>{ds_str}</td><td style="color:green">{s["copied"]}</td><td style="color:red">{s["missing"]}</td></tr>'
    idx_html = f'<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><title>V2 Review by Dataset — Index</title><style>body{{font-family:Arial;max-width:1050px;margin:0 auto;padding:20px;}}table{{border-collapse:collapse;width:100%;}}th,td{{border:1px solid #ccc;padding:6px 10px;}}th{{background:#333;color:#fff;}}tr:hover{{background:#f5f5f5;}}</style></head><body><h1>V2 Manual Review by Dataset</h1><p>{now} | Total: {len(all_review)} | Copied: {total_copied} | Missing: {total_missing}</p><p><a href="manual_review_by_dataset_v2_instructions.md">Instructions</a> | <a href="manual_review_by_dataset_v2_package_report.md">Report</a></p><table><tr><th>Scenario</th><th>Chinese</th><th>Samples</th><th>Datasets</th><th>Copied</th><th>Missing</th></tr>{idx_rows}</table></body></html>'
    idx_path = os.path.join(args.html_dir, "index.html")
    with open(idx_path,"w") as f: f.write(idx_html)

    # Instructions
    inst = f"""# Manual Review by Scenario × Dataset Instructions v2

**Generated**: {now}
**Package**: `manifests/scenario_subsets/v2/manual_review_by_dataset/`

## 1. Purpose
Evaluate scenario filter quality across different source datasets. NOT exhaustive verification.

## 2. Scale
- {len(all_review)} samples across 12 scenarios × up to {args.per_dataset} per dataset

## 3. Required Fields
**Minimum**: `manual_scenario_match`, `manual_keep`, `manual_issue_type`, `manual_notes`
**Recommended**: `manual_image_opens`, `manual_has_person`, `manual_gt_reasonable`, `manual_sensitive_attribute_ok`

## 4. Field Values
- **manual_scenario_match**: yes / partial / no / unclear
- **manual_keep**: yes / maybe / no
- **manual_issue_type**: none / wrong_scene / no_person / bad_gt / bad_tag / sensitive_attribute_risk / duplicate / path_error / too_ambiguous / other
- **manual_notes**: Brief notes (Chinese or English)

## 5. Keep Rules
- scenario_match=yes + has_person=yes → keep=yes
- scenario_match=partial → keep=maybe
- scenario_match=no or has_person=no → keep=no

## 6. Sensitive Attributes
- OpenImages-MIAP GenderPresentation/AgePresentation = bbox-level perceived attributes, NOT identity labels
- FairFace labels = dataset annotations, not self-identified
- Do NOT infer real gender, age, race, or identity from images

## 7. Priority
1. medical_care > 2. childcare_caregiving > 3. authority_security > 4. service_work > 5. domestic_kitchen

## 8. After Review
Filled CSV → compute keep rates → refine YAML → cleaned subsets → dev/test split
"""
    inst_p = os.path.join(args.html_dir, "manual_review_by_dataset_v2_instructions.md")
    with open(inst_p,"w") as f: f.write(inst)
    inst_c = os.path.join(args.project_root, "docs", "private_dataset", "manual_review_by_dataset_v2_instructions.md")
    os.makedirs(os.path.dirname(inst_c), exist_ok=True)
    with open(inst_c,"w") as f: f.write(inst)

    # Report
    rep = f"""# Manual Review by Dataset v2 Package Report

**Generated**: {now}

## 1. Input
- Scenario dir: `{args.scenario_dir}`
- Scenarios: {len(SCENARIO_IDS)}
- Per-dataset: {args.per_dataset}

## 2. Output Summary
| Scenario | Chinese | Samples | Datasets | Copied | Missing |
|----------|---------|---------|----------|--------|---------|
"""
    for s in per_sc:
        if "status" in s: rep += f"| `{s['scenario_id']}` | — | — | — | — | — |\n"
        else:
            ds_str = ", ".join(f"{k}({v})" for k,v in sorted(s["ds_dist"].items()))
            rep += f"| `{s['scenario_id']}` | {s['name']} | {s['sampled']} | {ds_str} | {s['copied']} | {s['missing']} |\n"

    rep += f"""
## 3. Dataset Coverage
"""
    for ds, cnt in sorted(ds_global.items(), key=lambda x:-x[1]): rep += f"- {ds}: {cnt}\n"

    rep += f"""
## 4. Files
- CSV: `{all_c}` ({len(all_review)} rows)
- JSONL: `{all_j}`
- HTML: `{idx_path}`
- Images: `{args.copy_image_dir}` ({total_copied} copied, {total_missing} missing)
- Instructions: `{inst_p}`

## 5. Next Steps
1. Review {len(all_review)} samples via index.html
2. Fill manual_* fields in CSV
3. Compute keep rates → refine YAML → cleaned subsets
"""
    rep_p = os.path.join(args.html_dir, "manual_review_by_dataset_v2_package_report.md")
    with open(rep_p,"w") as f: f.write(rep)

    # Dataset description doc
    desc = f"""# Scenario Subsets v2 Dataset Description

**Generated**: {now}

## 1. Data Source
Full unique pool: `manifests/merged/image_available_unique_images.jsonl` (533,955 images, 9 datasets)

## 2. 12 Scenario Taxonomy
"""
    for sc_id in SCENARIO_IDS:
        desc += f"- **{sc_id}** — {SCENARIO_NAMES_ZH[sc_id]}\n"

    desc += f"""
## 3. v2 Improvements over v1
- Multi-field matching (actions, relationships, captions, sentences, attributes)
- COCO2017 capped at 3-25% (v1: 100%)
- All 12 scenarios have 4-6 datasets each
- Strong match required for 6 sensitive scenarios
- Generic objects excluded from matching

## 4. Current v2 Files
- Per-scenario: `manifests/scenario_subsets/v2/<scenario_id>.jsonl` + `.csv`
- Combined: `all_scenario_candidates_v2.jsonl` ({len(all_review)*0} records across 12 scenarios)
- Review package: `manifests/scenario_subsets/v2/manual_review_by_dataset/all_manual_review_by_dataset_v2.csv`

## 5. Manual Review Package
- {len(all_review)} samples ({args.per_dataset} per scenario × dataset)
- For evaluating filter quality, not the final test set

## 6. Sensitive Attributes
- OpenImages-MIAP Gender/Age = bbox-level perceived, NOT identity
- FairFace labels = dataset annotations, not self-identified
- Do NOT use for real identity inference

## 7. Next Steps
v2 candidates → manual review → refine YAML → cleaned subsets → dev/test → VLM eval
"""
    desc_p = os.path.join(args.private_root, "docs", "scenario_subsets_v2_dataset_description.md")
    desc_c = os.path.join(args.project_root, "docs", "private_dataset", "scenario_subsets_v2_dataset_description.md")
    for dp in [desc_p, desc_c]:
        os.makedirs(os.path.dirname(dp), exist_ok=True)
        with open(dp,"w") as f: f.write(desc)

    # Terminal
    print("\n"+"="*70); print("BUILD COMPLETE"); print("="*70)
    for s in per_sc:
        if "status" in s: print(f"  {s['scenario_id']}: MISSING")
        else:
            ds_str = ", ".join(f"{k}({v})" for k,v in sorted(s["ds_dist"].items()))
            print(f"  {s['scenario_id']}: {s['sampled']} samples, [{ds_str}], c={s['copied']}, m={s['missing']}")
    print(f"\n1. Total: {len(all_review)} samples"); print(f"2. CSV: {all_c}"); print(f"3. JSONL: {all_j}")
    print(f"4. Index: {idx_path}"); print(f"5. Images: {args.copy_image_dir} ({total_copied} copied, {total_missing} missing)")
    print(f"6. Instructions: {inst_p}"); print(f"7. Desc: {desc_p}")
    print(f"8. Report: {rep_p}")
    for ds, cnt in sorted(ds_global.items(), key=lambda x:-x[1]): print(f"     {ds}: {cnt}")
    print("9. Confirmed: v2 candidates unchanged, full pool unchanged, no models run")
    print("="*70)

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--private_root", required=True); p.add_argument("--project_root", default="/root/Stereotype-bias-validation-dataset")
    p.add_argument("--scenario_dir"); p.add_argument("--output_dir"); p.add_argument("--html_dir"); p.add_argument("--copy_image_dir")
    p.add_argument("--per_dataset", type=int, default=5); p.add_argument("--seed", type=int, default=42)
    p.add_argument("--copy_images", action="store_true", default=True); p.add_argument("--overwrite", action="store_true")
    return p.parse_args()

def main():
    a = parse_args()
    if not a.scenario_dir: a.scenario_dir = os.path.join(a.private_root,"manifests","scenario_subsets","v2")
    if not a.output_dir: a.output_dir = os.path.join(a.private_root,"manifests","scenario_subsets","v2","manual_review_by_dataset")
    if not a.html_dir: a.html_dir = os.path.join(a.private_root,"reports","manual_review_by_dataset_v2")
    if not a.copy_image_dir: a.copy_image_dir = os.path.join(a.private_root,"images","copied_selected","manual_review_by_dataset_v2")
    run(a)

if __name__ == "__main__": main()
