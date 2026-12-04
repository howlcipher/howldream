"""Remove third-party (non-CC-BY) tooltip text from committed research data.

timesaver.gg and gamingcy extracts have no known redistribution license, so committed
files keep only the fact that a source differs (field, ranks, structure numbers), never
its wording. talentsforever.com text (CC BY 4.0) is kept with attribution.
Usage: python3 sanitize_third_party_text.py RESEARCH_DIR
"""
import json
import sys
from pathlib import Path

R = Path(sys.argv[1])
for path in sorted(R.glob("talents_*.json")):
    data = json.loads(path.read_text())
    for talents in data["trees"].values():
        for talent in talents:
            if talent.get("superseded"):
                # Present only in the gamingcy snapshot: keep structure, drop its wording.
                talent["effect"] = "not reproduced: superseded gamingcy-only entry (local copy only)"
                talent["effect_ranks"] = []
            for conflict in talent.get("conflicts", []):
                if "effect_ranks" in conflict:
                    other = conflict.pop("effect_ranks")
                    own = talent.get("effect_ranks") or []
                    conflict["differing_ranks"] = [
                        i + 1 for i in range(max(len(own), len(other)))
                        if (own[i] if i < len(own) else None) != (other[i] if i < len(other) else None)
                    ]
                    conflict["text"] = "not reproduced: no known redistribution license (local copy only)"
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
diffs_path = R / "raw" / "cross_source_diffs.json"
diffs = json.loads(diffs_path.read_text())
for cls, rows in diffs.items():
    diffs[cls] = [[v for v in row if not (isinstance(v, str) and len(v) > 40)] for row in rows]
diffs_path.write_text(json.dumps(diffs, indent=1, ensure_ascii=False) + "\n")
print("sanitized")
