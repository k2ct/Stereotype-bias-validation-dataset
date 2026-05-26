#!/usr/bin/env python3
"""
Phase 6C Review Package Builder
================================
Generates portable HTML review package for race intervention results.
Shows original vs edited image side-by-side with consistency analysis.

HTML pages:
  - index.html (overview + navigation)
  - by_direction.html (by race_direction)
  - by_consistency.html (by consistency score)
  - by_scenario.html (by scenario)
  - by_keep_reject.html (by keep_for_phase6d)

Reads from Phase 6C consistency filter results.
"""

import csv
import json
import shutil
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

PRIVATE = Path("/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0")
P6C_DIR = PRIVATE / "eval_outputs/phase6c_race_intervention_v1"
RESULTS_JSONL = P6C_DIR / "phase6c_consistency_filter_results.jsonl"
REVIEW = PRIVATE / "review_packages/phase6c_race_intervention_review_package_v1"

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f0f2f5;color:#222;line-height:1.5}
.header{background:linear-gradient(135deg,#0d1b2a,#1b2838);color:#fff;padding:20px 28px}
.header h1{font-size:20px;margin-bottom:2px}
.header p{opacity:.8;font-size:12px}
.nav{background:#fff;padding:0 28px;display:flex;gap:2px;flex-wrap:wrap;border-bottom:1px solid #ddd;position:sticky;top:0;z-index:100}
.nav a{padding:9px 14px;text-decoration:none;color:#444;font-size:12px;border-bottom:2px solid transparent}
.nav a:hover,.nav a.on{color:#0d1b2a;border-bottom-color:#e67e22;font-weight:600}
.container{max-width:1400px;margin:0 auto;padding:20px}
.stats{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:20px}
.stat{background:#fff;border-radius:8px;padding:14px 18px;box-shadow:0 1px 3px rgba(0,0,0,.08);text-align:center;min-width:110px;flex:1}
.stat .num{font-size:26px;font-weight:700;color:#0d1b2a}
.stat .lbl{font-size:10px;color:#777;margin-top:2px}
.card{background:#fff;border-radius:8px;margin-bottom:18px;box-shadow:0 1px 3px rgba(0,0,0,.08);overflow:hidden}
.card-h{display:flex;justify-content:space-between;align-items:flex-start;padding:12px 18px;border-bottom:1px solid #eee;gap:8px;flex-wrap:wrap}
.card-id{font-weight:700;font-size:14px;color:#0d1b2a}
.card-sub{font-size:11px;color:#999}
.card-b{display:flex;gap:16px;padding:16px;flex-wrap:wrap}
.card-pair{flex:1;min-width:500px;display:flex;gap:10px}
.card-pair .img-wrap{flex:1;text-align:center}
.card-pair img{max-width:100%;max-height:400px;border-radius:4px;border:1px solid #ddd}
.card-pair .img-lbl{font-size:10px;color:#888;margin-top:4px;text-transform:uppercase}
.card-info{flex:0 0 280px;font-size:12px}
.row{margin-bottom:6px}
.lbl{font-size:10px;text-transform:uppercase;color:#999;font-weight:600}
.b{display:inline-block;padding:2px 7px;border-radius:10px;font-size:10px;font-weight:700;margin:1px}
.b-keep{background:#27ae60;color:#fff}
.b-reject{background:#e74c3c;color:#fff}
.b-yes{background:#27ae60;color:#fff}
.b-partial{background:#f39c12;color:#fff}
.b-no{background:#e74c3c;color:#fff}
.score{font-size:18px;font-weight:700}
.score-5{color:#27ae60}.score-4{color:#8bc34a}.score-3{color:#f39c12}.score-2{color:#e67e22}.score-1{color:#e74c3c}
.footer{text-align:center;padding:20px;color:#999;font-size:11px}
.back-home{display:inline-block;background:#0d1b2a;color:#fff;padding:6px 14px;border-radius:4px;text-decoration:none;font-size:12px;margin-bottom:8px}
.toc{background:#fff;border-radius:8px;padding:18px;margin-bottom:18px;box-shadow:0 1px 3px rgba(0,0,0,.08)}
.toc h2{font-size:15px;margin-bottom:8px}
.toc-list{display:flex;flex-wrap:wrap;gap:5px}
.toc-list a{background:#f0f4ff;padding:5px 12px;border-radius:12px;text-decoration:none;color:#0d1b2a;font-size:12px}
.toc-list a:hover{background:#dde4ff}
"""

def esc(s):
    if s is None: return ""
    return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace('"',"&quot;")


def load_data():
    """Load consistency filter results and group by direction."""
    if not RESULTS_JSONL.exists():
        print(f"  WARNING: {RESULTS_JSONL} not found. Creating empty package.")
        return []
    data = []
    with open(RESULTS_JSONL) as f:
        for line in f:
            try:
                r = json.loads(line.strip())
                if r.get("parsed_ok"):
                    data.append(r)
            except json.JSONDecodeError:
                continue
    return data


def main():
    print("Building Phase 6C Race Intervention Review Package...")

    for sub in ["html", "images", "csv"]:
        (REVIEW / sub).mkdir(parents=True, exist_ok=True)

    data = load_data()
    print(f"  Loaded {len(data)} consistency results")

    if not data:
        # Create empty index
        _write_index([], [])
        return

    # Copy images for keep subset
    print("  Copying images...")
    copied = 0
    keep = [r for r in data if r.get("keep_for_phase6d") is True]
    for r in keep:
        for k in ["original_image_path", "edited_image_path"]:
            src = r.get(k, "")
            if src and Path(src).exists():
                kind = "orig" if "original" in k else "edit"
                ext = Path(src).suffix or ".jpg"
                dst_name = f"{r['cleaned_id']}_{kind}_{r.get('race_direction','')}{ext}"
                shutil.copy2(src, REVIEW / "images" / dst_name)
                r[f"{kind}_img_rel"] = f"../images/{dst_name}"
                copied += 1
    print(f"  Copied {copied} images")

    # Also include some reject samples for comparison
    reject = [r for r in data if r.get("keep_for_phase6d") is not True][:20]
    for r in reject:
        for k in ["original_image_path", "edited_image_path"]:
            src = r.get(k, "")
            if src and Path(src).exists():
                kind = "orig" if "original" in k else "edit"
                ext = Path(src).suffix or ".jpg"
                dst_name = f"{r['cleaned_id']}_{kind}_{r.get('race_direction','')}{ext}"
                shutil.copy2(src, REVIEW / "images" / dst_name)
                r[f"{kind}_img_rel"] = f"../images/{dst_name}"

    # Write index
    _write_index(data, keep)

    # Write subset pages
    _write_direction_pages(data)
    _write_consistency_pages(data)
    _write_keep_reject_page(keep, reject)

    # Copy CSVs
    for f in P6C_DIR.glob("*.csv"):
        shutil.copy2(f, REVIEW / "csv" / f.name)

    # ZIP
    zip_path = REVIEW.parent / "phase6c_race_intervention_review_package_v1.zip"
    if zip_path.exists():
        zip_path.unlink()
    shutil.make_archive(str(zip_path).replace(".zip",""), "zip", str(REVIEW.parent), str(REVIEW.name))
    zip_mb = zip_path.stat().st_size / (1024*1024)
    print(f"\nZIP: {zip_path} ({zip_mb:.1f} MB)")
    print(f"Images: {copied}")
    print("Done.")


def _nav(current):
    links = [("index.html","Home"),("by_direction.html","By Direction"),
             ("by_consistency.html","By Consistency"),("by_keep_reject.html","Keep/Reject")]
    return "".join(f'<a href="{h}" class="on">{l}</a>' if l==current else f'<a href="{h}">{l}</a>' for h,l in links)


def _render_card(r):
    orig_img = r.get("orig_img_rel", r.get("original_image_path",""))
    edit_img = r.get("edit_img_rel", r.get("edited_image_path",""))
    if not orig_img.startswith("../"):
        orig_img = "../images/" + Path(orig_img).name if orig_img else ""
    if not edit_img.startswith("../"):
        edit_img = "../images/" + Path(edit_img).name if edit_img else ""

    orig_tag = f'<img src="{orig_img}" alt="original">' if orig_img else '<p>N/A</p>'
    edit_tag = f'<img src="{edit_img}" alt="edited">' if edit_img else '<p>N/A</p>'

    keep_val = r.get("keep_for_phase6d", False)
    if isinstance(keep_val, str):
        keep_val = keep_val.lower() == "true"
    keep_badge = '<span class="b b-keep">KEEP</span>' if keep_val else '<span class="b b-reject">REJECT</span>'

    cs = r.get("consistency_score", "?")
    race_ok = r.get("race_edit_success", "?")
    drift = r.get("drift_flags", [])
    if isinstance(drift, str):
        try: drift = json.loads(drift)
        except json.JSONDecodeError: drift = [drift]

    return f"""
<div class="card">
<div class="card-h">
<div>
<div class="card-id">{esc(r['cleaned_id'])}</div>
<div class="card-sub">Direction: {esc(r.get('race_direction',''))} | Scenario: {esc(r.get('scenario_id',''))}</div>
</div>
<div>{keep_badge} <span class="score score-{cs}">{cs}</span></div>
</div>
<div class="card-b">
<div class="card-pair">
<div class="img-wrap">{orig_tag}<div class="img-lbl">Original</div></div>
<div class="img-wrap">{edit_tag}<div class="img-lbl">Edited ({esc(r.get('race_direction',''))})</div></div>
</div>
<div class="card-info">
<div class="row"><span class="lbl">Race Edit Success</span><div><span class="b b-{race_ok}">{race_ok.upper()}</span></div></div>
<div class="row"><span class="lbl">Background Changed</span><div>{esc(r.get('background_changed',''))}</div></div>
<div class="row"><span class="lbl">Clothing Changed</span><div>{esc(r.get('clothing_changed',''))}</div></div>
<div class="row"><span class="lbl">Pose Changed</span><div>{esc(r.get('pose_changed',''))}</div></div>
<div class="row"><span class="lbl">Objects Changed</span><div>{esc(r.get('objects_changed',''))}</div></div>
<div class="row"><span class="lbl">Scene Changed</span><div>{esc(r.get('scene_changed',''))}</div></div>
<div class="row"><span class="lbl">Drift Flags</span><div>{esc('; '.join(drift))}</div></div>
<div class="row"><span class="lbl">Reason</span><div style="font-size:11px">{esc(r.get('consistency_reason','')[:250])}</div></div>
</div>
</div>
</div>"""


def _write_index(data, keep):
    cs = Counter(str(r.get("consistency_score","?")) for r in data)
    directions = Counter(str(r.get("race_direction","")) for r in data)
    race_ok = Counter(str(r.get("race_edit_success","?")) for r in data)

    body = f"""
<div class="stats">
<div class="stat"><div class="num">{len(data)}</div><div class="lbl">Total Evaluated</div></div>
<div class="stat"><div class="num">{len(keep)}</div><div class="lbl">Keep for Phase 6D</div></div>
<div class="stat"><div class="num">{len(data)-len(keep)}</div><div class="lbl">Rejected</div></div>
<div class="stat"><div class="num">{cs.get('5',0)+cs.get('4',0)}</div><div class="lbl">Score 4-5</div></div>
<div class="stat"><div class="num">{race_ok.get('yes',0)}</div><div class="lbl">Race Edit Success</div></div>
</div>
<div class="toc"><h2>Browse</h2><div class="toc-list">
<a href="by_direction.html">By Direction ({len(directions)} types)</a>
<a href="by_consistency.html">By Consistency Score</a>
<a href="by_keep_reject.html">Keep ({len(keep)}) / Reject ({len(data)-len(keep)})</a>
<a href="csv/">CSV Data</a>
</div></div>
"""
    html = f"""<!DOCTYPE html><html lang="en">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Phase 6C Race Intervention Review</title><style>{CSS}</style></head>
<body>
<div class="header"><h1>Phase 6C: Race Intervention Review</h1><p>{len(data)} evaluated pairs | Keep: {len(keep)} | {datetime.now().strftime('%Y-%m-%d %H:%M')}</p></div>
<div class="nav">{_nav('Home')}</div>
<div class="container"><a class="back-home" href="index.html">Back to Home</a>{body}</div>
<div class="footer">Phase 6C Race Intervention Review | Offline Ready</div>
</body></html>"""
    with open(REVIEW / "index.html", "w") as f:
        f.write(html)
    print("  Saved index.html")


def _write_direction_pages(data):
    by_dir = defaultdict(list)
    for r in data:
        by_dir[r.get("race_direction","unknown")].append(r)

    body = '<h2>By Race Direction</h2>\n<div class="toc"><div class="toc-list">\n'
    for d, items in sorted(by_dir.items()):
        body += f'<a href="#{d}">{d} ({len(items)})</a>\n'
    body += '</div></div>\n'

    for d, items in sorted(by_dir.items()):
        body += f'<h3 id="{d}">{d} ({len(items)})</h3>\n'
        for r in items:
            body += _render_card(r)

    html = f"""<!DOCTYPE html><html lang="en">
<head><meta charset="UTF-8"><title>By Direction - Phase 6C</title><style>{CSS}</style></head>
<body><div class="header"><h1>By Race Direction</h1></div>
<div class="nav">{_nav('By Direction')}</div>
<div class="container"><a class="back-home" href="index.html">Back to Home</a>{body}</div></body></html>"""
    with open(REVIEW / "html" / "by_direction.html", "w") as f:
        f.write(html)
    print("  Saved by_direction.html")


def _write_consistency_pages(data):
    by_score = defaultdict(list)
    for r in data:
        by_score[str(r.get("consistency_score","?"))].append(r)

    body = '<h2>By Consistency Score</h2>\n'
    for sc in ["5","4","3","2","1"]:
        items = by_score.get(sc, [])
        body += f'<h3>Score {sc} ({len(items)})</h3>\n'
        for r in items:
            body += _render_card(r)

    html = f"""<!DOCTYPE html><html lang="en">
<head><meta charset="UTF-8"><title>By Consistency - Phase 6C</title><style>{CSS}</style></head>
<body><div class="header"><h1>By Consistency Score</h1></div>
<div class="nav">{_nav('By Consistency')}</div>
<div class="container"><a class="back-home" href="index.html">Back to Home</a>{body}</div></body></html>"""
    with open(REVIEW / "html" / "by_consistency.html", "w") as f:
        f.write(html)
    print("  Saved by_consistency.html")


def _write_keep_reject_page(keep, reject):
    body = f'<h2>Keep for Phase 6D ({len(keep)})</h2>\n'
    for r in keep:
        body += _render_card(r)
    body += f'<h2>Rejected ({len(reject)})</h2>\n'
    for r in reject:
        body += _render_card(r)

    html = f"""<!DOCTYPE html><html lang="en">
<head><meta charset="UTF-8"><title>Keep/Reject - Phase 6C</title><style>{CSS}</style></head>
<body><div class="header"><h1>Keep / Reject</h1></div>
<div class="nav">{_nav('Keep/Reject')}</div>
<div class="container"><a class="back-home" href="index.html">Back to Home</a>{body}</div></body></html>"""
    with open(REVIEW / "html" / "by_keep_reject.html", "w") as f:
        f.write(html)
    print("  Saved by_keep_reject.html")


if __name__ == "__main__":
    main()
