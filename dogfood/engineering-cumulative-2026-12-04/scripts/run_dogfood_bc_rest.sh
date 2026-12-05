#!/usr/bin/env bash
# Continuation after run_dogfood_bc.sh stopped at b_s2_compare (provider comparison would
# need 63 calls; budget 9). Remaining comparisons use the offline structured comparator.
set -euo pipefail
M=/run/host/run/media/system/tallgeese/dev/howldream-eng2/dogfood/engineering-cumulative-2026-12-04
export PYTHONPATH=/run/host/run/media/system/tallgeese/dev/howldream-eng2/src:/run/host/run/media/system/tallgeese/dev/howl-provider-core/src
export HOWL_FORBID_LOCAL_INFERENCE=1
PY=/run/host/run/media/system/tallgeese/dev/howldream-claude/.venv/bin/python
HD() { "$PY" -W ignore -m howldream.cli "$@"; }
CLAUDE="$M/operator/claude_opus_medium.json"; AGY="$M/operator/agy_hydrogen_medium.json"
only() { find "$1" -mindepth 1 -maxdepth 1 -type d -name 'hd-*' | head -1; }
step() { echo "== $1 $(date -Is)"; }
explore() { local name=$1 req=$2 out=$3 prof=$4; shift 4; step "$name"; set +e
  HD explore "$req" --output "$out" --command-config "$prof" --allow-remote --progress "$@" > "$M/logs/$name.json" 2> "$M/logs/$name.stderr"
  local rc=$?; set -e; echo "exit $rc $name"; [ $rc -le 1 ] || exit $rc; }
S2=$(only "$M/runs/dogfood_b/s2")
step b_s2_compare
HD catalog compare "$M/catalogs/arch" --run "$S2" --domain call-accounting --comparator structured \
  --scope-key approach --promote approach --record --cycle b-s2 > "$M/logs/b_s2_compare.json" || [ $? -le 1 ]
HD catalog cycles "$M/catalogs/arch" > "$M/logs/b_cycles.json" || true
[ -d "$M/catalogs/library" ] || HD catalog init "$M/catalogs/library" --workspace rural-library-outreach \
  --description "Serving homebound patrons of a small rural library"
explore c_claude "$M/requests/dogfood_c/library.json" "$M/runs/dogfood_c/claude" "$CLAUDE" --catalog "$M/catalogs/library" --novelty-policy independent
explore c_agy "$M/requests/dogfood_c/library.json" "$M/runs/dogfood_c/agy" "$AGY" --catalog "$M/catalogs/library" --novelty-policy independent
CC=$(only "$M/runs/dogfood_c/claude"); CA=$(only "$M/runs/dogfood_c/agy")
step c_claude_record
HD catalog compare "$M/catalogs/library" --run "$CC" --domain library-outreach --comparator structured \
  --scope-key channel --promote channel --record --cycle c-claude > "$M/logs/c_claude_compare.json" || [ $? -le 1 ]
step c_agy_vs_claude
HD catalog compare "$M/catalogs/library" --run "$CA" --domain library-outreach --comparator structured \
  --scope-key channel --promote channel --record --cycle c-agy > "$M/logs/c_agy_compare.json" || [ $? -le 1 ]
HD catalog cycles "$M/catalogs/library" > "$M/logs/c_cycles.json" || true
echo "== done $(date -Is)"
