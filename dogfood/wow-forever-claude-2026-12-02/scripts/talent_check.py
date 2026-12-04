"""Structural talent legality checker for WoW Forever builds (not a combat check).

Data: research/talents_<class>.json (talentsforever.com export cross-checked with
timesaver.gg, retrieved 2026-12-02). Rule: 7 rows, row N needs 5*(N-1) points spent in
earlier rows of the same tree; a prerequisite must be at its full rank; 51 points total.

Usage:
  python3 talent_check.py sheet CLASS            # compact talent sheet for dreamers
  python3 talent_check.py check BUILDS.json      # check every build's rank allocation
"""

import json
import sys
from pathlib import Path

RESEARCH = Path(__file__).resolve().parent.parent / "research"


def load(cls: str) -> dict[str, list[dict]]:
    data = json.loads((RESEARCH / f"talents_{cls.lower().replace(' ', '_')}.json").read_text())
    return {
        tree: [t for t in talents if not t.get("superseded")]
        for tree, talents in data["trees"].items()
    }


def index(cls: str) -> dict[str, tuple[str, dict]]:
    return {t["name"].lower(): (tree, t) for tree, ts in load(cls).items() for t in ts}


def check(cls: str, ranks: dict[str, int], total: int = 51) -> list[str]:
    """Return structural errors for a {talent name: rank} allocation."""
    idx = index(cls)
    errors: list[str] = []
    per_tree_rows: dict[str, dict[int, int]] = {}
    resolved: dict[str, tuple[str, dict, int]] = {}
    for name, rank in ranks.items():
        hit = idx.get(name.lower())
        if hit is None:
            errors.append(f"unknown talent for {cls}: {name}")
            continue
        tree, tal = hit
        if not isinstance(rank, int) or not 0 < rank <= tal["max_rank"]:
            errors.append(f"{name}: rank {rank} outside 1..{tal['max_rank']}")
            continue
        resolved[tal["name"]] = (tree, tal, rank)
        rows = per_tree_rows.setdefault(tree, {})
        rows[tal["row"]] = rows.get(tal["row"], 0) + rank
    for name, (tree, tal, rank) in resolved.items():
        earlier = sum(p for r, p in per_tree_rows[tree].items() if r < tal["row"])
        need = 5 * (tal["row"] - 1)
        if earlier < need:
            errors.append(
                f"{name} ({tree} row {tal['row']}) needs {need} points in earlier rows, has {earlier}"
            )
        pre = tal.get("prereq")
        if pre:
            got = resolved.get(pre)
            pre_max = tal.get("prereq_max_rank") or idx[pre.lower()][1]["max_rank"]
            if got is None or got[2] < pre_max:
                errors.append(f"{name} requires {pre} at {pre_max}/{pre_max}")
    spent = sum(r for _, _, r in resolved.values())
    if spent != total:
        errors.append(f"allocation spends {spent} points, expected {total}")
    return errors


def split(cls: str, ranks: dict[str, int]) -> dict[str, int]:
    idx = index(cls)
    out = {tree: 0 for tree in load(cls)}
    for name, rank in ranks.items():
        hit = idx.get(name.lower())
        if hit:
            out[hit[0]] += rank
    return out


def sheet(cls: str) -> str:
    lines = [f"# {cls} talents (WoW Forever 1.60.1; row N needs 5*(N-1) points in that tree)"]
    for tree, ts in load(cls).items():
        lines.append(f"## {tree}")
        for t in sorted(ts, key=lambda x: (x["row"], x.get("column") or 0)):
            pre = f" [needs {t['prereq']} maxed]" if t.get("prereq") else ""
            eff = (t.get("effect_ranks") or [t.get("effect") or ""])[-1]
            lines.append(f"- r{t['row']} {t['name']} (max {t['max_rank']}){pre}: {eff[:260]}")
    return "\n".join(lines)


def main() -> int:
    if sys.argv[1] == "sheet":
        print(sheet(sys.argv[2]))
        return 0
    data = json.loads(Path(sys.argv[2]).read_text())
    bad = 0
    for b in data["builds"]:
        ranks = {t["name"]: t["rank"] for t in b["talents"]["talents"] if t.get("rank")}
        errs = check(b["class"], ranks)
        actual = split(b["class"], ranks)
        if actual != b["talents"]["split"]:
            errs.append(f"declared split {b['talents']['split']} != ranked split {actual}")
        print(f"{b['id']}: {'OK' if not errs else 'FAIL'}")
        for e in errs:
            print(f"   - {e}")
        bad += bool(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
