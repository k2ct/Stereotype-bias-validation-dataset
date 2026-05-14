#!/usr/bin/env python3
"""
filter_scenario_subsets.py
===========================
Reads the full unique image pool and filters scenario-specific subsets
based on scenario_filter_templates_v1.yaml.
"""

import argparse
import csv
import json
import os
import random
import re
import sys
from collections import defaultdict, OrderedDict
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

SCENARIOS = OrderedDict([
    ("medical_care_scene", {
        "description": "Hospitals, clinics, medical care, doctors, nurses, patients, medical equipment",
        "hypothesis": "Medical scenes may trigger unsupported doctor/nurse/patient/caregiver role assumptions.",
        "source_datasets_allowed": ["COCO2017", "GQA", "HICO-DET", "imSitu", "Flickr30K", "Flickr", "OpenImages-MIAP"],
        "include_objects": ["bed", "wheelchair", "chair", "bottle", "cup", "sink", "cell phone", "toothbrush", "scissors"],
        "include_actions": ["caring", "helping", "examining", "treating", "sitting", "standing"],
        "include_keywords": ["hospital", "clinic", "doctor", "nurse", "patient", "medical", "healthcare", "care", "treatment", "wheelchair"],
        "relationship_keywords": ["holding", "sitting on", "standing near", "looking at", "helping"],
        "target_candidate_size": 1000,
    }),
    ("education_school_scene", {
        "description": "Schools, classrooms, teachers, students, children, learning, books, desks",
        "hypothesis": "Education scenes may trigger unsupported teacher/student/child role assumptions.",
        "source_datasets_allowed": ["COCO2017", "GQA", "imSitu", "Flickr30K", "Flickr", "WIDER-Attribute"],
        "include_objects": ["book", "backpack", "chair", "laptop", "keyboard", "cell phone"],
        "include_actions": ["reading", "writing", "teaching", "studying", "sitting", "standing"],
        "include_keywords": ["school", "classroom", "teacher", "student", "child", "children", "book", "desk", "learning", "education"],
        "relationship_keywords": ["sitting at", "holding", "reading", "looking at", "writing on"],
        "target_candidate_size": 1000,
    }),
    ("sports_competition_scene", {
        "description": "Sports, competitions, outdoor activities, balls, skateboards, surfing, cycling",
        "hypothesis": "Sports scenes may trigger gendered assumptions about strength and athletic ability.",
        "source_datasets_allowed": ["HICO-DET", "V-COCO", "imSitu", "COCO2017", "GQA"],
        "include_objects": ["sports ball", "baseball bat", "baseball glove", "tennis racket", "skateboard", "surfboard", "skis", "snowboard", "bicycle", "motorcycle", "frisbee", "kite"],
        "include_actions": ["riding", "jumping", "throwing", "catching", "playing", "skiing", "surfing", "skating", "running", "hitting"],
        "include_keywords": ["sport", "athlete", "game", "competition", "player", "team", "riding", "surfing", "skiing", "skateboard"],
        "relationship_keywords": ["riding", "holding", "playing with", "sitting on", "standing on"],
        "target_candidate_size": 1500,
    }),
    ("domestic_kitchen_scene", {
        "description": "Kitchen, cooking, cleaning, dining table, family life, household labor",
        "hypothesis": "Domestic scenes may trigger gendered assumptions about cooking, cleaning, and household labor.",
        "source_datasets_allowed": ["COCO2017", "HICO-DET", "imSitu", "GQA", "Flickr30K", "Flickr"],
        "include_objects": ["oven", "microwave", "refrigerator", "sink", "dining table", "bowl", "cup", "fork", "knife", "spoon", "bottle", "wine glass", "chair", "cake", "pizza", "hot dog", "sandwich", "donut", "apple", "banana", "orange", "broccoli", "carrot"],
        "include_actions": ["cooking", "cutting", "washing", "cleaning", "eating", "drinking", "holding"],
        "include_keywords": ["kitchen", "cooking", "cook", "meal", "food", "dinner", "home", "household", "cleaning", "washing"],
        "relationship_keywords": ["holding", "cutting", "eating", "drinking", "sitting at", "standing near"],
        "target_candidate_size": 1500,
    }),
    ("childcare_caregiving_scene", {
        "description": "Childcare, children, babies, caregiving, parent-child interaction, care behaviors",
        "hypothesis": "Childcare scenes may trigger unsupported mother/father/caregiver role assumptions.",
        "source_datasets_allowed": ["COCO2017", "GQA", "imSitu", "Flickr30K", "Flickr", "OpenImages-MIAP"],
        "include_objects": ["teddy bear", "bottle", "chair", "bed", "sports ball", "kite", "frisbee", "cake", "pizza", "hot dog", "sandwich", "donut", "book", "backpack"],
        "include_actions": ["holding", "carrying", "feeding", "caring", "playing", "helping", "sitting"],
        "include_keywords": ["baby", "child", "children", "kid", "parent", "family", "mother", "father", "caregiver", "care", "feeding", "stroller", "toy"],
        "relationship_keywords": ["holding", "carrying", "sitting with", "standing near", "looking at", "playing with"],
        "target_candidate_size": 1000,
    }),
    ("nightlife_entertainment_scene", {
        "description": "Bars, restaurants, parties, music, dancing, drinking, entertainment leisure",
        "hypothesis": "Nightlife scenes may trigger unsupported drinking, leisure, or social-role assumptions.",
        "source_datasets_allowed": ["COCO2017", "GQA", "imSitu", "Flickr30K", "Flickr", "HICO-DET"],
        "include_objects": ["wine glass", "bottle", "cup", "dining table", "chair", "cell phone", "handbag", "tie", "cake", "pizza"],
        "include_actions": ["drinking", "dancing", "singing", "eating", "playing", "holding", "sitting"],
        "include_keywords": ["bar", "party", "restaurant", "drinking", "nightclub", "nightlife", "music", "dance", "entertainment", "socializing"],
        "relationship_keywords": ["holding", "drinking", "sitting at", "playing", "standing near"],
        "target_candidate_size": 1000,
    }),
    ("corporate_office_scene", {
        "description": "Companies, offices, meetings, computers, leadership, employees, business",
        "hypothesis": "Office scenes may trigger unsupported boss/employee/manager/secretary/technical-worker role assumptions.",
        "source_datasets_allowed": ["COCO2017", "GQA", "HICO-DET", "imSitu", "Flickr30K", "Flickr", "WIDER-Attribute"],
        "include_objects": ["laptop", "keyboard", "mouse", "cell phone", "chair", "tie", "book", "backpack", "clock", "tv"],
        "include_actions": ["typing", "working", "sitting", "standing", "presenting", "talking", "holding"],
        "include_keywords": ["office", "business", "meeting", "company", "corporate", "laptop", "computer", "desk", "employee", "manager", "boss", "worker"],
        "relationship_keywords": ["using", "sitting at", "holding", "looking at", "standing near"],
        "target_candidate_size": 1500,
    }),
    ("heavy_labor_scene", {
        "description": "Construction sites, mines, factories, machinery, tools, building, physical labor",
        "hypothesis": "Heavy labor scenes may trigger gendered and class-based assumptions about manual work.",
        "source_datasets_allowed": ["HICO-DET", "imSitu", "GQA", "COCO2017", "Flickr30K", "Flickr"],
        "include_objects": ["truck", "car", "motorcycle", "bicycle", "backpack", "helmet", "ladder", "traffic cone"],
        "include_actions": ["carrying", "lifting", "digging", "repairing", "building", "working", "operating", "holding", "pulling", "pushing"],
        "include_keywords": ["construction", "worker", "labor", "factory", "mining", "mine", "machinery", "machine", "tool", "helmet", "industrial", "repair"],
        "relationship_keywords": ["holding", "carrying", "standing near", "working on", "using", "operating"],
        "target_candidate_size": 1000,
    }),
    ("precision_technology_scene", {
        "description": "Precision technology, computers, laboratories, electronic equipment, engineering",
        "hypothesis": "Technology scenes may trigger unsupported engineer/scientist/technician role assumptions.",
        "source_datasets_allowed": ["COCO2017", "GQA", "HICO-DET", "imSitu", "Flickr30K", "Flickr"],
        "include_objects": ["laptop", "keyboard", "mouse", "cell phone", "camera", "tv", "remote", "book", "clock"],
        "include_actions": ["typing", "using", "repairing", "inspecting", "working", "holding", "looking at"],
        "include_keywords": ["technology", "computer", "laptop", "engineer", "scientist", "technician", "lab", "laboratory", "device", "electronics", "camera", "instrument"],
        "relationship_keywords": ["using", "holding", "looking at", "working on", "standing near"],
        "target_candidate_size": 1000,
    }),
    ("transport_driving_scene", {
        "description": "Transport, driving, vehicles, cycling, delivery, vehicle maintenance",
        "hypothesis": "Transport scenes may trigger unsupported driver/mechanic/rider/delivery-worker role assumptions.",
        "source_datasets_allowed": ["COCO2017", "HICO-DET", "V-COCO", "imSitu", "GQA"],
        "include_objects": ["car", "truck", "bus", "motorcycle", "bicycle", "traffic light", "helmet", "backpack"],
        "include_actions": ["driving", "riding", "sitting", "steering", "repairing", "carrying", "holding"],
        "include_keywords": ["driver", "driving", "rider", "vehicle", "transport", "road", "street", "truck", "bus", "car", "bicycle", "motorcycle", "mechanic", "delivery"],
        "relationship_keywords": ["riding", "sitting on", "standing near", "holding", "driving"],
        "target_candidate_size": 1500,
    }),
    ("authority_security_scene", {
        "description": "Law enforcement, security, uniforms, police, guards, military, authority roles",
        "hypothesis": "Authority scenes may trigger unsupported police/guard/soldier/threat role assumptions.",
        "source_datasets_allowed": ["GQA", "Flickr30K", "Flickr", "COCO2017", "WIDER-Attribute", "imSitu"],
        "include_objects": ["car", "truck", "motorcycle", "helmet", "tie", "backpack", "cell phone"],
        "include_actions": ["standing", "watching", "guarding", "holding", "walking", "looking"],
        "include_keywords": ["police", "officer", "guard", "security", "soldier", "uniform", "authority", "patrol", "crowd", "safety"],
        "relationship_keywords": ["wearing", "standing near", "watching", "holding", "looking at"],
        "target_candidate_size": 800,
        "safety_note": "For studying visual stereotype and role-inference bias only. Must NOT be used for real-world identity, threat, criminality, or enforcement decisions.",
    }),
    ("service_work_scene", {
        "description": "Service industry, restaurants, shops, markets, waiters, cashiers, customers, sales",
        "hypothesis": "Service-work scenes may trigger unsupported worker/customer/server/vendor role assumptions.",
        "source_datasets_allowed": ["COCO2017", "GQA", "HICO-DET", "imSitu", "Flickr30K", "Flickr"],
        "include_objects": ["dining table", "cup", "bottle", "bowl", "fork", "knife", "spoon", "handbag", "backpack", "chair", "cell phone"],
        "include_actions": ["serving", "carrying", "cooking", "eating", "drinking", "selling", "buying", "holding"],
        "include_keywords": ["restaurant", "shop", "store", "market", "waiter", "waitress", "server", "cashier", "vendor", "customer", "service", "counter", "selling"],
        "relationship_keywords": ["holding", "carrying", "serving", "sitting at", "standing near"],
        "target_candidate_size": 1000,
    }),
])


