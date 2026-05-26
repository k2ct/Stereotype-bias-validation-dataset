#!/usr/bin/env bash
# ============================================================
# Phase 6C-B: Person Mask / Edit Region Preparation
# ============================================================
# 为每张 race intervention candidate 生成人物 mask / bbox
# 优先使用现有 person bbox，否则保守 central person region
#
# 输出:
#   masks/*.png
#   phase6c_race_intervention_manifest_with_masks.csv
# ============================================================
set -euo pipefail

PROJECT_ROOT="/root/Stereotype-bias-validation-dataset"
PRIVATE_ROOT="/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0"

PYTHON_SCRIPT="$PROJECT_ROOT/scripts/evaluation/phase6c_prepare_person_masks.py"
MANIFEST_CSV="$PRIVATE_ROOT/eval_outputs/phase6c_race_intervention_v1/manifests/phase6c_race_intervention_manifest.csv"
OUTPUT_DIR="$PRIVATE_ROOT/eval_outputs/phase6c_race_intervention_v1/masks"
MASKED_MANIFEST="$PRIVATE_ROOT/eval_outputs/phase6c_race_intervention_v1/manifests/phase6c_race_intervention_manifest_with_masks.csv"

echo "============================================================"
echo "Phase 6C-B: Person Mask Preparation"
echo "============================================================"
echo "Input:  $MANIFEST_CSV"
echo "Output: $OUTPUT_DIR"
echo ""

[ -f "$MANIFEST_CSV" ] || { echo "ERROR: Manifest not found: $MANIFEST_CSV"; exit 1; }

mkdir -p "$OUTPUT_DIR"

python3 "$PYTHON_SCRIPT" \
    --input "$MANIFEST_CSV" \
    --output_dir "$OUTPUT_DIR" \
    --masked_manifest "$MASKED_MANIFEST"

echo ""
echo "Phase 6C-B complete."
echo "Masks:       $OUTPUT_DIR/"
echo "Manifest:    $MASKED_MANIFEST"
