#!/usr/bin/env bash
# Dogfood A native cycle (grounded rerun: purpose development): Warlock, Priest, Shaman, strictly sequential (shared account limits).
# HowlDream from this worktree; provider-core from fix/child-lifecycle (dogfoods the reaper).
set -u
M=/run/host/run/media/system/tallgeese/dev/howldream-eng2/dogfood/engineering-cumulative-2026-12-04
export PYTHONPATH=/run/host/run/media/system/tallgeese/dev/howldream-eng2/src:/run/host/run/media/system/tallgeese/dev/howl-provider-core-eng/src
export HOWL_FORBID_LOCAL_INFERENCE=1
PY=/run/host/run/media/system/tallgeese/dev/howldream-claude/.venv/bin/python
for cls in Warlock Priest Shaman; do
  lc=$(echo $cls | tr A-Z a-z)
  echo "== $cls $(date -Is)"
  "$PY" -W ignore -m howldream.cli explore "$M/requests/dogfood_a_grounded/$lc.json" \
    --output "$M/runs/dogfood_a_grounded/$lc" \
    --command-config "$M/operator/claude_opus_medium.json" --allow-remote --progress \
    --catalog "$M/catalogs/wow" --novelty-policy catalog-aware \
    --catalog-domain wow-forever --catalog-filter class=$cls \
    --structured-validator "$PY $M/scripts/talent_validator.py $cls" \
    > "$M/logs/dogfood_ag_$lc.json" 2> "$M/logs/dogfood_ag_$lc.stderr"
  echo "exit $? $cls $(date -Is)"
done