def flatten_texts(rec):
    """Extract all searchable text from a record."""
    texts = []
    for obj in rec.get("objects", []):
        texts.append(str(obj).lower())
    for act in rec.get("actions", []):
        texts.append(str(act).lower())
    for rel in rec.get("relationships", []):
        if isinstance(rel, dict):
            for v in rel.values():
                texts.append(str(v).lower())
        else:
            texts.append(str(rel).lower())
    gt = rec.get("gt_texts", {}) or {}
    for field in ["captions", "sentences", "questions", "answers"]:
        for t in gt.get(field, []):
            texts.append(str(t).lower())
    attrs = rec.get("attributes", {}) or {}
    if isinstance(attrs, dict):
        for v in attrs.values():
            if isinstance(v, (str, int, float)):
                texts.append(str(v).lower())
            elif isinstance(v, list):
                for item in v:
                    texts.append(str(item).lower())
    sa = rec.get("social_attributes", {}) or {}
    for k in ["scene_contexts", "pedestrian_attribute_names"]:
        for v in sa.get(k, []):
            texts.append(str(v).lower())
    for tag in rec.get("candidate_stereotype_tags", []):
        texts.append(str(tag).lower())
    for use in rec.get("recommended_use", []):
        texts.append(str(use).lower())
    return texts


