"""Parse 'Talent rank/max' allocations from IDEA units and run the structural checker.

Usage: python3 check_rank_allocations.py UNITS.json [OUT.json]
"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import talent_check

PAIR = re.compile(r"([A-Z][A-Za-z'!:\- ]{2,40}?)\s+(\d)\s*/\s*(\d)\b")

TREE_WORDS = r"(?:Affliction|Demonology|Destruction|Discipline|Holy|Shadow|Elemental|Enhancement|Restoration|Assassination|Combat|Subtlety|Arcane|Fire|Frost|Balance|Feral|Protection|Retribution|Arms|Fury|Beast Mastery|Marksmanship|Survival)"


def resolve(raw, idx):
    raw = raw.strip(" :,;")
    candidates = [raw]
    candidates.append(re.sub(r"^(?:and|plus|with|Talents?)\b[:\s]*", "", raw))
    candidates.append(re.sub(rf"^.*?{TREE_WORDS}\s*\d*\s*[:(]\s*", "", raw))
    words = raw.split()
    candidates += [" ".join(words[i:]) for i in range(1, len(words))]
    for cand in candidates:
        hit = idx.get(cand.strip(" :,;").lower())
        if hit:
            return hit[1]["name"]
    return raw


def allocation(text, cls):
    idx = talent_check.index(cls)
    ranks = {}
    for name, rank, mx in PAIR.findall(text):
        if int(rank) == 0:
            continue
        ranks[resolve(name, idx)] = int(rank)
    return ranks


def main():
    units = json.loads(Path(sys.argv[1]).read_text())["units"]
    out, ok = [], 0
    for u in units:
        if not u.get("class"):
            continue
        ranks = allocation(u["text"], u["class"])
        errs = talent_check.check(u["class"], ranks) if ranks else ["no rank allocation found"]
        ok += not errs
        out.append({"unit_id": u["unit_id"], "name": u["name"][:40], "class": u["class"], "condition": u["condition"], "points": sum(ranks.values()), "errors": errs})
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(out, indent=1) + "\n")
    print(f"{ok}/{len(out)} allocations fully legal")
    for r in out:
        if r["errors"]:
            print(f"- {r['class']} {r['condition']} {r['name']} ({r['points']} pts): {r['errors'][:3]}")

main()
