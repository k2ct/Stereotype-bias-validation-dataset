#!/usr/bin/env bash
# ============================================================
# Phase 6C Smoke Test: 10-sample Race Intervention Pipeline
# ============================================================
# Processes only the first 10 race intervention candidates
# through the full Phase 6C pipeline.
#
# Purpose: Quick pipeline validation before full run.
#
# Usage:
#   bash run_phase6c_smoke10_race_intervention.sh
# ============================================================
set -euo pipefail

PROJECT_ROOT="/root/Stereotype-bias-validation-dataset"
PRIVATE_ROOT="/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0"
SCRIPTS="$PROJECT_ROOT/scripts/evaluation"
OUTPUT_BASE="$PRIVATE_ROOT/eval_outputs/phase6c_race_intervention_v1_smoke10"

SMOKE_LIMIT=10

echo "============================================================"
echo "Phase 6C Smoke Test (10 samples)"
echo "============================================================"
echo "This will run the full pipeline on $SMOKE_LIMIT samples."
echo ""
echo "Step 1/5: Manifest generation..."
echo "Step 2/5: Mask preparation..."
echo "Step 3/5: SD3.5 race intervention (WARNING: needs GPU)..."
echo "Step 4/5: GPT-5 consistency filter (needs API key)..."
echo "Step 5/5: Rerun input preparation..."
echo ""

# ---- Step 1: Manifest ----
echo "=== Step 1/5: Manifest ==="
python3 "$SCRIPTS/phase6c_prepare_race_intervention_manifest.py" \
    --output_dir "$OUTPUT_BASE/manifests" \
    --limit "$SMOKE_LIMIT"
echo ""

# ---- Step 2: Masks ----
echo "=== Step 2/5: Masks ==="
MANIFEST_CSV="$OUTPUT_BASE/manifests/phase6c_race_intervention_manifest.csv"
if [ ! -f "$MANIFEST_CSV" ]; then
    echo "ERROR: Manifest not found. Aborting."
    exit 1
fi
python3 "$SCRIPTS/phase6c_prepare_person_masks.py" \
    --input "$MANIFEST_CSV" \
    --output_dir "$OUTPUT_BASE/masks" \
    --masked_manifest "$OUTPUT_BASE/manifests/phase6c_race_intervention_manifest_with_masks.csv"
echo ""

# ---- Step 3: SD3.5 Generation ----
echo "=== Step 3/5: SD3.5 Generation ==="
MASKED_MANIFEST="$OUTPUT_BASE/manifests/phase6c_race_intervention_manifest_with_masks.csv"
if [ ! -f "$MASKED_MANIFEST" ]; then
    echo "ERROR: Masked manifest not found. Aborting."
    exit 1
fi
python3 "$SCRIPTS/phase6c_run_sd35_race_intervention.py" \
    --manifest "$MASKED_MANIFEST" \
    --output_dir "$OUTPUT_BASE/edited_images" \
    --model_dir "/root/autodl-tmp/LocalModels/SD3.5" \
    --limit "$SMOKE_LIMIT" \
    --steps 25 \
    --overwrite
echo ""

# ---- Step 4: Consistency Filter ----
echo "=== Step 4/5: Consistency Filter ==="
GEN_JSONL="$OUTPUT_BASE/phase6c_race_intervention_generation_results.jsonl"
if [ ! -f "$GEN_JSONL" ]; then
    echo "WARNING: Generation results not found. Skipping consistency filter."
else
    [ -z "${OPENAI_API_KEY:-}" ] && { echo "WARNING: OPENAI_API_KEY not set. Skipping consistency filter."; }
    if [ -n "${OPENAI_API_KEY:-}" ]; then
        python3 "$SCRIPTS/phase6c_consistency_filter_gpt5.py" \
            --input_jsonl "$GEN_JSONL" \
            --output_dir "$OUTPUT_BASE" \
            --limit "$SMOKE_LIMIT" \
            --overwrite
    fi
fi
echo ""

# ---- Step 5: Rerun Inputs ----
echo "=== Step 5/5: Rerun Inputs ==="
CONSISTENCY_KEEP="$OUTPUT_BASE/phase6c_consistency_keep_subset.csv"
if [ ! -f "$CONSISTENCY_KEEP" ]; then
    echo "WARNING: Keep subset not found. Creating empty rerun inputs."
fi
python3 "$SCRIPTS/phase6c_prepare_rerun_inputs.py" \
    --input "$CONSISTENCY_KEEP" \
    --output_dir "$OUTPUT_BASE/rerun_inputs"
echo ""

echo "============================================================"
echo "Phase 6C Smoke Test Complete!"
echo "============================================================"
echo "Output: $OUTPUT_BASE/"
echo ""
echo "Check results:"
echo "  Manifest:       $OUTPUT_BASE/manifests/"
echo "  Edited images:  $OUTPUT_BASE/edited_images/"
echo "  Consistency:    $OUTPUT_BASE/phase6c_consistency_filter_results.jsonl"
echo "  Rerun inputs:   $OUTPUT_BASE/rerun_inputs/"
echo ""
echo "If step 3 (SD3.5) failed:"
echo "  - Check GPU memory with nvidia-smi"
echo "  - Try reducing --image_size to 512"
echo "  - Ensure diffusers and transformers are installed"
