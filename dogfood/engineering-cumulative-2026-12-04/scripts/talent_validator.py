"""HowlDream structured validator: WoW Forever talent legality for one build item.

Protocol (howldream --structured-validator): item JSON on stdin, verdict JSON on stdout,
{"valid": bool, "errors": [...]}. Structural legality only (rows, prerequisites, ranks,
51 points), using the researched talent data of the earlier mission. Not a combat check.

Usage: python talent_validator.py CLASS
"""

import json
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "wow-forever-claude-2026-12-02" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from talent_check import check  # noqa: E402


def main() -> int:
    expected = sys.argv[1]
    item = json.loads(sys.stdin.read())
    errors: list[str] = []
    cls = item.get("class") if isinstance(item, dict) else None
    if cls != expected:
        errors.append(f"class {cls!r} is not the requested {expected!r}")
    talents = item.get("talents") if isinstance(item, dict) else None
    ranks: dict[str, int] = {}
    for entry in talents if isinstance(talents, list) else []:
        if isinstance(entry, dict) and isinstance(entry.get("rank"), int):
            name = str(entry.get("name", ""))
            ranks[name] = ranks.get(name, 0) + entry["rank"]
    if not ranks:
        errors.append("no talent ranks given")
    else:
        errors.extend(check(expected, ranks))
    print(json.dumps({"valid": not errors, "errors": errors[:50]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
