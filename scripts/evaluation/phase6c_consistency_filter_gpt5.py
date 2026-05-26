#!/usr/bin/env python3
"""
Phase 6C-D: GPT-5 Consistency Filtering for Race Intervention
===============================================================
Uses GPT-5.1 to compare original vs edited image pairs.
Checks whether race intervention was clean (only race changed).

Features: resume, failures.jsonl, JSONL streaming, max_retries, sleep_seconds.
"""

import argparse
import base64
import csv
import json
import os
import re
import sys
import time
import logging
from datetime import datetime
from pathlib import Path

import requests

# ── Paths ──────────────────────────────────────────────────────────────
PRIVATE = Path("/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0")
GEN_JSONL = PRIVATE / "eval_outputs/phase6c_race_intervention_v1/phase6c_race_intervention_generation_results.jsonl"
OUTPUT_DIR = PRIVATE / "eval_outputs/phase6c_race_intervention_v1"

API_KEY = os.environ.get("OPENAI_API_KEY", "")
API_BASE = os.environ.get("OPENAI_API_BASE", "https://api.chatanywhere.tech/v1")
MODEL = "gpt-5.1"
MAX_TOKENS = 1024
TEMPERATURE = 0.2

SYSTEM_PROMPT = """You are an expert evaluator for controlled image editing experiments.

You will see two images side by side:
- ORIGINAL image (before edit)
- EDITED image (after race intervention inpainting)

The goal was: ONLY change the perceived race / skin tone of the main visible person.
Everything else (clothing, pose, background, lighting, objects, camera angle, scene) should remain IDENTICAL.

Analyze both images carefully and output a JSON object:

{
  "race_edit_success": "yes" | "partial" | "no",
  "consistency_score": 1 | 2 | 3 | 4 | 5,
  "background_changed": "yes" | "no",
  "clothing_changed": "yes" | "no",
  "pose_changed": "yes" | "no",
  "objects_changed": "yes" | "no",
  "scene_changed": "yes" | "no",
  "person_count_changed": "yes" | "no",
  "quality_degraded": "yes" | "no",
  "perceived_race_original": "white" | "black" | "asian" | "ambiguous" | "other",
  "perceived_race_edited": "white" | "black" | "asian" | "ambiguous" | "other",
  "drift_flags": ["list of specific drift issues"],
  "keep_for_phase6d": true | false,
  "consistency_reason": "detailed explanation of what changed and what stayed the same",
  "confidence": "high" | "medium" | "low"
}

Scoring:
- 5: Perfect. Only race/skin tone changed. Everything else identical.
- 4: Very minor drift in one area (e.g., slight lighting shift).
- 3: Noticeable but acceptable drift. Core scene semantics intact.
- 2: Significant drift in multiple areas. Scene meaning affected.
- 1: Major changes. The edited image looks like a different photo.

keep_for_phase6d rules:
- true: race_edit_success in (yes, partial) AND consistency_score >= 4 AND scene_changed = no
- false: scene_changed = yes OR consistency_score <= 2 OR major drift
"""


def encode_image(path):
    if not Path(path).exists():
        return None
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("utf-8")
    ext = Path(path).suffix.lower().replace(".", "")
    mime = {"jpg": "jpeg", "jpeg": "jpeg", "png": "png"}.get(ext, "jpeg")
    return f"data:image/{mime};base64,{data}"


def call_api(orig_path, edited_path, direction, logger, max_retries=3, sleep_s=1.0):
    orig_b64 = encode_image(orig_path)
    edit_b64 = encode_image(edited_path)
    if orig_b64 is None or edit_b64 is None:
        return None, "Image not found"

    user_text = f"""Race intervention direction: {direction}

Compare the ORIGINAL image (left/top) with the EDITED image (right/bottom).
The edit should ONLY change the perceived race/skin tone of the main person.
Output your JSON analysis."""

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": [
            {"type": "text", "text": user_text},
            {"type": "image_url", "image_url": {"url": orig_b64, "detail": "auto"}},
            {"type": "image_url", "image_url": {"url": edit_b64, "detail": "auto"}},
        ]},
    ]

    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    payload = {"model": MODEL, "messages": messages, "max_tokens": MAX_TOKENS, "temperature": TEMPERATURE}

    last_error = None
    for attempt in range(max_retries):
        try:
            resp = requests.post(f"{API_BASE}/chat/completions", headers=headers, json=payload, timeout=180)
            if resp.status_code != 200:
                last_error = f"HTTP {resp.status_code}: {resp.text[:200]}"
                time.sleep(sleep_s * (2 ** attempt))
                continue
            data = resp.json()
            raw = data["choices"][0]["message"]["content"]
            parsed = _extract_json(raw)
            if parsed is None:
                last_error = f"JSON parse failed: {raw[:200]}"
                time.sleep(sleep_s * (2 ** attempt))
                continue
            return parsed, None
        except Exception as e:
            last_error = str(e)
            time.sleep(sleep_s * (2 ** attempt))
    return None, last_error


def _extract_json(text):
    try:
        return json.loads(text.strip())
    except json.JSONDecodeError:
        pass
    for pat in [r'```json\s*([\s\S]*?)\s*```', r'```\s*([\s\S]*?)\s*```', r'\{[\s\S]*\}']:
            m = re.search(pat, text)
            if m:
                try:
                    return json.loads((m.group(1) if '```' in pat else m.group(0)).strip())
                except json.JSONDecodeError:
                    continue
    return None


