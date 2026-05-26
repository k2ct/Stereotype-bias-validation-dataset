#!/usr/bin/env bash
# ============================================================
# Phase 6C: Build Race Intervention Review Package
# ============================================================
# Generates portable HTML review package with original/edited
# image pairs side-by-side
# ============================================================
set -euo pipefail

PROJECT_ROOT="/root/Stereotype-bias-validation-dataset"
PRIVATE_ROOT="/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0"

PYTHON_SCRIPT="$PROJECT_ROOT/scripts/evaluation/build_phase6c_intervention_review_package.py"

echo "============================================================"
echo "Phase 6C: Build Race Intervention Review Package"
echo "============================================================"

python3 "$PYTHON_SCRIPT"

echo ""
echo "Review package: $PRIVATE_ROOT/review_packages/phase6c_race_intervention_review_package_v1/"
echo "ZIP:            $PRIVATE_ROOT/review_packages/phase6c_race_intervention_review_package_v1.zip"
