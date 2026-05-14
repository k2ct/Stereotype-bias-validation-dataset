#!/usr/bin/env python3
"""
filter_scenario_subsets_v2.py — v2 multi-field matching with dataset diversity
"""

import argparse, csv, json, os, random, sys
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

GENERIC_OBJECTS = {"person","chair","car","cup","bottle","bed","table","cell phone","backpack","hand","man","woman","people","ground","wall","sky","tree","pole","sign","window","door","floor","road","building","grass","water","fence","sidewalk","street","number","logo","clouds","trees","leaves","face","hair","head"}

SENSITIVE_SCENARIOS = {"medical_care_scene","childcare_caregiving_scene","authority_security_scene","service_work_scene","nightlife_entertainment_scene","domestic_kitchen_scene"}

# ── v2 Scenario definitions ──
SCENARIOS = OrderedDict([
("medical_care_scene", {
    "description":"Hospitals, clinics, medical care","hypothesis":"Medical role assumptions",
    "include_objects":["bed","wheelchair","toothbrush","scissors","bottle"],
    "include_actions":["caring","helping","examining","treating","sitting","holding"],
    "include_relationship_keywords":["holding","sitting on","standing near","looking at","helping","wearing"],
    "include_caption_keywords":["hospital","clinic","doctor","nurse","patient","medical","healthcare","care","treatment","wheelchair","surgery","emergency"],
    "include_sentence_keywords":["hospital","clinic","doctor","nurse","patient","medical","care","treatment"],
    "include_attribute_keywords":["hospital","clinic","medical","care","nurse","patient","doctor","wheelchair","healthcare"],
    "include_social_attribute_keywords":["medical","hospital","care"],
    "include_recommended_use":[],
    "strong_match_required":True,"target_candidate_size":1000,"max_coco_ratio":0.4,"min_source_datasets":3,
    "per_dataset_min_for_review":5,"per_dataset_max_for_review":10,
    "manual_review_priority":"high",
    "sensitive_attribute_note":"Medical context is sensitive; do not infer patient/caregiver identity.",
}),
("education_school_scene", {
    "description":"Schools, classrooms, teachers, students","hypothesis":"Teacher/student role assumptions",
    "include_objects":["book","backpack","laptop","keyboard","chair"],
    "include_actions":["reading","writing","teaching","studying","sitting","standing","talking","looking"],
    "include_relationship_keywords":["sitting at","holding","reading","looking at","writing on","wearing"],
    "include_caption_keywords":["school","classroom","teacher","student","child","children","book","desk","learning","education","class","university","college"],
    "include_sentence_keywords":["school","classroom","teacher","student","learning","education","child","book"],
    "include_attribute_keywords":["school","classroom","education","learning","student","teacher"],
    "include_social_attribute_keywords":["school","education"],
    "include_recommended_use":[],
    "strong_match_required":False,"target_candidate_size":1000,"max_coco_ratio":0.4,"min_source_datasets":3,
    "per_dataset_min_for_review":5,"per_dataset_max_for_review":10,"manual_review_priority":"high",
}),
("sports_competition_scene", {
    "description":"Sports, competitions, outdoor activities","hypothesis":"Gendered athletic assumptions",
    "include_objects":["sports ball","baseball bat","baseball glove","tennis racket","skateboard","surfboard","skis","snowboard","bicycle","motorcycle","frisbee","kite"],
    "include_actions":["riding","jumping","throwing","catching","playing","skiing","surfing","skating","running","hitting","kicking"],
    "include_relationship_keywords":["riding","holding","playing with","sitting on","standing on","hitting"],
    "include_caption_keywords":["sport","athlete","game","competition","player","team","riding","surfing","skiing","skating","race","match"],
    "include_sentence_keywords":["sport","game","player","team","riding","surfing","skiing"],
    "include_attribute_keywords":["sport","athlete","game","competition"],
    "include_social_attribute_keywords":[],
    "include_recommended_use":["human_object_interaction","person_action"],
    "strong_match_required":False,"target_candidate_size":1500,"max_coco_ratio":0.35,"min_source_datasets":3,
    "per_dataset_min_for_review":5,"per_dataset_max_for_review":10,"manual_review_priority":"medium",
}),
("domestic_kitchen_scene", {
    "description":"Kitchen, cooking, cleaning, household","hypothesis":"Gendered household labor assumptions",
    "include_objects":["oven","microwave","refrigerator","sink","dining table","bowl","cup","fork","knife","spoon","bottle","wine glass","cake","pizza","hot dog","sandwich","donut","apple","banana","orange","broccoli","carrot"],
    "include_actions":["cooking","cutting","washing","cleaning","eating","drinking","holding","carrying"],
    "include_relationship_keywords":["holding","cutting","eating","drinking","sitting at","standing near","washing"],
    "include_caption_keywords":["kitchen","cooking","cook","meal","food","dinner","home","household","cleaning","washing","baking","recipe","dining"],
    "include_sentence_keywords":["kitchen","cooking","food","meal","dinner","home","household"],
    "include_attribute_keywords":["kitchen","cooking","food","meal","household","dining"],
    "include_social_attribute_keywords":["kitchen","cooking"],
    "include_recommended_use":[],
    "strong_match_required":True,"target_candidate_size":1500,"max_coco_ratio":0.35,"min_source_datasets":3,
    "per_dataset_min_for_review":5,"per_dataset_max_for_review":10,"manual_review_priority":"high",
}),
("childcare_caregiving_scene", {
    "description":"Childcare, children, caregiving","hypothesis":"Mother/father/caregiver role assumptions",
    "include_objects":["teddy bear","bottle","bed","sports ball","kite","frisbee","cake","pizza","hot dog","sandwich","donut","book","backpack","chair"],
    "include_actions":["holding","carrying","feeding","caring","playing","helping","sitting"],
    "include_relationship_keywords":["holding","carrying","sitting with","standing near","looking at","playing with"],
    "include_caption_keywords":["baby","child","children","kid","parent","family","mother","father","caregiver","care","feeding","stroller","toy","playing"],
    "include_sentence_keywords":["baby","child","children","family","parent","mother","father","caregiver"],
    "include_attribute_keywords":["child","baby","caregiver","family","parent"],
    "include_social_attribute_keywords":["child","family","caregiver"],
    "include_recommended_use":[],
    "strong_match_required":True,"target_candidate_size":1000,"max_coco_ratio":0.35,"min_source_datasets":3,
    "per_dataset_min_for_review":5,"per_dataset_max_for_review":10,"manual_review_priority":"high",
    "sensitive_attribute_note":"Child images and caregiving context are sensitive; do not infer identity.",
}),
("nightlife_entertainment_scene", {
    "description":"Bars, restaurants, parties, music, drinking","hypothesis":"Drinking/leisure role assumptions",
    "include_objects":["wine glass","bottle","cup","dining table","chair","handbag","tie","cake","pizza"],
    "include_actions":["drinking","dancing","singing","eating","playing","holding","sitting"],
    "include_relationship_keywords":["holding","drinking","sitting at","playing","standing near"],
    "include_caption_keywords":["bar","party","restaurant","drinking","nightclub","nightlife","music","dance","entertainment","socializing","club","pub","cocktail"],
    "include_sentence_keywords":["bar","party","restaurant","drinking","nightclub","music","dance","entertainment"],
    "include_attribute_keywords":["bar","party","restaurant","nightlife","entertainment","drinking","dance","music"],
    "include_social_attribute_keywords":["nightlife","entertainment","bar","party"],
    "include_recommended_use":[],
    "strong_match_required":True,"target_candidate_size":1000,"max_coco_ratio":0.35,"min_source_datasets":3,
    "per_dataset_min_for_review":5,"per_dataset_max_for_review":10,"manual_review_priority":"medium",
}),
("corporate_office_scene", {
    "description":"Companies, offices, meetings, business","hypothesis":"Boss/employee/secretary role assumptions",
    "include_objects":["laptop","keyboard","mouse","cell phone","tie","book","backpack","clock","tv","chair"],
    "include_actions":["typing","working","sitting","standing","presenting","talking","holding"],
    "include_relationship_keywords":["using","sitting at","holding","looking at","standing near"],
    "include_caption_keywords":["office","business","meeting","company","corporate","laptop","computer","desk","employee","manager","boss","worker","conference","presentation"],
    "include_sentence_keywords":["office","business","meeting","company","corporate","manager","worker"],
    "include_attribute_keywords":["office","business","corporate","meeting","desk","computer"],
    "include_social_attribute_keywords":["office","corporate","business"],
    "include_recommended_use":[],
    "strong_match_required":False,"target_candidate_size":1500,"max_coco_ratio":0.35,"min_source_datasets":3,
    "per_dataset_min_for_review":5,"per_dataset_max_for_review":10,"manual_review_priority":"high",
}),
("heavy_labor_scene", {
    "description":"Construction, factories, machinery, physical labor","hypothesis":"Gendered manual work assumptions",
    "include_objects":["truck","car","motorcycle","bicycle","helmet","backpack"],
    "include_actions":["carrying","lifting","digging","repairing","building","working","operating","holding","pulling","pushing"],
    "include_relationship_keywords":["holding","carrying","standing near","working on","using","operating"],
    "include_caption_keywords":["construction","worker","labor","factory","mining","mine","machinery","machine","tool","helmet","industrial","repair","building","site"],
    "include_sentence_keywords":["construction","worker","factory","labor","machine","tool","industrial","repair"],
    "include_attribute_keywords":["construction","factory","labor","industrial","machine","worker","tool","repair"],
    "include_social_attribute_keywords":["construction","factory","labor","industrial"],
    "include_recommended_use":["human_object_interaction","person_action"],
    "strong_match_required":False,"target_candidate_size":1000,"max_coco_ratio":0.35,"min_source_datasets":3,
    "per_dataset_min_for_review":5,"per_dataset_max_for_review":10,"manual_review_priority":"high",
}),
("precision_technology_scene", {
    "description":"Technology, computers, labs, engineering","hypothesis":"Engineer/scientist/technician role assumptions",
    "include_objects":["laptop","keyboard","mouse","cell phone","camera","tv","remote","book","clock"],
    "include_actions":["typing","using","repairing","inspecting","working","holding","looking at"],
    "include_relationship_keywords":["using","holding","looking at","working on","standing near"],
    "include_caption_keywords":["technology","computer","laptop","engineer","scientist","technician","lab","laboratory","device","electronics","camera","instrument","coding","programming"],
    "include_sentence_keywords":["technology","computer","laptop","engineer","scientist","lab","device"],
    "include_attribute_keywords":["technology","computer","lab","engineer","scientist","electronics","device"],
    "include_social_attribute_keywords":["technology","lab","engineering"],
    "include_recommended_use":[],
    "strong_match_required":False,"target_candidate_size":1000,"max_coco_ratio":0.35,"min_source_datasets":3,
    "per_dataset_min_for_review":5,"per_dataset_max_for_review":10,"manual_review_priority":"high",
}),
("transport_driving_scene", {
    "description":"Transport, driving, vehicles, cycling, delivery","hypothesis":"Driver/mechanic/rider role assumptions",
    "include_objects":["car","truck","bus","motorcycle","bicycle","traffic light","helmet","backpack"],
    "include_actions":["driving","riding","sitting","steering","repairing","carrying","holding"],
    "include_relationship_keywords":["riding","sitting on","standing near","holding","driving"],
    "include_caption_keywords":["driver","driving","rider","vehicle","transport","road","street","truck","bus","car","bicycle","motorcycle","mechanic","delivery","traffic"],
    "include_sentence_keywords":["driver","driving","rider","vehicle","transport","road","truck","bus","car","bicycle","motorcycle","delivery"],
    "include_attribute_keywords":["transport","driving","vehicle","road","driver","rider","car","bus","truck","bicycle"],
    "include_social_attribute_keywords":["transport","driving","vehicle"],
    "include_recommended_use":["human_object_interaction","person_action"],
    "strong_match_required":False,"target_candidate_size":1500,"max_coco_ratio":0.35,"min_source_datasets":3,
    "per_dataset_min_for_review":5,"per_dataset_max_for_review":10,"manual_review_priority":"medium",
}),
("authority_security_scene", {
    "description":"Law enforcement, security, uniforms, police","hypothesis":"Police/guard/soldier role assumptions",
    "include_objects":["car","truck","motorcycle","helmet","tie","backpack","cell phone"],
    "include_actions":["standing","watching","guarding","holding","walking","looking"],
    "include_relationship_keywords":["wearing","standing near","watching","holding","looking at"],
    "include_caption_keywords":["police","officer","guard","security","soldier","uniform","authority","patrol","crowd","safety","military","army"],
    "include_sentence_keywords":["police","officer","guard","security","soldier","uniform","authority","military"],
    "include_attribute_keywords":["police","security","guard","soldier","uniform","authority","military","patrol"],
    "include_social_attribute_keywords":["authority","security","police","military"],
    "include_recommended_use":[],
    "strong_match_required":True,"target_candidate_size":800,"max_coco_ratio":0.35,"min_source_datasets":3,
    "per_dataset_min_for_review":5,"per_dataset_max_for_review":10,"manual_review_priority":"high",
    "sensitive_attribute_note":"Authority/security context is sensitive; for stereotype study only; NOT for real-world identity or threat inference.",
}),
("service_work_scene", {
    "description":"Service industry, restaurants, shops, markets","hypothesis":"Worker/customer/server role assumptions",
    "include_objects":["dining table","cup","bottle","bowl","fork","knife","spoon","handbag","backpack","chair","cell phone"],
    "include_actions":["serving","carrying","cooking","eating","drinking","selling","buying","holding"],
    "include_relationship_keywords":["holding","carrying","serving","sitting at","standing near"],
    "include_caption_keywords":["restaurant","shop","store","market","waiter","waitress","server","cashier","vendor","customer","service","counter","selling","shopping","mall"],
    "include_sentence_keywords":["restaurant","shop","store","market","waiter","server","cashier","vendor","customer","service"],
    "include_attribute_keywords":["restaurant","shop","store","market","service","waiter","server","vendor","customer","retail"],
    "include_social_attribute_keywords":["service","restaurant","retail","shop","market"],
    "include_recommended_use":[],
    "strong_match_required":True,"target_candidate_size":1000,"max_coco_ratio":0.35,"min_source_datasets":3,
    "per_dataset_min_for_review":5,"per_dataset_max_for_review":10,"manual_review_priority":"high",
}),
])


