"""Dogfood A, step 2: native catalog-steered requests for Warlock, Priest and Shaman.

Derived from the earlier mission's Phase C requests (objective, talent-sheet evidence and
constraints kept). The hand-written explored-family list is removed: the catalog now
supplies the class's history (``--catalog-filter class=...``). Builds are requested as
structured items, checked by talent_validator.py; one repair call is allowed.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
PHASE_C = HERE.parent / "wow-forever-claude-2026-12-02" / "phase_c" / "requests"
SOURCES = {
    "Warlock": "c1_human_warlock.json",
    "Priest": "c2_night_elf_priest.json",
    "Shaman": "c3_dwarf_shaman.json",
}
RACES = ["Human", "Dwarf", "Gnome", "Night Elf"]


def schema(cls: str) -> dict:
    return {
        "type": "object",
        "required": ["name", "race", "class", "talents", "core_loop", "closest_explored_family"],
        "additionalProperties": False,
        "properties": {
            "name": {"type": "string", "minLength": 1, "maxLength": 200},
            "race": {"enum": RACES},
            "class": {"enum": [cls]},
            "talents": {
                "type": "array",
                "minItems": 1,
                "maxItems": 40,
                "items": {
                    "type": "object",
                    "required": ["name", "rank"],
                    "additionalProperties": False,
                    "properties": {
                        "name": {"type": "string", "minLength": 1, "maxLength": 80},
                        "rank": {"type": "integer", "minimum": 1, "maximum": 5},
                    },
                },
            },
            "core_loop": {"type": "string", "minLength": 1, "maxLength": 2000},
            "professions": {"type": "array", "maxItems": 2, "items": {"type": "string"}},
            "closest_explored_family": {"type": "string", "maxLength": 400},
        },
    }


def main() -> None:
    out = HERE / "requests" / "dogfood_a_grounded"
    out.mkdir(parents=True, exist_ok=True)
    for cls, name in SOURCES.items():
        base = json.loads((PHASE_C / name).read_text())
        objective = base["objective"].replace(
            "Previously explored engines (historical missions and this mission's first pass) are "
            "listed in already_explored_families",
            "Previously explored engines from the discovery catalog are listed in "
            "already_explored_families",
        )
        request = {
            **{k: base[k] for k in ("schema_version", "requested_mode", "ranking_criteria", "constraints", "evidence_refs", "diversity_memory")},
            "request_id": f"dogfood-a-native-{cls.lower()}",
            "objective": objective,
            "originating_component": "howldream-dogfood-engineering-cumulative",
            "purpose": "development",  # discovery would withhold the talent sheet
            "explored_families": [],
            "output_schema": schema(cls),
            "structured_repairs": 1,
            "budget": {**base["budget"], "max_calls": 5, "max_candidates": 3, "max_trials": 1},
        }
        (out / f"{cls.lower()}.json").write_text(json.dumps(request, indent=2) + "\n")
        print(out / f"{cls.lower()}.json")


if __name__ == "__main__":
    main()
