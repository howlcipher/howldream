"""Evaluate discovery comparators on labeled pairs.

Datasets:
  comparebench   packaged fixture (src/howldream/fixtures/comparebench_v0_1_0.json):
                 four non-game domains with authored pair labels and a fixed held-out split.
  wow            optional: a Phase B classification file plus its units (curator concept
                 groups; same group = equivalent). Pass --wow-units and --wow-groups.

Usage:
  python scripts/eval_comparators.py [--wow-units U.json --wow-groups G.json]
      [--comparators lexical,structured] [--command-config PROFILE --allow-remote]
"""

from __future__ import annotations

import argparse
import itertools
import json
import re
from collections import Counter
from pathlib import Path

from howldream.catalog import Discovery, Origin
from howldream.comparators import (
    EQUIVALENT,
    LexicalComparator,
    ProviderComparator,
    StructuredComparator,
)

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "src/howldream/fixtures/comparebench_v0_1_0.json"


def load_bench() -> tuple[dict, dict[str, Discovery], list[dict]]:
    data = json.loads(BENCH.read_text())
    items = {i["id"]: Discovery.model_validate({**i, "origin": i["origin"]}) for i in data["items"]}
    return data, items, data["pairs"]


FIELD = re.compile(r"(?:^|[.;|—-]\s*)([A-Z][A-Za-z ]{2,30}):\s*")


def fields_from_text(text: str) -> dict[str, str]:
    """Generic 'Label: value' splitter for legacy line output (no domain knowledge)."""
    parts = FIELD.split(text)
    out: dict[str, str] = {}
    for label, value in zip(parts[1::2], parts[2::2], strict=False):
        out[label.strip().lower()] = value.strip(" .;|")
    return out


def wow_items(
    units_path: Path, groups_path: Path
) -> tuple[dict[str, Discovery], dict[str, str], dict[str, str]]:
    units = json.loads(units_path.read_text())["units"]
    groups = json.loads(groups_path.read_text())
    group_of = {
        u["unit_id"]: u["concept_group"]
        for u in groups["units"]
        if u["concept_group"] != "META-NONE"
    }
    items, split = {}, {}
    for u in units:
        if u["unit_id"] not in group_of:
            continue
        f = fields_from_text(u["text"])
        mechanism = " ".join(
            v for k, v in f.items() if any(w in k for w in ("loop", "engine", "mechanism"))
        )
        items[u["unit_id"]] = Discovery(
            id=re.sub(r"[^A-Za-z0-9_.:-]", "_", u["unit_id"])[-110:],
            title=u["name"][:290] or "untitled",
            description=u["text"][:19000],
            mechanism=mechanism[:19000],
            entities=u.get("defining_talents", [])[:50],
            metadata={"class": u.get("class"), "race": u.get("race")},
            origin=Origin(component="howldream", observed_model=u.get("model")),
        )
        split[u["unit_id"]] = (
            "development" if u.get("class") in {"Priest", "Warlock"} else "held_out"
        )
    return items, group_of, split


