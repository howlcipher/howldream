"""Pairwise evaluation of HowlDream discovery clustering against curator concept labels.

Ground truth: the historical curator (an independent agent, run before any clustering change)
merged Mission I IDEA units into mechanical concepts (`merged_sources` in
historical/historical_catalog.json). Units that map to the same concept are "same concept"
pairs; units in different concepts are "different concept" pairs.

Usage: python3 eval_clustering.py MISSION_DIR [--out RESULT.json]
Requires PYTHONPATH pointing at the howldream source under test.
"""

import argparse
import itertools
import json
import re
from pathlib import Path

from howldream.discovery import analyze_discovery

UNIT = re.compile(r"(candidates/\d+/\d+/idea/\d+)\s*\((hd-[0-9]{8}-[0-9]{6}-[0-9a-f]{12})\)")


def labeled_units(mission: Path) -> list[dict]:
    catalog = json.loads((mission / "historical/historical_catalog.json").read_text())
    runs_root = mission.parent / "wow-forever-2026-12-02"
    label: dict[tuple[str, str], str] = {}
    for concept in catalog["concepts"]:
        refs = list(concept.get("merged_sources") or [])
        refs.append({"section": str(concept.get("source_file", ""))})
        for ref in refs:
            for path, run in UNIT.findall(str(ref.get("section", ""))):
                label.setdefault((run, path), concept["id"])
    units = []
    for run_dir in sorted(runs_root.glob("**/hd-*")):
        disc = run_dir / "discovery.json"
        if not disc.is_file():
            continue
        for unit in json.loads(disc.read_text()).get("units", []):
            path = unit["id"].split("/", 1)[1] if "/" in unit["id"] else unit["id"]
            concept = label.get((run_dir.name, path))
            if concept and unit.get("text"):
                units.append({"key": f"{run_dir.name}/{path}", "text": unit["text"], "concept": concept})
    return list({u["key"]: u for u in units}.values())


def evaluate(units: list[dict]) -> dict:
    candidates = [{"id": u["key"], "text": "IDEA: " + u["text"]} for u in units]
    disc = analyze_discovery(candidates, [], "cluster build concepts", [], [], (), purpose="discovery")
    cluster_of = {u["candidate_id"]: u["cluster"] for u in disc["units"]}
    tp = fp = fn = tn = 0
    for a, b in itertools.combinations(units, 2):
        same_truth = a["concept"] == b["concept"]
        same_pred = cluster_of[a["key"]] == cluster_of[b["key"]]
        tp += same_truth and same_pred
        fp += (not same_truth) and same_pred
        fn += same_truth and not same_pred
        tn += (not same_truth) and not same_pred
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    f1 = 2 * precision * recall / (precision + recall) if precision and recall else None
    return {
        "units": len(units),
        "concepts": len({u["concept"] for u in units}),
        "clusters": len(disc["clusters"]),
        "pairs": {"tp": tp, "fp": fp, "fn": fn, "tn": tn},
        "pairwise_precision": precision,
        "pairwise_recall": recall,
        "pairwise_f1": f1,
        "method": disc.get("method"),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mission", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    units = labeled_units(args.mission.resolve())
    result = evaluate(units)
    text = json.dumps(result, indent=2)
    if args.out:
        args.out.write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