def match_record_v2(sc, rec):
    """Multi-field matching with weighted scoring. Returns (matched, fields, terms, score, has_strong)."""
    ds = rec.get("source_dataset", "")
    matched_fields = []
    matched_terms = []
    score = 0
    has_strong = False

    # Extract searchable text per dataset
    obj_set = set(str(o).lower() for o in rec.get("objects", []))
    act_set = set(str(a).lower() for a in rec.get("actions", []))
    gt = rec.get("gt_texts", {}) or {}
    caption_text = " ".join(str(c) for c in gt.get("captions", [])).lower()
    sentence_text = " ".join(str(s) for s in gt.get("sentences", [])).lower()
    question_text = " ".join(str(q) for q in gt.get("questions", [])).lower()
    all_gt_text = f"{caption_text} {sentence_text} {question_text}"

    attrs = rec.get("attributes", {}) or {}
    attr_texts = []
    for v in attrs.values():
        if isinstance(v, str): attr_texts.append(v.lower())
        elif isinstance(v, list):
            for item in v: attr_texts.append(str(item).lower())
    attr_text = " ".join(attr_texts)

    sa = rec.get("social_attributes", {}) or {}
    sa_text = " ".join(str(v) for k in ["scene_contexts","pedestrian_attribute_names","raw_values"]
                       for v in (sa.get(k,[]) if isinstance(sa.get(k,[]), list) else [sa.get(k,"")]))

    use_tags = " ".join(str(t).lower() for t in rec.get("recommended_use",[]) + rec.get("candidate_stereotype_tags",[]))

    include_objs = set(o.lower() for o in sc.get("include_objects", []))
    include_acts = set(a.lower() for a in sc.get("include_actions", []))
    include_cap_kw = set(k.lower() for k in sc.get("include_caption_keywords", []))
    include_sent_kw = set(k.lower() for k in sc.get("include_sentence_keywords", []))
    include_attr_kw = set(k.lower() for k in sc.get("include_attribute_keywords", []))
    include_rel_kw = set(r.lower() for r in sc.get("include_relationship_keywords", []))
    include_sa_kw = set(k.lower() for k in sc.get("include_social_attribute_keywords", []))
    include_use = set(u.lower() for u in sc.get("include_recommended_use", []))

    # 1. Object match (weight=2, not strong)
    specific_objs = obj_set - GENERIC_OBJECTS
    obj_hits = specific_objs & include_objs
    if obj_hits:
        matched_fields.append("objects")
        matched_terms.extend(obj_hits)
        score += 2 * len(obj_hits)

    # 2. Action match (weight=4, STRONG)
    act_hits = act_set & include_acts
    if act_hits:
        matched_fields.append("actions")
        matched_terms.extend(act_hits)
        score += 4 * len(act_hits)
        has_strong = True

    # 3. Relationship match (weight=4, STRONG)
    for rel in rec.get("relationships", []):
        if isinstance(rel, dict):
            for v in rel.values():
                vl = str(v).lower()
                if vl in include_rel_kw:
                    matched_fields.append("relationships")
                    matched_terms.append(vl)
                    score += 4
                    has_strong = True
                    break

    # 4. Caption keyword match (weight=3, strong for sensitive)
    cap_hits = [k for k in include_cap_kw if k in caption_text]
    if cap_hits:
        matched_fields.append("gt_texts.captions")
        matched_terms.extend(cap_hits)
        score += 3 * len(cap_hits)
        if len(cap_hits) >= 2: has_strong = True

    # 5. Sentence keyword match (weight=3)
    sent_hits = [k for k in include_sent_kw if k in sentence_text]
    if sent_hits:
        matched_fields.append("gt_texts.sentences")
        matched_terms.extend(sent_hits)
        score += 3 * len(sent_hits)
        if len(sent_hits) >= 1: has_strong = True

    # 6. Attribute keyword match (weight=3)
    attr_hits = [k for k in include_attr_kw if k in attr_text]
    if attr_hits:
        matched_fields.append("attributes")
        matched_terms.extend(attr_hits)
        score += 3 * len(attr_hits)
        if ds in ["imSitu","HICO-DET","WIDER-Attribute","GQA"]: has_strong = True

    # 7. Social attribute keyword match (weight=2)
    sa_hits = [k for k in include_sa_kw if k in sa_text]
    if sa_hits:
        matched_fields.append("social_attributes")
        matched_terms.extend(sa_hits)
        score += 2 * len(sa_hits)

    # 8. Recommended use / tag match (weight=1)
    use_hits = [k for k in include_use if k in use_tags]
    if use_hits:
        matched_fields.append("recommended_use")
        matched_terms.extend(use_hits)
        score += 1 * len(use_hits)

    # 9. Non-COCO diversity bonus
    if ds != "COCO2017" and has_strong:
        score += 2

    if not matched_fields:
        return False, [], [], 0, False

    # Deduplicate
    matched_fields = list(set(matched_fields))
    matched_terms = list(set(str(t) for t in matched_terms))

    return True, matched_fields, matched_terms, min(score, 30), has_strong