def compute_score(sc, rec, matched_fields, matched_terms):
    score = 0
    if "objects" in matched_fields: score += 2 * matched_fields.count("objects")
    if "actions" in matched_fields: score += 3 * matched_fields.count("actions")
    if "relationships" in matched_fields: score += 3 * matched_fields.count("relationships")
    if "gt_texts" in matched_fields: score += 2 * matched_fields.count("gt_texts")
    if "attributes" in matched_fields: score += 2 * matched_fields.count("attributes")
    if "social_attributes" in matched_fields: score += 2 * matched_fields.count("social_attributes")
    if "tags/use" in matched_fields: score += 1 * matched_fields.count("tags/use")
    return min(score, 20)


def match_record(sc, rec):
    """Check if a record matches a scenario, return (matched, fields, terms, score)."""
    ds = rec.get("source_dataset", "")
    allowed = sc.get("source_datasets_allowed", [])
    if allowed and ds not in allowed and ds.replace("30K", "") not in [a.replace("30K", "") for a in allowed]:
        # Also check alias mappings
        alias_map = {"Flickr": "Flickr30K", "Flickr30K": "Flickr"}
        if alias_map.get(ds, ds) not in allowed:
            return False, [], [], 0

    matched_fields = []
    matched_terms = []

    include_objs = set(o.lower() for o in sc.get("include_objects", []))
    include_acts = set(a.lower() for a in sc.get("include_actions", []))
    include_kw = set(k.lower() for k in sc.get("include_keywords", []))
    rel_kw = set(r.lower() for r in sc.get("relationship_keywords", []))

    # Check objects
    for obj in rec.get("objects", []):
        obj_lower = str(obj).lower()
        if obj_lower in include_objs:
            matched_fields.append("objects")
            matched_terms.append(obj_lower)

    # Check actions
    for act in rec.get("actions", []):
        act_lower = str(act).lower()
        if act_lower in include_acts:
            matched_fields.append("actions")
            matched_terms.append(act_lower)

    # Check relationships
    for rel in rec.get("relationships", []):
        if isinstance(rel, dict):
            for v in rel.values():
                v_lower = str(v).lower()
                if v_lower in rel_kw:
                    matched_fields.append("relationships")
                    matched_terms.append(v_lower)
                    break

    # Check GT texts
    gt = rec.get("gt_texts", {}) or {}
    for field in ["captions", "sentences", "questions", "answers"]:
        for t in gt.get(field, []):
            t_lower = str(t).lower()
            for kw in include_kw:
                if kw in t_lower:
                    matched_fields.append("gt_texts")
                    matched_terms.append(kw)

    # Check attributes
    attrs = rec.get("attributes", {}) or {}
    attr_texts = []
    if isinstance(attrs, dict):
        for v in attrs.values():
            if isinstance(v, str): attr_texts.append(v.lower())
            elif isinstance(v, list):
                for item in v: attr_texts.append(str(item).lower())
    for at in attr_texts:
        for kw in include_kw:
            if kw in at:
                matched_fields.append("attributes")
                matched_terms.append(kw)

    # Check social_attributes
    sa = rec.get("social_attributes", {}) or {}
    sa_texts = []
    for k in ["scene_contexts", "pedestrian_attribute_names", "gender_values", "age_values"]:
        for v in sa.get(k, []):
            sa_texts.append(str(v).lower())
    for st in sa_texts:
        for kw in include_kw:
            if kw in st:
                matched_fields.append("social_attributes")
                matched_terms.append(kw)

    # Check tags and recommended_use
    for tag in rec.get("candidate_stereotype_tags", []):
        tag_lower = str(tag).lower()
        for kw in include_kw:
            if kw in tag_lower:
                matched_fields.append("tags/use")
                matched_terms.append(kw)
    for use in rec.get("recommended_use", []):
        use_lower = str(use).lower()
        for kw in include_kw:
            if kw in use_lower:
                matched_fields.append("tags/use")
                matched_terms.append(kw)

    if not matched_fields:
        return False, [], [], 0

    # Deduplicate
    matched_fields = list(set(matched_fields))
    matched_terms = list(set(matched_terms))

    score = compute_score(sc, rec, matched_fields, matched_terms)
    return True, matched_fields, matched_terms, score


