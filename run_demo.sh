#!/usr/bin/env bash
# ============================================================
# Doodle Recruitment System - Demo
# Evaluates a test GitHub candidate end-to-end:
#   fetch -> preprocess -> engineer features -> predict
#
# Usage:
#   ./run_demo.sh             (uses default test user: octocat)
#   ./run_demo.sh torvalds    (evaluate a specific user)
#
# Requires: trained model at models/rf_model.pkl
# Optional: export GITHUB_TOKEN for reliable API access
# ============================================================
set -euo pipefail

USERNAME="${1:-octocat}"

echo
echo "=============================================="
echo " Doodle Recruitment Demo - evaluating \"$USERNAME\""
echo "=============================================="

if python main.py "$USERNAME"; then
    echo "Demo completed successfully."
else
    echo
    echo "[!] Demo failed. Check that models/rf_model.pkl exists"
    echo "    (run: python -m src.models.classifier) and that"
    echo "    GITHUB_TOKEN is set if the API rate-limits you."
    exit 1
fi
