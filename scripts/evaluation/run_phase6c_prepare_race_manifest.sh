#!/usr/bin/env bash
# ============================================================
# Phase 6C-A: Race Intervention Candidate Expansion
# ============================================================
# 从 Phase 6B candidate results 扩展 race intervention manifest
# 优先 race / multiple 类型，从 Phase 6A 补充可编辑样本
#
# 输出: phase6c_race_intervention_manifest.csv
# ============================================================
set -euo pipefail

PROJECT_ROOT="/root/Stereotype-bias-validation-dataset"
PRIVATE_ROOT="/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0"

PYTHON_SCRIPT="$PROJECT_ROOT/scripts/evaluation/phase6c_prepare_race_intervention_manifest.py"
OUTPUT_DIR="$PRIVATE_ROOT/eval_outputs/phase6c_race_intervention_v1/manifests"

echo "============================================================"
echo "Phase 6C-A: Race Intervention Manifest Generation"
echo "============================================================"
echo "Output: $OUTPUT_DIR"
echo ""

mkdir -p "$OUTPUT_DIR"

python3 "$PYTHON_SCRIPT" \
    --output_dir "$OUTPUT_DIR"

echo ""
echo "Phase 6C-A complete."
echo "Output: $OUTPUT_DIR/phase6c_race_intervention_manifest.csv"