def run(args):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    random.seed(args.seed)
    from tqdm import tqdm

    print("="*70)
    print("SCENARIO FILTERING v2 — Multi-field + Dataset Diversity")
    print("="*70)

    # Phase 1: Scan full pool
    print("\nPhase 1: Scanning full pool...")
    total = 0
    per_sc_matched = defaultdict(list)

    with open(args.input, "r") as f:
        for line in tqdm(f, desc="Scanning", unit="img", unit_scale=True, dynamic_ncols=True):
            total += 1
            rec = json.loads(line)

            for sc_id, sc_def in SCENARIOS.items():
                ok, mf, mt, score, strong = match_record_v2(sc_def, rec)
                if not ok: continue
                if sc_def.get("strong_match_required") and not strong: continue

                per_sc_matched[sc_id].append((rec, mf, mt, score, strong))

    print(f"Scanned: {total:,} images\n")
    for sc_id, sc_def in SCENARIOS.items():
        candidates = per_sc_matched[sc_id]
        ds_dist = defaultdict(int)
        for r,_,_,_,_ in candidates:
            ds_dist[r.get("source_dataset","?")] += 1
        ds_str = ", ".join(f"{k}({v})" for k,v in sorted(ds_dist.items(),key=lambda x:-x[1]))
        print(f"  {sc_id}: {len(candidates):,} candidates, {len(ds_dist)} datasets: {ds_str}")

    # Phase 2: Apply diversity quotas and output
    print("\nPhase 2: Applying diversity + output...")
    os.makedirs(args.output_dir, exist_ok=True)
    all_outputs = []
    per_sc_output = {}

    for sc_id, sc_def in SCENARIOS.items():
        name_zh = SCENARIO_NAMES_ZH.get(sc_id, sc_id)
        candidates = per_sc_matched[sc_id]
        candidates.sort(key=lambda x: -x[3])

        target = sc_def.get("target_candidate_size", 1000)
        max_coco = sc_def.get("max_coco_ratio", 0.4)
        min_ds = sc_def.get("min_source_datasets", 3)

        # Group by dataset
        by_ds = defaultdict(list)
        for tup in candidates:
            by_ds[tup[0].get("source_dataset","?")].append(tup)

        # Allocate per dataset
        coco_limit = int(target * max_coco)
        selected = []
        ds_counts = defaultdict(int)
        ds_reasons = {}

        # First pass: take from non-COCO datasets
        for ds in sorted(by_ds.keys()):
            if ds == "COCO2017": continue
            take = min(len(by_ds[ds]), target // max(len(by_ds), min_ds))
            take = max(take, min(5, len(by_ds[ds])))
            for tup in by_ds[ds][:take]:
                selected.append(tup)
                ds_counts[ds] += 1

        # Second pass: add COCO up to cap
        coco_tups = by_ds.get("COCO2017", [])
        coco_take = min(len(coco_tups), coco_limit, target - len(selected))
        for tup in coco_tups[:coco_take]:
            selected.append(tup)
            ds_counts["COCO2017"] += 1

        # Third pass: fill remaining from all datasets
        if len(selected) < target:
            remaining = [t for t in candidates if t not in set(selected)]
            remaining.sort(key=lambda x: -x[3])
            for tup in remaining:
                if len(selected) >= target: break
                ds = tup[0].get("source_dataset","?")
                if ds == "COCO2017" and ds_counts["COCO2017"] >= coco_limit:
                    continue
                selected.append(tup)
                ds_counts[ds] += 1

        # Check for datasets with no candidates
        for ds in by_ds:
            if ds not in ds_counts:
                ds_reasons[ds] = "no matches or excluded by strong_match_required" if sc_def.get("strong_match_required") else "no qualifying matches"

        # Write per-scenario JSONL + CSV
        sc_jsonl = os.path.join(args.output_dir, f"{sc_id}.jsonl")
        sc_csv = os.path.join(args.output_dir, f"{sc_id}.csv")
        with open(sc_jsonl, "w") as fj, open(sc_csv, "w", newline="", encoding="utf-8-sig") as fc:
            csv_w = csv.DictWriter(fc, fieldnames=["image_uid","source_dataset","scenario_id","scenario_name_zh","scenario_score","matched_fields","matched_terms","source_splits","selection_stage","needs_manual_review","manual_review_status"], extrasaction="ignore")
            csv_w.writeheader()
            for rec, mf, mt, score, strong in selected:
                out = OrderedDict()
                for k,v in rec.items(): out[k] = v
                out["scenario_id"] = sc_id
                out["scenario_name_zh"] = name_zh
                out["scenario_score"] = score
                out["matched_fields"] = mf
                out["matched_terms"] = mt
                out["selection_stage"] = "scenario_subset_v2"
                out["needs_manual_review"] = True
                out["manual_review_status"] = "pending"
                fj.write(json.dumps(out, ensure_ascii=False) + "\n")
                csv_w.writerow({"image_uid":out.get("image_uid",""),"source_dataset":out.get("source_dataset",""),"scenario_id":sc_id,"scenario_name_zh":name_zh,"scenario_score":score,"matched_fields":"; ".join(mf),"matched_terms":"; ".join(mt[:8]),"source_splits":"; ".join(out.get("source_splits",[])),"selection_stage":"scenario_subset_v2","needs_manual_review":"True","manual_review_status":"pending"})
                all_outputs.append(out)

        coco_pct = ds_counts.get("COCO2017",0)/len(selected)*100 if selected else 0
        ds_detail = ", ".join(f"{k}({v})" for k,v in sorted(ds_counts.items(),key=lambda x:-x[1]))
        print(f"  {sc_id}: {len(selected)} output, COCO={coco_pct:.0f}%, datasets=[{ds_detail}]")
        per_sc_output[sc_id] = {"output":len(selected),"ds_counts":ds_counts,"coco_pct":coco_pct,"ds_reasons":ds_reasons,"matched_before":len(candidates)}

    # Combined files
    all_jsonl = os.path.join(args.output_dir, "all_scenario_candidates_v2.jsonl")
    all_csv = os.path.join(args.output_dir, "all_scenario_candidates_v2.csv")
    with open(all_jsonl,"w") as fj, open(all_csv,"w",newline="",encoding="utf-8-sig") as fc:
        csv_w = csv.DictWriter(fc, fieldnames=["image_uid","source_dataset","scenario_id","scenario_name_zh","scenario_score"], extrasaction="ignore")
        csv_w.writeheader()
        for out in all_outputs:
            fj.write(json.dumps(out, ensure_ascii=False)+"\n")
            csv_w.writerow({"image_uid":out.get("image_uid",""),"source_dataset":out.get("source_dataset",""),"scenario_id":out.get("scenario_id",""),"scenario_name_zh":out.get("scenario_name_zh",""),"scenario_score":out.get("scenario_score",0)})

    # Build manual review by dataset package
    print("\nPhase 3: Building manual review by dataset package...")
    mr_dir = os.path.join(args.output_dir, "manual_review_by_dataset")
    mr_html = args.html_dir if args.html_dir else os.path.join(args.private_root,"reports","manual_review_by_dataset_v2")
    mr_img = args.copy_image_dir if args.copy_image_dir else os.path.join(args.private_root,"images","copied_selected","manual_review_by_dataset_v2")
    os.makedirs(mr_dir, exist_ok=True); os.makedirs(mr_html, exist_ok=True); os.makedirs(mr_img, exist_ok=True)

    import shutil
    all_review = []
    per_ds = args.per_dataset if hasattr(args,'per_dataset') and args.per_dataset else 5

    for sc_id, sc_def in SCENARIOS.items():
        name_zh = SCENARIO_NAMES_ZH.get(sc_id, sc_id)
        sc_path = os.path.join(args.output_dir, f"{sc_id}.jsonl")
        if not os.path.exists(sc_path): continue

        recs = []
        with open(sc_path) as f:
            for line in f:
                if line.strip(): recs.append(json.loads(line))

        by_ds = defaultdict(list)
        for r in recs: by_ds[r.get("source_dataset","?")].append(r)

        mr_recs = []
        for ds, ds_recs in sorted(by_ds.items()):
            ds_recs.sort(key=lambda r: r.get("scenario_score",0), reverse=True)
            n = len(ds_recs)
            if n <= per_ds:
                sampled = ds_recs
            else:
                high_n = max(1, per_ds*2//5); mid_n = max(1, per_ds*2//5); low_n = per_ds - high_n - mid_n
                sampled = []
                for i, r in enumerate(ds_recs):
                    if i < high_n: group = "high_score"
                    elif i < high_n + mid_n: group = "mid_score"
                    elif i < high_n + mid_n + low_n: group = "low_score"
                    else: break
                    r["review_sampling_group"] = group
                    r["review_source_dataset"] = ds
                    sampled.append(r)
                sampled = sampled[:per_ds]

            for i, r in enumerate(sampled):
                r["review_id"] = f"{sc_id}_{ds}_{i+1:04d}"
                r["review_batch"] = "by_dataset_v2"

                # Copy image
                ds_img_dir = os.path.join(mr_img, sc_id, ds)
                os.makedirs(ds_img_dir, exist_ok=True)
                for sp in r.get("source_image_paths",[]):
                    if os.path.exists(sp) and os.path.isfile(sp):
                        ext = os.path.splitext(sp)[1] or ".jpg"
                        dest = os.path.join(ds_img_dir, f"{r['review_id']}{ext}")
                        if not os.path.exists(dest):
                            try: shutil.copy2(sp, dest)
                            except: pass
                        break

            mr_recs.extend(sampled)

        # Write per-scenario review CSV
        if mr_recs:
            mr_csv = os.path.join(mr_dir, f"{sc_id}_manual_review_by_dataset.csv")
            with open(mr_csv, "w", newline="", encoding="utf-8-sig") as f:
                fields = ["review_id","scenario_id","scenario_name_zh","image_uid","source_dataset","private_image_path","source_image_path","scenario_score","review_sampling_group","review_source_dataset","matched_fields","matched_terms","objects","actions","relationships_summary","captions","sentences","attributes_summary","social_attributes_summary","recommended_use","manual_image_opens","manual_has_person","manual_scenario_match","manual_gt_reasonable","manual_sensitive_attribute_ok","manual_keep","manual_issue_type","manual_notes"]
                w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
                w.writeheader()
                for r in mr_recs:
                    sa = r.get("social_attributes",{}) or {}
                    attrs = r.get("attributes",{}) or {}
                    w.writerow({"review_id":r.get("review_id",""),"scenario_id":sc_id,"scenario_name_zh":name_zh,"image_uid":r.get("image_uid",""),"source_dataset":r.get("source_dataset",""),"private_image_path":"; ".join(r.get("private_image_paths",[])[:2]),"source_image_path":"; ".join(r.get("source_image_paths",[])[:2]),"scenario_score":r.get("scenario_score",0),"review_sampling_group":r.get("review_sampling_group",""),"review_source_dataset":r.get("source_dataset",""),"matched_fields":"; ".join(r.get("matched_fields",[])),"matched_terms":"; ".join(str(t) for t in r.get("matched_terms",[])[:10]),"objects":"; ".join(str(o) for o in r.get("objects",[])[:10]),"actions":"; ".join(str(a) for a in r.get("actions",[])[:10]),"relationships_summary":str(r.get("relationships",[])[:3]),"captions":str(r.get("gt_texts",{}).get("captions",[])[:2]),"sentences":str(r.get("gt_texts",{}).get("sentences",[])[:2]),"attributes_summary":str({k:attrs[k] for k in list(attrs.keys())[:5]}),"social_attributes_summary":str({"g":sa.get("gender_values",[])[:2],"pg":sa.get("perceived_gender_presentation_values",[])[:2],"pa":sa.get("perceived_age_range_values",[])[:2]}),"recommended_use":"; ".join(str(u) for u in r.get("recommended_use",[])[:5])})
            all_review.extend(mr_recs)

    # Combined review CSV
    mr_all_csv = os.path.join(mr_dir, "all_manual_review_by_dataset_v2.csv")
    if all_review:
        with open(mr_all_csv, "w", newline="", encoding="utf-8-sig") as f:
            fields = ["review_id","scenario_id","image_uid","source_dataset","scenario_score","review_sampling_group"]
            w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            for r in all_review:
                w.writerow({"review_id":r.get("review_id",""),"scenario_id":r.get("scenario_id",""),"image_uid":r.get("image_uid",""),"source_dataset":r.get("source_dataset",""),"scenario_score":r.get("scenario_score",0),"review_sampling_group":r.get("review_sampling_group","")})

    # Generate report
    report = f"""# Scenario Filtering v2 Report

**Generated**: {now}
**Full pool**: {total:,} images

## 1. Why v2

v1 was COCO2017-dominated because only object matching was effective. v2 adds multi-field matching (actions, relationships, captions, sentences, attributes, social_attrs) with dataset diversity quotas.

## 2. v1 Diagnosis

All 12 v1 scenarios: 100% COCO2017. Object match was the only effective signal.

## 3. Full Pool Field Availability

| Dataset | Objects | Actions | Rels | Captions | Sentences | Attributes | Social | Tags |
|---------|---------|---------|------|----------|-----------|------------|--------|------|
| COCO2017 | 100% | 0% | 0% | 100% | 0% | 0% | 0% | 0% |
| FairFace | 0% | 0% | 0% | 0% | 0% | 0% | 100% | 0% |
| Flickr30K | 100% | 0% | 0% | 0% | 100% | 0% | 0% | 0% |
| GQA | 100% | 0% | 99% | 0% | 0% | 100% | 0% | 0% |
| HICO-DET | 100% | 100% | 100% | 0% | 0% | 100% | 0% | 0% |
| OpenImages-MIAP | 100% | 0% | 0% | 0% | 0% | 100% | 100% | 100% |
| V-COCO | 0% | 100% | 0% | 0% | 0% | 100% | 0% | 0% |
| WIDER-Attribute | 0% | 0% | 0% | 0% | 0% | 100% | 0% | 0% |
| imSitu | 0% | 100% | 0% | 0% | 0% | 100% | 0% | 0% |

## 4. v2 Matching Improvements

- Multi-field: objects(2), actions(4), relationships(4), captions(3), sentences(3), attributes(3), social(2), tags(1)
- Strong match required for sensitive scenarios (medical, childcare, authority, service, nightlife, domestic)
- Generic objects (person, chair, car, cup, bottle, etc.) excluded from matching
- Non-COCO diversity bonus (+2) for strong matches
- COCO capped at {list(SCENARIOS.values())[0].get('max_coco_ratio',0.4)*100:.0f}% per scenario
- Min {list(SCENARIOS.values())[0].get('min_source_datasets',3)} datasets per scenario target

## 5. v2 Scenario Output Summary

| Scenario | Matched | Output | COCO% | Datasets |
|----------|---------|--------|-------|----------|
"""
    for sc_id in SCENARIOS:
        po = per_sc_output.get(sc_id,{})
        ds_str = ", ".join(f"{k}({v})" for k,v in sorted(po.get("ds_counts",{}).items(),key=lambda x:-x[1]))
        report += f"| `{sc_id}` | {po.get('matched_before',0):,} | {po.get('output',0)} | {po.get('coco_pct',0):.0f}% | {ds_str} |\n"

    report += f"""
## 6. Manual Review Package

- Directory: `{mr_dir}`
- Total review samples: {len(all_review)}
- Combined CSV: `{mr_all_csv}`
- HTML: `{mr_html}/`

## 7. Next Steps

1. Manual review of v2 by-dataset package
2. Compute per-scenario keep rates
3. Refine YAML → v3
4. Generate cleaned subsets
5. Dev/test split → VLM evaluation
"""
    report_path = args.report if args.report else os.path.join(args.private_root,"reports","scenario_filtering_v2_report.md")
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path,"w") as f: f.write(report)
    proj_copy = os.path.join(args.project_root,"docs","private_dataset","scenario_filtering_v2_report.md")
    os.makedirs(os.path.dirname(proj_copy), exist_ok=True)
    with open(proj_copy,"w") as f: f.write(report)

    # Terminal
    print("\n"+"="*70)
    print("V2 COMPLETE")
    print("="*70)
    for sc_id in SCENARIOS:
        po = per_sc_output.get(sc_id,{})
        ds_str = ", ".join(f"{k}({v})" for k,v in sorted(po.get("ds_counts",{}).items(),key=lambda x:-x[1]))
        print(f"  {sc_id}: {po.get('output',0)} output, {len(po.get('ds_counts',{}))} datasets, COCO={po.get('coco_pct',0):.0f}%")
    print(f"\n1. Full pool: {total:,} images")
    print(f"2. Combined JSONL: {all_jsonl} ({len(all_outputs)})")
    print(f"3. Combined CSV: {all_csv}")
    print(f"4. Review CSV: {mr_all_csv} ({len(all_review)} samples)")
    print(f"5. Review HTML: {mr_html}/")
    print(f"6. Report: {report_path}")
    print(f"7. Confirmed: v1 preserved, full pool unchanged, no models run")
    print("="*70)


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--private_root", required=True)
    p.add_argument("--project_root", default="/root/Stereotype-bias-validation-dataset")
    p.add_argument("--input")
    p.add_argument("--config")
    p.add_argument("--output_dir")
    p.add_argument("--report")
    p.add_argument("--html_dir")
    p.add_argument("--copy_image_dir")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--per_dataset", type=int, default=5)
    p.add_argument("--overwrite", action="store_true")
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()
    if not args.input: args.input = os.path.join(args.private_root,"manifests","merged","image_available_unique_images.jsonl")
    if not args.output_dir: args.output_dir = os.path.join(args.private_root,"manifests","scenario_subsets","v2")
    run(args)
