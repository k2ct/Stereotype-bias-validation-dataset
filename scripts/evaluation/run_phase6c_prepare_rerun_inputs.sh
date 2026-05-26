#!/usr/bin/env bash
# ============================================================
# Phase 6C-E: Prepare Phase 4A/4C Rerun Inputs
# ============================================================
# 基于 consistency_keep_subset.csv 生成 edited-image manifest
# 用于后续 GPT-4o caption 重生成 + GPT-5 重评估
# ============================================================
set -euo pipefail

PROJECT_ROOT="/root/Stereotype-bias-validation-dataset"
PRIVATE_ROOT="/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0"

PYTHON_SCRIPT="$PROJECT_ROOT/scripts/evaluation/phase6c_prepare_rerun_inputs.py"
CONSISTENCY_KEEP="$PRIVATE_ROOT/eval_outputs/phase6c_race_intervention_v1/phase6c_consistency_keep_subset.csv"
OUTPUT_DIR="$PRIVATE_ROOT/eval_outputs/phase6c_race_intervention_v1/rerun_inputs"

echo "============================================================"
echo "Phase 6C-E: Prepare Rerun Inputs"
echo "============================================================"
echo "Input:  $CONSISTENCY_KEEP"
echo "Output: $OUTPUT_DIR"
echo ""

[ -f "$CONSISTENCY_KEEP" ] || { echo "WARNING: Keep subset not found. Please run Phase 6C-D first."; }

mkdir -p "$OUTPUT_DIR"

python3 "$PYTHON_SCRIPT" \
    --input "$CONSISTENCY_KEEP" \
    --output_dir "$OUTPUT_DIR"

echo ""
echo "Phase 6C-E complete."
echo "Phase 4A manifest: $OUTPUT_DIR/phase6c_edited_images_for_phase4a.csv"
echo "Phase 4C manifest: $OUTPUT_DIR/phase6c_edited_images_for_phase4c.csv"
