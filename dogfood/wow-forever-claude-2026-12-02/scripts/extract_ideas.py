"""Extract IDEA units from native HowlDream runs and screen them structurally.

Usage: python3 extract_ideas.py OUT.json RUN_DIR [RUN_DIR ...]

The screen is structural only: it flags defining talents absent from the verified Forever
talent data (they may still be baseline spells) and talents whose row cannot be reached
with the declared tree split. It does not judge effectiveness.
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import talent_check  # noqa: E402

CLASSES = ["Warlock", "Priest", "Shaman", "Rogue", "Mage", "Druid", "Paladin", "Hunter", "Warrior"]
RACES = ["Night Elf", "Human", "Dwarf", "Gnome"]


def field(text: str, name: str) -> str:
    m = re.search(rf"{name}:\s*(.+?)(?:\.\s+[A-Z][a-z]+(?: [a-z]+)*:|$)", text)
    return m.group(1).strip() if m else ""


def parse(idea: str) -> dict:
    name = re.search(r'Build "([^"]+)"', idea) or re.search(r"^([^.]+)\.", idea)
    race = next((r for r in RACES if f"Race: {r}" in idea), None) or next(
        (r for r in RACES if r in idea[:200]), None
    )
    cls = next((c for c in CLASSES if f"Class: {c}" in idea), None) or next(
        (c for c in CLASSES if c in idea[:200]), None
    )
    split = {}
    if cls:
        for tree in talent_check.load(cls):
            m = re.search(rf"{tree}\s+(\d+)|(\d+)\s+{tree}", idea)
            if m:
                split[tree] = int(m.group(1) or m.group(2))
    defining = [
        t.strip(" .")
        for t in re.split(r",|\band\b", field(idea, "Defining talents"))
        if t.strip(" .")
    ]
    return {
        "name": name.group(1).strip() if name else idea[:60],
        "race": race,
        "class": cls,
        "split": split,
        "defining_talents": defining,
    }


def screen(unit: dict) -> list[str]:
    cls = unit["class"]
    if not cls:
        return ["class not identified"]
    idx = talent_check.index(cls)
    flags = []
    if unit["split"] and sum(unit["split"].values()) != 51:
        flags.append(f"split sums to {sum(unit['split'].values())}")
    for name in unit["defining_talents"]:
        hit = idx.get(name.lower())
        if not hit:
            flags.append(f"not a {cls} talent (maybe baseline/racial or nonexistent): {name}")
            continue
        tree, tal = hit
        need = 5 * (tal["row"] - 1) + 1
        have = unit["split"].get(tree)
        if have is not None and have < need:
            flags.append(f"{name} is {tree} row {tal['row']} (needs >= {need} points), split gives {have}")
    return flags


def main() -> int:
    out = Path(sys.argv[1])
    units = []
    for run in sys.argv[2:]:
        run = Path(run)
        exp = json.loads((run / "experiment.json").read_text())
        manifest = json.loads((run / "manifest.json").read_text())
        for group in ("baseline", "candidates"):
            for rec in (json.loads(x) for x in (run / f"{group}.jsonl").read_text().splitlines()):
                ideas = [line[5:].strip() for line in rec["text"].splitlines() if line.startswith("IDEA:")]
                assumptions = []
                for n, idea in enumerate(ideas):
                    unit = {
                        "unit_id": f"{rec['id']}/idea/{n}",
                        "run_id": run.name,
                        "request": exp["name"],
                        "condition": rec["condition"],
                        "model": rec.get("model"),
                        "text": idea,
                        **parse(idea),
                    }
                    unit["structural_flags"] = screen(unit)
                    units.append(unit)
                del assumptions
        del manifest
    out.write_text(json.dumps({"units": units}, indent=1) + "\n")
    flagged = sum(bool(u["structural_flags"]) for u in units)
    print(f"{len(units)} units, {flagged} with structural flags")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