def score(rows: list[dict]) -> dict:
    tp = sum(r["gold_eq"] and r["pred_eq"] for r in rows)
    fp = sum((not r["gold_eq"]) and r["pred_eq"] for r in rows)
    fn = sum(r["gold_eq"] and not r["pred_eq"] for r in rows)
    p = tp / (tp + fp) if tp + fp else None
    rec = tp / (tp + fn) if tp + fn else None
    out = {
        "pairs": len(rows),
        "equivalence_precision": p and round(p, 3),
        "equivalence_recall": rec and round(rec, 3),
        "false_duplicates": fp,
        "missed_equivalents": fn,
    }
    labeled = [r for r in rows if r.get("gold")]
    if labeled:
        out["label_accuracy"] = round(
            sum(r["gold"] == r["pred"] for r in labeled) / len(labeled), 3
        )
        traps = [r for r in labeled if r["gold"] == "related_but_distinct"]
        variants = [r for r in labeled if r["gold"] == "meaningful_variant"]
        out["trap_false_duplicates"] = f"{sum(r['pred_eq'] for r in traps)}/{len(traps)}"
        out["variants_preserved"] = f"{sum(not r['pred_eq'] for r in variants)}/{len(variants)}"
        both = [r for r in labeled if r["gold"] in EQUIVALENT and r["pred"] in EQUIVALENT]
        out["duplicate_vs_rediscovery_correct"] = (
            f"{sum(r['gold'] == r['pred'] for r in both)}/{len(both)}"
        )
        out["confusion"] = dict(
            Counter(f"{r['gold']}->{r['pred']}" for r in labeled if r["gold"] != r["pred"])
        )
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--comparators", default="lexical,structured")
    ap.add_argument("--wow-units", type=Path)
    ap.add_argument("--wow-groups", type=Path)
    ap.add_argument("--command-config", type=Path)
    ap.add_argument("--allow-remote", action="store_true")
    ap.add_argument("--max-provider-pairs", type=int, default=30)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--sweep", help="comma-separated structured thresholds; development split only")
    args = ap.parse_args()

    data, items, pairs = load_bench()
    if args.sweep:
        split = {d: s for s, ds in data["splits"].items() for d in ds}
        sweep = {}
        for threshold in (float(t) for t in args.sweep.split(",")):
            rows = []
            for pair in pairs:
                a, b = items[pair["b"]], items[pair["a"]]
                if split[a.domain] != "development":
                    continue
                keys = tuple(data["scope_keys"].get(a.domain, ()))
                r = StructuredComparator(scope_keys=keys, equivalent_at=threshold).compare(a, b)
                rows.append(
                    {
                        "gold": pair["label"],
                        "pred": r.classification,
                        "gold_eq": pair["label"] in EQUIVALENT,
                        "pred_eq": r.classification in EQUIVALENT,
                    }
                )
            sweep[str(threshold)] = {k: v for k, v in score(rows).items() if k != "confusion"}
        print(json.dumps({"development_sweep": sweep}, indent=2))
        return 0
    comparators: dict = {}
    for name in args.comparators.split(","):
        if name == "lexical":
            comparators[name] = lambda keys: LexicalComparator()
        elif name == "structured":
            comparators[name] = lambda keys: StructuredComparator(scope_keys=keys)
        elif name == "provider":
            from howl_provider_core import CommandConfig

            from howldream.providers import RemoteCommandProvider

            if not (args.command_config and args.allow_remote):
                raise SystemExit("provider comparator needs --command-config and --allow-remote")
            provider = RemoteCommandProvider(CommandConfig.read(args.command_config))
            comparators[name] = lambda keys, provider=provider: ProviderComparator(provider, keys)
    results: dict = {"comparebench": {}, "wow": {}}
    split_of = {d: s for s, domains in data["splits"].items() for d in domains}
    for name, make in comparators.items():
        per_split: dict[str, list] = {}
        for pair in pairs[: args.max_provider_pairs if name == "provider" else None]:
            a, b = items[pair["b"]], items[pair["a"]]
            comp = make(tuple(data["scope_keys"].get(a.domain, ())))
            r = comp.compare(a, b)
            per_split.setdefault(split_of[a.domain], []).append(
                {
                    "candidate": a.id,
                    "prior": b.id,
                    "gold": pair["label"],
                    "pred": r.classification,
                    "basis": r.basis,
                    "comparator": r.comparator,
                    "gold_eq": pair["label"] in EQUIVALENT,
                    "pred_eq": r.classification in EQUIVALENT,
                }
            )
        results["comparebench"][name] = {
            s: {**score(rows), "rows": rows} for s, rows in per_split.items()
        }
    # Deployed pipeline (offline part): does the structured prefilter put the true prior
    # within the top k that a provider comparator would see?
    prefilter_recall: dict[str, dict] = {}
    for pair in pairs:
        if pair["label"] not in EQUIVALENT:
            continue
        cand, gold = items[pair["b"]], items[pair["a"]]
        pre = StructuredComparator(scope_keys=tuple(data["scope_keys"].get(cand.domain, ())))
        pool = [i for i in items.values() if i.domain == cand.domain and i.id != cand.id]
        ranked = sorted(pool, key=lambda p, c=cand, f=pre: f.prefilter_score(c, p), reverse=True)
        rank = [p.id for p in ranked].index(gold.id) + 1
        row = prefilter_recall.setdefault(split_of[cand.domain], {"pairs": 0, "at1": 0, "at3": 0})
        row["pairs"] += 1
        row["at1"] += rank <= 1
        row["at3"] += rank <= 3
    results["prefilter_recall_of_true_equivalent"] = prefilter_recall
    if args.wow_units and args.wow_groups:
        witems, group_of, wsplit = wow_items(args.wow_units, args.wow_groups)
        for name, make in comparators.items():
            if name == "provider":
                continue
            comp = make(("class",))
            per_split = {}
            for ua, ub in itertools.combinations(sorted(witems), 2):
                if wsplit[ua] != wsplit[ub]:
                    continue
                r = comp.compare(witems[ua], witems[ub])
                per_split.setdefault(wsplit[ua], []).append(
                    {
                        "gold_eq": group_of[ua] == group_of[ub],
                        "pred_eq": r.classification in EQUIVALENT,
                    }
                )
            results["wow"][name] = {s: score(rows) for s, rows in per_split.items()}
    text = json.dumps(results, indent=2)
    if args.out:
        args.out.write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