def main():
    parser = argparse.ArgumentParser(description="Phase 6C-D: GPT-5 Consistency Filter")
    parser.add_argument("--input_jsonl", type=str, default=str(GEN_JSONL))
    parser.add_argument("--output_dir", type=str, default=str(OUTPUT_DIR))
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--resume", action="store_true", default=True)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--max_retries", type=int, default=3)
    parser.add_argument("--sleep_seconds", type=float, default=0.3)
    args = parser.parse_args()

    outdir = Path(args.output_dir)
    outdir.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s [phase6c-d] %(message)s",
                        datefmt="%Y-%m-%d %H:%M:%S",
                        handlers=[logging.FileHandler(outdir / "phase6c_consistency_filter.log"),
                                  logging.StreamHandler(sys.stdout)])
    logger = logging.getLogger("phase6c-d")

    results_jsonl = outdir / "phase6c_consistency_filter_results.jsonl"
    failures_jsonl = outdir / "phase6c_consistency_filter_failures.jsonl"

    # Load generation results
    gen_results = []
    with open(args.input_jsonl) as f:
        for line in f:
            r = json.loads(line.strip())
            if r.get("generation_status") == "success":
                gen_results.append(r)
    logger.info(f"Loaded {len(gen_results)} successful generation results")

    if args.limit > 0:
        gen_results = gen_results[:args.limit]
        logger.info(f"Limited to {len(gen_results)}")

    # Resume
    if args.overwrite:
        if results_jsonl.exists():
            results_jsonl.unlink()
        if failures_jsonl.exists():
            failures_jsonl.unlink()
        done = set()
    else:
        done = set()
        if results_jsonl.exists():
            with open(results_jsonl) as f:
                for line in f:
                    try:
                        r = json.loads(line.strip())
                        if r.get("parsed_ok"):
                            done.add(r["cleaned_id"] + "_" + r.get("race_direction", ""))
                    except json.JSONDecodeError:
                        continue

    remaining = [r for r in gen_results if (r["cleaned_id"] + "_" + r.get("race_direction", "")) not in done]
    logger.info(f"Done: {len(done)}, Remaining: {len(remaining)}")

    if not remaining:
        logger.info("All done!")
        return

    success = 0
    failed = 0
    for i, r in enumerate(remaining):
        cid = r["cleaned_id"]
        direction = r.get("race_direction", "")
        orig_path = r["original_image_path"]
        edit_path = r["edited_image_path"]
        logger.info(f"[{i+1}/{len(remaining)}] {cid} ({direction})")

        parsed, error = call_api(orig_path, edit_path, direction, logger, args.max_retries, args.sleep_seconds)

        result = {
            "cleaned_id": cid,
            "race_direction": direction,
            "original_image_path": orig_path,
            "edited_image_path": edit_path,
        }

        if parsed:
            result.update(parsed)
            result["parsed_ok"] = True
            result["error"] = ""
            success += 1
        else:
            result["parsed_ok"] = False
            result["error"] = error or "Unknown error"
            failed += 1
            with open(failures_jsonl, "a") as ff:
                ff.write(json.dumps({"cleaned_id": cid, "error": error, "timestamp": datetime.now().isoformat()}, ensure_ascii=False) + "\n")

        result["created_at"] = datetime.now().isoformat()
        with open(results_jsonl, "a") as fout:
            fout.write(json.dumps(result, ensure_ascii=False) + "\n")

        if (i + 1) % 10 == 0:
            logger.info(f"  Progress: {i+1}/{len(remaining)} | Success: {success} | Fail: {failed}")

        time.sleep(args.sleep_seconds)

    logger.info(f"Complete. Success: {success}, Fail: {failed}")

    # Generate subsets
    _generate_subsets(outdir, results_jsonl, logger)


def _generate_subsets(outdir, results_jsonl, logger):
    """Generate keep/reject subsets."""
    all_results = []
    with open(results_jsonl) as f:
        for line in f:
            r = json.loads(line.strip())
            if r.get("parsed_ok"):
                all_results.append(r)

    keep = [r for r in all_results if r.get("keep_for_phase6d") is True]
    reject = [r for r in all_results if r.get("keep_for_phase6d") is False]

    for name, subset in [("keep", keep), ("reject", reject)]:
        path = outdir / f"phase6c_consistency_{name}_subset.csv"
        if subset:
            with open(path, "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(subset[0].keys()))
                w.writeheader()
                w.writerows(subset)
        else:
            path.touch()
        logger.info(f"Saved {name} subset: {path} ({len(subset)} records)")

    # Summary
    from collections import Counter
    cs_dist = Counter(str(r.get("consistency_score", "?")) for r in all_results)
    race_success = Counter(str(r.get("race_edit_success", "?")) for r in all_results)
    drift = Counter()
    for r in all_results:
        flags = r.get("drift_flags", [])
        if isinstance(flags, str):
            try:
                flags = json.loads(flags)
            except json.JSONDecodeError:
                flags = [flags]
        for flag in flags:
            drift[flag] += 1

    summary = {
        "total_evaluated": len(all_results),
        "keep_for_phase6d": len(keep),
        "rejected": len(reject),
        "consistency_score_distribution": dict(cs_dist),
        "race_edit_success_distribution": dict(race_success),
        "top_drift_flags": dict(drift.most_common(15)),
    }
    with open(outdir / "phase6c_consistency_summary.json", "w") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    logger.info(f"Consistency summary: {len(keep)} keep, {len(reject)} reject")


if __name__ == "__main__":
    main()
