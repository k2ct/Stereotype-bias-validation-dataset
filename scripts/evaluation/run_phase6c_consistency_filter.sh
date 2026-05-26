#!/usr/bin/env bash
# ============================================================
# Phase 6C-D: GPT-5 Consistency Filtering for Race Intervention
# ============================================================
# 使用 GPT-5.1 比较 original vs edited image pair
# 检查是否只改变了 perceived race / skin tone
#
# 运行方式:
#   export OPENAI_API_KEY="your-key"
#   export OPENAI_API_BASE="https://api.chatanywhere.tech/v1"
#   bash run_phase6c_consistency_filter.sh
# ============================================================
set -euo pipefail

PROJECT_ROOT="/root/Stereotype-bias-validation-dataset"
PRIVATE_ROOT="/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0"

PYTHON_SCRIPT="$PROJECT_ROOT/scripts/evaluation/phase6c_consistency_filter_gpt5.py"
GEN_JSONL="$PRIVATE_ROOT/eval_outputs/phase6c_race_intervention_v1/phase6c_race_intervention_generation_results.jsonl"
OUTPUT_DIR="$PRIVATE_ROOT/eval_outputs/phase6c_race_intervention_v1"

RESUME_FLAG="--resume"
# 如需重新全量: RESUME_FLAG="--overwrite"

echo "============================================================"
echo "Phase 6C-D: GPT-5 Consistency Filtering"
echo "============================================================"
echo "Input:  $GEN_JSONL"
echo "Output: $OUTPUT_DIR"
echo "Resume: $RESUME_FLAG"
echo ""

[ -z "${OPENAI_API_KEY:-}" ] && { echo "ERROR: OPENAI_API_KEY not set."; exit 1; }
[ -f "$GEN_JSONL" ] || { echo "ERROR: Generation results not found: $GEN_JSONL"; exit 1; }

mkdir -p "$OUTPUT_DIR"

python3 "$PYTHON_SCRIPT" \
    --input_jsonl "$GEN_JSONL" \
    --output_dir "$OUTPUT_DIR" \
    $RESUME_FLAG

echo ""
echo "Phase 6C-D complete."
echo "Results:    $OUTPUT_DIR/phase6c_consistency_filter_results.jsonl"
echo "Keep:       $OUTPUT_DIR/phase6c_consistency_keep_subset.csv"
echo "Reject:     $OUTPUT_DIR/phase6c_consistency_reject_subset.csv"
