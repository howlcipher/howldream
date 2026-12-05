"""Generate Phase C (directed novelty) requests.

Phase C supplies (a) the verified Forever talent sheet for the class as evidence
(purpose=development, so Dream includes it in the prompt), (b) corrections to the Phase A
brief found by talent research, and (c) explored engines from the historical catalog plus
Claude's own Phase A ideas as explored_families, then directs generation elsewhere.

Usage: python3 make_phase_c_requests.py MISSION_DIR
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from make_phase_a_requests import PREFS, SCOPE, SYSTEMS  # noqa: E402

M = Path(sys.argv[1])
CATALOG = json.loads((M / "historical/historical_catalog.json").read_text())
UNITS = json.loads((M / "phase_b/phase_a_units.json").read_text())["units"]

CORRECTIONS = (
    "Corrections from verified talent data (talentsforever.com export cross-checked with "
    "timesaver.gg, client 1.60.1): Dark Pact and Curse of Shadow were REMOVED from Warlock. "
    "Earth Shield does NOT exist for Shaman. Totemic Projection is now Totemic Call (pulls your "
    "totems to you); Totemic Recall is baseline at 20. Maelstrom Weapon affects Lightning Bolt "
    "only. Water Shield is a 1-point Restoration row-3 talent. Shadowform is Shadow row 7, needs "
    "Vampiric Embrace, and blocks healing spells. Penance, Holy Fire and Smite are Holy school; "
    "Starshards is Arcane. Rows unlock at 5 points per row inside a tree (row 7 needs 30 points "
    "spent in that tree); a talent with a prerequisite needs the prerequisite at full rank. Use "
    "only talents named in the supplied talent sheet, and give exact ranks."
)

STREAMS = {
    "c1_human_warlock": ("Human", "Warlock", "Howl Haze, Human Warlock"),
    "c2_night_elf_priest": ("Night Elf", "Priest", "Howl Cipher, Night Elf Priest"),
    "c3_dwarf_shaman": ("Dwarf", "Shaman", "Howl Stray, Dwarf Shaman"),
    "c4_rogue_mage": (None, "Rogue|Mage", "Dwarf or Gnome Rogue and Gnome Mage"),
}

DIRECTIONS = {
    "Warlock": "talents and spells no explored engine uses as a core: Soul Harvest, Grim Reach, "
    "Fel Concentration, Pandemic, Amplify Curse, Curse of Exhaustion, Improved Health Funnel, "
    "Demonic Aegis, Fel Vitality, Improved Sayaad, Master Summoner, Bane of Havoc, Intensity, "
    "Ruin-style crit, Soul Fire, Searing Pain, Health Funnel as a tool, Soulstone/Healthstone "
    "economy, Eye of Kilrogg scouting, Enslave Demon, Banish, Ritual of Summoning as world "
    "utility, and objectives such as escort, protecting a weaker party, or kiting.",
    "Priest": "talents and spells no explored engine uses as a core: Holy Binding, Spirit of "
    "Redemption timing, Inspiration, Improved Fade, Mind Control, Mind Soothe, Psychic Scream "
    "geometry, Mana Burn with Shadow Focus, Shackle Undead, Levitate exploration, Power Infusion, "
    "Divine Spirit economy, Prayer of Healing on pets, Fear Ward as an offensive enabler, Shadow "
    "Word: Death self-damage, and objectives such as flag defense, escort, pet-class support, or "
    "anti-caster duty.",
    "Shaman": "talents and spells no explored engine uses as a core: Totemic Call relocation, "
    "Grounding Totem, Tremor/Poison/Disease cleansing totems, Earthbind geometry, Frost Shock "
    "kiting, Purge, Ghost Wolf, Far Sight scouting, Reincarnation, Ancestral Spirit, Healing "
    "Wave/Lesser Healing Wave weaving, Frostbrand, Rockbiter threat, Stormstrike Nature "
    "amplification, Elemental Devastation melee bridging, Riptide plus Chain Heal, and objectives "
    "such as node defense, hunting healers, or carrying a lowbie party.",
    "Rogue|Mage": "Rogue talents and abilities no explored engine uses as a core, plus Gnome "
    "Mage Arcane Blast stacks, Comprehension familiars, Study consumables, Polymorph control, "
    "Blink and Ice Block resets, Evocation economy, Mana Shield/Frost Ward tanking, Slow Fall "
    "and exploration, Counterspell duty. Prefer engines absent from both lists.",
}


def explored(cls_pattern: str) -> list[str]:
    classes = cls_pattern.split("|")
    fam = [e for c in classes for e in CATALOG["explored_engines"].get(c, [])]
    for c in CATALOG["concepts"]:
        if c.get("class") in classes:
            fam.append(f"{c['name']}: {c['defining_interaction']}"[:400])
    for u in UNITS:
        if u.get("class") in classes:
            fam.append(f"{u['name']} ({u['condition']}): {u['text'][:300]}")
    return list(dict.fromkeys(fam))[:100]


def evidence(cls_pattern: str) -> list[dict]:
    out = []
    for cls in cls_pattern.split("|"):
        sheet = (M / f"research/sheets/{cls}.md").read_text()
        out.append(
            {
                "id": f"forever_talents_{cls.lower()}",
                "text": sheet[:50000],
                "facts": {"talent_points": "51", "row_rule": "5 points per row per tree"},
                "provenance": {
                    "source_type": "EXTERNAL_OBSERVATION",
                    "produced_by": "talentsforever.com export cross-checked with timesaver.gg",
                    "source_ref": "research/talents_" + cls.lower() + ".json (retrieved 2026-12-02)",
                    "independent_of_implementation": True,
                    "represents_observed_reality": True,
                },
            }
        )
    return out


def request(key: str, race: str | None, cls: str, label: str) -> dict:
    objective = (
        f"{SCOPE} Focus: {label}. Previously explored engines (historical missions and this "
        f"mission's first pass) are listed in already_explored_families; do not rename or lightly "
        f"modify them. Propose four to five builds whose core engine is absent from that list, "
        f"directed toward {DIRECTIONS[cls]} {CORRECTIONS} {SYSTEMS} {PREFS} Each IDEA must name a "
        f"build, race, class, the exact talent allocation as 'Talent rank/max' entries summing to "
        f"51, the core loop, resource engine, racial contribution, two primary professions with a "
        f"profession-only benefit, weapons, environment, and the assumption challenged, then say "
        f"which explored family it is closest to and why it differs. ASSUMPTION lines for every "
        f"unverified interaction. No invented numbers."
    )
    return {
        "schema_version": "howl.exploration/v1",
        "request_id": f"wow-forever-claude-{key}",
        "objective": objective[:10000],
        "originating_component": "howldream-dogfood-claude-mission",
        "requested_mode": "dream",
        "purpose": "development",
        "diversity_memory": True,
        "ranking_criteria": ["novelty", "objective_fit"],
        "constraints": [
            "Alliance only, documented race/class legality; Skyborne excluded",
            "Exactly 51 talent points using only talents in the supplied sheet, respecting rows and prerequisites",
            "Max 2 primary professions",
            "No combat simulation, invented statistics, DPS numbers or win rates",
        ],
        "explored_families": explored(cls),
        "budget": {
            "max_calls": 4,
            "max_candidates": 3,
            "max_trials": 1,
            "max_tokens": 4096,
            "max_duration_seconds": 600,
            "provider_allowlist": ["command"],
            "local_only": False,
            "forbid_local_inference": True,
        },
        "evidence_refs": evidence(cls),
    }


if __name__ == "__main__":
    out = M / "phase_c/requests"
    out.mkdir(parents=True, exist_ok=True)
    for key, (race, cls, label) in STREAMS.items():
        req = request(key, race, cls, label)
        (out / f"{key}.json").write_text(json.dumps(req, indent=2) + "\n")
        print(key, len(req["objective"]), len(req["explored_families"]))
