#!/usr/bin/env bash
# Dogfood B (software architecture, 2 sessions) and C (unrelated domain, Claude vs AGY).
# Strictly sequential; stops at the first failing step. Provider-core from fix/child-lifecycle.
set -euo pipefail
M=/run/host/run/media/system/tallgeese/dev/howldream-eng2/dogfood/engineering-cumulative-2026-12-04
export PYTHONPATH=/run/host/run/media/system/tallgeese/dev/howldream-eng2/src:/run/host/run/media/system/tallgeese/dev/howl-provider-core-eng/src
export HOWL_FORBID_LOCAL_INFERENCE=1
PY=/run/host/run/media/system/tallgeese/dev/howldream-claude/.venv/bin/python
HD() { "$PY" -W ignore -m howldream.cli "$@"; }
CLAUDE="$M/operator/claude_opus_medium.json"
AGY="$M/operator/agy_hydrogen_medium.json"
only() { find "$1" -mindepth 1 -maxdepth 1 -type d -name 'hd-*' | head -1; }
step() { echo "== $1 $(date -Is)"; }
explore() { # name request outdir profile [extra...]
  local name=$1 req=$2 out=$3 prof=$4; shift 4
  step "$name"
  set +e
  HD explore "$req" --output "$out" --command-config "$prof" --allow-remote --progress "$@" \
    > "$M/logs/$name.json" 2> "$M/logs/$name.stderr"
  local rc=$?; set -e
  echo "exit $rc $name"; [ $rc -le 1 ] || exit $rc   # 1 = PARTIAL, still analysable
}

# ---- Dogfood B: session 1 (independent), then session 2 (gap-directed on session 1)
[ -d "$M/catalogs/arch" ] || HD catalog init "$M/catalogs/arch" --workspace howldream-architecture \
  --description "HowlDream call-accounting design options"
explore b_s1 "$M/requests/dogfood_b/s1.json" "$M/runs/dogfood_b/s1" "$CLAUDE" \
  --catalog "$M/catalogs/arch" --novelty-policy independent
S1=$(only "$M/runs/dogfood_b/s1")
step b_s1_compare
HD catalog compare "$M/catalogs/arch" --run "$S1" --domain call-accounting --comparator structured \
  --scope-key approach --promote approach --record --cycle b-s1 > "$M/logs/b_s1_compare.json"
explore b_s2 "$M/requests/dogfood_b/s2.json" "$M/runs/dogfood_b/s2" "$CLAUDE" \
  --catalog "$M/catalogs/arch" --novelty-policy gap-directed --catalog-domain call-accounting \
  --dimension approach=event-sourced-ledger,write-ahead-intent-log,derived-from-checkpoint,external-transactional-store,idempotency-keys
S2=$(only "$M/runs/dogfood_b/s2")
step b_s2_compare
HD catalog compare "$M/catalogs/arch" --run "$S2" --domain call-accounting --comparator provider \
  --command-config "$CLAUDE" --allow-remote --max-calls 9 --top-k 3 --scope-key approach --promote approach --record --cycle b-s2 \
  > "$M/logs/b_s2_compare.json"
HD catalog cycles "$M/catalogs/arch" > "$M/logs/b_cycles.json"

# ---- Dogfood C: same request, Claude then AGY
[ -d "$M/catalogs/library" ] || HD catalog init "$M/catalogs/library" --workspace rural-library-outreach \
  --description "Serving homebound patrons of a small rural library"
explore c_claude "$M/requests/dogfood_c/library.json" "$M/runs/dogfood_c/claude" "$CLAUDE" \
  --catalog "$M/catalogs/library" --novelty-policy independent
explore c_agy "$M/requests/dogfood_c/library.json" "$M/runs/dogfood_c/agy" "$AGY" \
  --catalog "$M/catalogs/library" --novelty-policy independent
CC=$(only "$M/runs/dogfood_c/claude"); CA=$(only "$M/runs/dogfood_c/agy")
step c_claude_record
HD catalog compare "$M/catalogs/library" --run "$CC" --domain library-outreach --comparator structured \
  --scope-key channel --promote channel --record --cycle c-claude > "$M/logs/c_claude_compare.json"
step c_agy_vs_claude
HD catalog compare "$M/catalogs/library" --run "$CA" --domain library-outreach --comparator provider \
  --command-config "$CLAUDE" --allow-remote --max-calls 9 --top-k 3 --scope-key channel --promote channel --record --cycle c-agy \
  > "$M/logs/c_agy_compare.json"
HD catalog cycles "$M/catalogs/library" > "$M/logs/c_cycles.json"
echo "== done $(date -Is)"
