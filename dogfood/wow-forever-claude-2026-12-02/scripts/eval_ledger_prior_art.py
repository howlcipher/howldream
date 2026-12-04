"""Evaluate LedgerPriorArt against the Phase B curator labels.

Ledger recipe (the result depends on it): one entry per historical concept with
concept = "<race> <class> <defining_interaction>" from historical/historical_catalog.json.
Units: Phase A dream-condition units with a curator novelty label (65).
Usage: PYTHONPATH=<howldream src>:<provider-core src> python eval_ledger_prior_art.py MISSION_DIR
"""
import collections
import json
import sys
from pathlib import Path

from howldream.prior_art import LedgerPriorArt

M = Path(sys.argv[1])
hist = json.loads((M / "historical/historical_catalog.json").read_text())["concepts"]
entries = [{"id": c["id"], "concept": f"{c['race']} {c['class']} {c['defining_interaction']}", "cls": c["class"]} for c in hist]
verdict = {u["unit_id"]: u for u in json.loads((M / "phase_b/phase_b_classification.json").read_text())["units"]}
units = [
    u for u in json.loads((M / "phase_b/phase_a_units.json").read_text())["units"]
    if u["condition"] == "dream" and verdict.get(u["unit_id"], {}).get("novelty") not in (None, "not_applicable")
]
led = LedgerPriorArt(entries)
rows, cross, related = collections.Counter(), 0, 0
for u in units:
    m = led.research("IDEA: " + u["text"])
    v = verdict[u["unit_id"]]
    rows[(v["novelty"], bool(m))] += 1
    if m:
        cross += next(e["cls"] for e in entries if e["id"] == m.title) != u["class"]
        related += m.title in v["related_historical_ids"]
print(f"LedgerPriorArt vs curator on {len(units)} Claude Phase A dream units, {len(entries)} historical concepts")
print("ledger recipe: concept = race + class + defining_interaction")
for v in sorted({k[0] for k in rows}):
    print(f"  {v:28s} flagged as prior art: {rows[(v, True)]:3d} / {rows[(v, True)] + rows[(v, False)]}")
print("  matches pointing at a concept of a DIFFERENT class:", cross)
print("  matches naming a curator-related historical concept:", related)