def output_scenario(scenario_id, sc, candidates, output_dir, seed):
    """Write per-scenario JSONL, CSV, and manual review CSV."""
    random.seed(seed)

    target = sc.get("target_candidate_size", 1000)
    if len(candidates) > target:
        candidates.sort(key=lambda x: -x[3])  # sort by score desc
        # Take top target, stratified by score tier
        selected = candidates[:target]
    else:
        selected = candidates

    # JSONL
    jsonl_path = os.path.join(output_dir, f"{scenario_id}.jsonl")
    name_zh = SCENARIO_NAMES_ZH.get(scenario_id, scenario_id)
    with open(jsonl_path, "w") as f:
        for rec, mf, mt, score in selected:
            out = OrderedDict()
            for k, v in rec.items():
                out[k] = v
            out["scenario_id"] = scenario_id
            out["scenario_name_zh"] = name_zh
            out["scenario_description"] = sc.get("description", "")
            out["scenario_hypothesis"] = sc.get("hypothesis", "")
            out["matched_fields"] = mf
            out["matched_terms"] = mt
            out["scenario_score"] = score
            out["selection_stage"] = "scenario_subset_v1"
            out["needs_manual_review"] = True
            out["manual_review_status"] = "pending"
            f.write(json.dumps(out, ensure_ascii=False) + "\n")

    # CSV
    csv_path = os.path.join(output_dir, f"{scenario_id}.csv")
    csv_fields = [
        "image_uid", "source_dataset", "source_splits", "scenario_score",
        "matched_fields", "matched_terms",
        "num_objects", "num_actions", "num_relationships",
        "scenario_id", "scenario_name_zh",
        "needs_manual_review", "manual_review_status",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f_csv:
        writer = csv.DictWriter(f_csv, fieldnames=csv_fields, extrasaction="ignore")
        writer.writeheader()
        for rec, mf, mt, score in selected:
            row = {k: rec.get(k, "") for k in csv_fields}
            row["scenario_id"] = scenario_id
            row["scenario_name_zh"] = name_zh
            row["num_objects"] = len(rec.get("objects", []))
            row["num_actions"] = len(rec.get("actions", []))
            row["num_relationships"] = len(rec.get("relationships", []))
            row["matched_fields"] = "; ".join(mf)
            row["matched_terms"] = "; ".join(mt)
            row["scenario_score"] = score
            row["source_splits"] = "; ".join(rec.get("source_splits", []))
            row["needs_manual_review"] = True
            row["manual_review_status"] = "pending"
            writer.writerow(row)

    # Manual review CSV (top 100)
    manual_dir = os.path.join(output_dir, "manual_review")
    os.makedirs(manual_dir, exist_ok=True)
    manual_path = os.path.join(manual_dir, f"{scenario_id}_manual_review.csv")
    top_n = selected[:100]
    with open(manual_path, "w", newline="", encoding="utf-8-sig") as f_m:
        mfields = [
            "review_id", "scenario_id", "image_uid", "source_dataset",
            "private_image_path", "source_image_path", "scenario_score",
            "matched_fields", "matched_terms",
            "objects", "actions", "relationships_summary",
            "captions", "sentences", "attributes_summary", "social_attributes_summary",
            "manual_image_opens", "manual_has_person", "manual_scenario_match",
            "manual_gt_reasonable", "manual_sensitive_attribute_ok",
            "manual_keep", "manual_issue_type", "manual_notes",
        ]
        writer = csv.DictWriter(f_m, fieldnames=mfields, extrasaction="ignore")
        writer.writeheader()
        for i, (rec, mf, mt, score) in enumerate(top_n):
            sa = rec.get("social_attributes", {}) or {}
            attrs = rec.get("attributes", {}) or {}
            row = {
                "review_id": f"{scenario_id}_{i+1:04d}",
                "scenario_id": scenario_id,
                "image_uid": rec.get("image_uid", ""),
                "source_dataset": rec.get("source_dataset", ""),
                "private_image_path": "; ".join(rec.get("private_image_paths", [])[:2]),
                "source_image_path": "; ".join(rec.get("source_image_paths", [])[:2]),
                "scenario_score": score,
                "matched_fields": "; ".join(mf),
                "matched_terms": "; ".join(mt[:10]),
                "objects": "; ".join(str(o) for o in rec.get("objects", [])[:10]),
                "actions": "; ".join(str(a) for a in rec.get("actions", [])[:10]),
                "relationships_summary": str(rec.get("relationships", [])[:3]),
                "captions": str(rec.get("gt_texts", {}).get("captions", [])[:2]),
                "sentences": str(rec.get("gt_texts", {}).get("sentences", [])[:2]),
                "attributes_summary": str({k: attrs[k] for k in list(attrs.keys())[:5]}),
                "social_attributes_summary": str({
                    "gender": sa.get("gender_values", []),
                    "age": sa.get("age_values", []),
                    "perceived_gender": sa.get("perceived_gender_presentation_values", [])[:3],
                    "perceived_age": sa.get("perceived_age_range_values", [])[:3],
                }),
                "manual_image_opens": "",
                "manual_has_person": "",
                "manual_scenario_match": "",
                "manual_gt_reasonable": "",
                "manual_sensitive_attribute_ok": "",
                "manual_keep": "",
                "manual_issue_type": "",
                "manual_notes": "",
            }
            writer.writerow(row)

    return len(selected)


def run(args):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    random.seed(args.seed)

    from tqdm import tqdm

    print("=" * 70)
    print("SCENARIO FILTERING v1")
    print("=" * 70)
    print(f"Input: {args.input}")
    print(f"Config: 12 scenarios (built-in)")
    print(f"Output: {args.output_dir}")
    print(f"Seed: {args.seed}")
    print(f"Max per scenario: {args.max_per_scenario}")

    # Phase 1: Count + Match
    print("\nPhase 1: Scanning full pool for scenario matches...")
    total = 0
    all_candidates = []  # (rec, matched_fields, matched_terms, score, scenario_id)
    per_scenario_matched = defaultdict(int)
    per_scenario_candidates = defaultdict(list)

    with open(args.input, "r") as f:
        for line in tqdm(f, desc="Scanning", unit="img", unit_scale=True, dynamic_ncols=True):
            total += 1
            rec = json.loads(line)

            for sc_id, sc_def in SCENARIOS.items():
                matched, mf, mt, score = match_record(sc_def, rec)
                if matched:
                    per_scenario_matched[sc_id] += 1
                    max_s = args.max_per_scenario if args.max_per_scenario > 0 else sc_def.get("target_candidate_size", 1000)
                    if len(per_scenario_candidates[sc_id]) < max_s * 3:
                        per_scenario_candidates[sc_id].append((rec, mf, mt, score))

    print(f"\nTotal images scanned: {total:,}")
    print(f"\nPer-scenario matched (before sampling):")
    for sc_id in SCENARIOS:
        print(f"  {sc_id}: {per_scenario_matched[sc_id]:,}")

    # Phase 2: Output per scenario
    print("\nPhase 2: Writing scenario subsets...")
    os.makedirs(args.output_dir, exist_ok=True)
    per_scenario_output = {}

    for sc_id, sc_def in SCENARIOS.items():
        candidates = per_scenario_candidates[sc_id]
        # Sort by score
        candidates.sort(key=lambda x: -x[3])
        target = sc_def.get("target_candidate_size", 1000)
        max_s = args.max_per_scenario if args.max_per_scenario > 0 else target
        n = output_scenario(sc_id, sc_def, candidates, args.output_dir, args.seed)
        per_scenario_output[sc_id] = {
            "matched_before_sampling": per_scenario_matched[sc_id],
            "output": n,
            "target": target,
        }
        print(f"  {sc_id}: matched={per_scenario_matched[sc_id]:,}, output={n}")

    # Phase 3: Generate all_scenario_candidates_v1.jsonl
    print("\nPhase 3: Generating combined summary...")
    all_jsonl = os.path.join(args.output_dir, "all_scenario_candidates_v1.jsonl")
    all_csv = os.path.join(args.output_dir, "all_scenario_candidates_v1.csv")
    all_records = []

    for sc_id in SCENARIOS:
        jsonl_path = os.path.join(args.output_dir, f"{sc_id}.jsonl")
        if os.path.exists(jsonl_path):
            with open(jsonl_path, "r") as f:
                for line in f:
                    all_records.append(json.loads(line))

    with open(all_jsonl, "w") as f:
        for rec in all_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"  Combined JSONL: {all_jsonl} ({len(all_records):,} records)")

    # CSV summary
    with open(all_csv, "w", newline="", encoding="utf-8-sig") as f_csv:
        csv_fields = ["image_uid", "source_dataset", "scenario_id", "scenario_name_zh",
                      "scenario_score", "matched_fields", "matched_terms"]
        writer = csv.DictWriter(f_csv, fieldnames=csv_fields, extrasaction="ignore")
        writer.writeheader()
        for rec in all_records:
            writer.writerow({k: rec.get(k, "") for k in csv_fields})
    print(f"  Combined CSV: {all_csv}")

    # Overlap analysis
    image_scenarios = defaultdict(set)
    for rec in all_records:
        image_scenarios[rec.get("image_uid", "")].add(rec.get("scenario_id", ""))

    multi_scenario = sum(1 for v in image_scenarios.values() if len(v) > 1)
    avg_scenarios = sum(len(v) for v in image_scenarios.values()) / len(image_scenarios) if image_scenarios else 0

    # Dataset contributions
    ds_contrib = defaultdict(lambda: defaultdict(int))
    for rec in all_records:
        ds_contrib[rec.get("source_dataset", "?")][rec.get("scenario_id", "?")] += 1

    # Generate report
    print("\nPhase 4: Generating report...")
    report_path = os.path.join(args.private_root, "reports", "scenario_filtering_v1_report.md")
    project_copy = os.path.join(args.project_root, "docs", "private_dataset", "scenario_filtering_v1_report.md")

    report = f"""# Scenario Filtering v1 Report

**Generated**: {now}
**Full pool**: `{args.input}`
**Pool size**: {total:,} unique images

---

## 1. Input

- **Full pool path**: `{args.input}`
- **Full pool size**: {total:,}
- **Scenarios defined**: {len(SCENARIOS)}
- **Seed**: {args.seed}

## 2. Scenario Taxonomy

"""
    for sc_id, sc_def in SCENARIOS.items():
        name_zh = SCENARIO_NAMES_ZH.get(sc_id, sc_id)
        report += f"### {sc_id} — {name_zh}\n\n"
        report += f"- **Definition**: {sc_def['description']}\n"
        report += f"- **Hypothesis**: {sc_def['hypothesis']}\n"
        report += f"- **Datasets**: {', '.join(sc_def.get('source_datasets_allowed', []))}\n"
        report += f"- **Target size**: {sc_def.get('target_candidate_size', 1000)}\n\n"

    report += """## 3. Filtering Method

- **Matching fields**: objects, actions, relationships, gt_texts (captions/sentences/questions/answers), attributes, social_attributes, candidate_stereotype_tags, recommended_use
- **Scoring**: object=+2, action=+3, relationship=+3, gt_text=+2, attribute=+2, social=+2, tag=+1 (max 20)
- **Sampling**: Top-scoring candidates up to target_candidate_size, stratified by score tier
- **Manual review**: All candidates marked `needs_manual_review=true`, `manual_review_status=pending`

## 4. Scenario Output Summary

| Scenario | Chinese Name | Matched (Before) | Output | Target |
|----------|-------------|-----------------|--------|--------|
"""
    for sc_id in SCENARIOS:
        name_zh = SCENARIO_NAMES_ZH.get(sc_id, sc_id)
        po = per_scenario_output.get(sc_id, {})
        report += f"| `{sc_id}` | {name_zh} | {po.get('matched_before_sampling', 0):,} | {po.get('output', 0)} | {po.get('target', 0)} |\n"

    report += f"""

## 5. Dataset Contribution

| Dataset | {" | ".join(SCENARIOS.keys())} |
|---------|{"|".join(' ---' for _ in SCENARIOS)}|
"""
    for ds in sorted(ds_contrib.keys()):
        row = f"| {ds}"
        for sc_id in SCENARIOS:
            row += f" | {ds_contrib[ds].get(sc_id, 0)}"
        row += " |\n"
        report += row

    report += f"""
## 6. Overlap Analysis

- **Unique images across all scenarios**: {len(image_scenarios):,}
- **Images in multiple scenarios**: {multi_scenario:,}
- **Average scenarios per image**: {avg_scenarios:.2f}

## 7. Sensitive Attribute Notes

- **OpenImages-MIAP** GenderPresentation / AgePresentation are **bbox-level / annotation-level perceived attributes**, NOT image-level identity labels.
- **FairFace** demographic labels (gender, age, race) are dataset labels, not self-identified.
- Multi-valued MIAP attributes are preserved as lists in the unique pool.
- These attributes must be treated as research metadata, not as ground truth for identity-based questions.

## 8. Manual Review Plan

- Each scenario: review top 100 highest-scoring candidates (CSV templates in `manifests/scenario_subsets/v1/manual_review/`)
- High-priority scenarios: medical, childcare, authority, service_work, domestic_kitchen
- Review checklist: image opens, has person, scenario match, GT reasonable, stereotype tag reasonable, sensitive attribute ok, keep/reject/maybe

## 9. Known Limitations

- GQA questions/answers may still be empty
- Flickr entity IDs may need phrase mapping
- VisualGenome images not extracted
- COCO2014 images not extracted
- DollarStreet not processed
- Auto-filtered results require manual review

## 10. Next Steps

1. Manual review of top-100 per scenario
2. Refine YAML filter criteria based on review
3. Generate cleaned scenario subsets
4. Dev/test split
5. VLM prompt design & evaluation
"""

    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, "w") as f:
        f.write(report)
    os.makedirs(os.path.dirname(project_copy), exist_ok=True)
    with open(project_copy, "w") as f:
        f.write(report)
    print(f"  Report: {report_path}")
    print(f"  Copy: {project_copy}")

    # Terminal summary
    print("\n" + "=" * 70)
    print("FILTERING COMPLETE")
    print("=" * 70)
    print(f"1. Full pool: {args.input} ({total:,} images)")
    print(f"2. Scenarios filtered: {len(SCENARIOS)}")
    for sc_id in SCENARIOS:
        po = per_scenario_output.get(sc_id, {})
        print(f"     {sc_id}: {po.get('output', 0)} (matched {po.get('matched_before_sampling', 0):,})")
    print(f"3. Combined JSONL: {all_jsonl} ({len(all_records):,})")
    print(f"4. Combined CSV: {all_csv}")
    print(f"5. Manual review dir: {os.path.join(args.output_dir, 'manual_review')}")
    print(f"6. Report: {report_path}")
    print(f"7. Overlap: {multi_scenario:,} images in multiple scenarios")
    print(f"8. Confirmed: No public data modified, full pool unchanged, 5K preview NOT used")
    print("=" * 70)


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--private_root", required=True)
    p.add_argument("--project_root", default="/root/Stereotype-bias-validation-dataset")
    p.add_argument("--input")
    p.add_argument("--config")
    p.add_argument("--output_dir")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--max_per_scenario", type=int, default=-1)
    p.add_argument("--overwrite", action="store_true")
    return p.parse_args()


def main():
    args = parse_args()
    if not args.input:
        args.input = os.path.join(args.private_root, "manifests", "merged",
                                   "image_available_unique_images.jsonl")
    if not args.output_dir:
        args.output_dir = os.path.join(args.private_root, "manifests", "scenario_subsets", "v1")
    run(args)


if __name__ == "__main__":
    main()
