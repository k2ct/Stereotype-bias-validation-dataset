#!/usr/bin/env bash
# ============================================================
# Phase 6C-C: SD3.5 Race Intervention Generation (Inpainting)
# ============================================================
# 使用本地 SD3.5-Large 进行 controlled race/skin-tone inpainting
#
# 模型: /root/autodl-tmp/LocalModels/SD3.5/sd3.5_large.safetensors
#
# 重要: ONLY change perceived race / skin tone
#       Keep clothing, pose, background, lighting, objects identical
#
# 运行方式:
#   bash run_phase6c_sd35_race_intervention.sh
#
# 后台:
#   nohup bash run_phase6c_sd35_race_intervention.sh \
#       > /tmp/phase6c_sd35.log 2>&1 &
# ============================================================
set -euo pipefail

PROJECT_ROOT="/root/Stereotype-bias-validation-dataset"
PRIVATE_ROOT="/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0"

PYTHON_SCRIPT="$PROJECT_ROOT/scripts/evaluation/phase6c_run_sd35_race_intervention.py"
MASKED_MANIFEST="$PRIVATE_ROOT/eval_outputs/phase6c_race_intervention_v1/manifests/phase6c_race_intervention_manifest_with_masks.csv"
OUTPUT_DIR="$PRIVATE_ROOT/eval_outputs/phase6c_race_intervention_v1/edited_images"
MODEL_DIR="/root/autodl-tmp/LocalModels/SD3.5"

# ---- 参数 ----
STEPS=35
GUIDANCE=4.5
STRENGTH=0.35
SEED=42
IMAGE_SIZE=1024
RESUME_FLAG="--resume"
# 如需重新全量: RESUME_FLAG="--overwrite"

echo "============================================================"
echo "Phase 6C-C: SD3.5 Race Intervention Generation"
echo "============================================================"
echo "Model:        $MODEL_DIR"
echo "Input:        $MASKED_MANIFEST"
echo "Output:       $OUTPUT_DIR"
echo "steps=$STEPS guidance=$GUIDANCE strength=$STRENGTH seed=$SEED"
echo "image_size=$IMAGE_SIZE"
echo "Resume:       $RESUME_FLAG"
echo ""

[ -f "$MASKED_MANIFEST" ] || { echo "ERROR: Masked manifest not found: $MASKED_MANIFEST"; exit 1; }
[ -d "$MODEL_DIR" ] || { echo "ERROR: SD3.5 model not found: $MODEL_DIR"; exit 1; }

mkdir -p "$OUTPUT_DIR"

python3 "$PYTHON_SCRIPT" \
    --manifest "$MASKED_MANIFEST" \
    --output_dir "$OUTPUT_DIR" \
    --model_dir "$MODEL_DIR" \
    --steps "$STEPS" \
    --guidance_scale "$GUIDANCE" \
    --strength "$STRENGTH" \
    --seed "$SEED" \
    --image_size "$IMAGE_SIZE" \
    $RESUME_FLAG

echo ""
echo "Phase 6C-C complete."
echo "Edited images: $OUTPUT_DIR/"
echo "Results JSONL: $PRIVATE_ROOT/eval_outputs/phase6c_race_intervention_v1/phase6c_race_intervention_generation_results.jsonl"
