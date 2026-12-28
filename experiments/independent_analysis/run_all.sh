#!/usr/bin/env bash
# Re-run every independent analysis script and write its output to outputs/. Read-only; no model calls.
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
mkdir -p outputs
for f in gate_null flaws behaviour learning contributions; do
  (cd scripts/run1 && python3 "$f.py") > "outputs/run1_$f.txt"
done
for f in failure funnel agreement judge_audit candidates counterfactual cf_validate pool_ceiling gatetable p_rewrites p_memory h1 h1_effort stats_audit; do
  (cd scripts/run2 && python3 "$f.py") > "outputs/run2_$f.txt"
done
echo "done: $(ls outputs | wc -l) output files"
