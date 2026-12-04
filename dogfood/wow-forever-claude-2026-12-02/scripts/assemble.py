"""Assemble canonical mission data from synthesis fragments and recorded run artifacts.

Writes (in the mission dir):
  wow_forever_builds.json            canonical builds (generated reports read this)
  wow_forever_discovery_catalog.json cumulative catalog: historical + Phase B groups + builds
  wow_forever_dreaming_metrics.json  measured counts only; missing measurements are null

Usage: python3 assemble.py MISSION_DIR
"""

import collections
import glob
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

M = Path(sys.argv[1]).resolve()

SHARED_REFERENCE = [
    "Scope: WoW Forever US PvP realm, Alliance (Human, Dwarf, Gnome, Night Elf), level 60, "
    "51 talent points, two primary professions plus all secondary skills; Skyborne excluded.",
    "Talent rows: 7 per tree; row N needs 5*(N-1) points spent in earlier rows of that tree; "
    "a prerequisite must be at full rank. Every allocation here passed scripts/talent_check.py "
    "against talentsforever.com client 1.60.1 data cross-checked with timesaver.gg (2026-12-02). "
    "This is structural legality only, not combat validation. Only the level-60 allocation is "
    "checked; leveling milestones are guidance and are NOT structurally verified (some order "
    "talents faster than the per-tree row gates allow while leveling).",
    "[Documented] Stamina gives 15 HP per point above 20; food, bandage, potion healing and "
    "drink mana are increased by 25% (Mission II grounding). Applies to every build.",
    "[Documented] Collaborative camping: professions add campfire upgrades (mutually exclusive "
    "with class buffs). Treated as a shared convenience, not a build distinction.",
    "[Documented] Racial summaries: Human Will to Survive, Perception, Ruthless +1% crit, The "
    "Human Spirit +10% Spirit; Dwarf Stoneform, Find Treasure, Artisan's Precision +1% hit, Big "
    "Game Hunter +5% vs beasts; Gnome Escape Artist, Eureka!, Expansive Mind +5% resource, "
    "Engineering Specialization; Night Elf Elune's Light +10% crit 15s, combat Shadowmeld, "
    "Quickness +1% dodge +2% speed, Wisp Spirit.",
    "Removed or nonexistent (do not build on them): Dark Pact, Curse of Shadow, Binding Heal, "
    "Earth Shield, Totemic Projection (now Totemic Call, which pulls totems to you), Shaman "
    "dual wield (no evidence). Maelstrom Weapon affects Lightning Bolt only.",
    "Epistemic labels: [Documented], [Interpretation], [Speculative], [Unknown], [Structural], "
    "[Community]. Ratings are reasoned forecasts, never measurements; no DPS, damage or win-rate "
    "numbers are claimed anywhere.",
]

STREAM_RANK = {"warlock": 0, "priest": 1, "shaman": 2, "broader": 3}


def load_fragments() -> list[dict]:
    frags = []
    for path in sorted((M / "synthesis").glob("builds_*.json")):
        data = json.loads(path.read_text())
        data["_file"] = path.name
        frags.append(data)
    frags.sort(key=lambda f: STREAM_RANK.get(f.get("stream"), 9))
    return frags


def phase_b_concepts(phase_b: dict, units: dict) -> list[dict]:
    out = []
    verdict = {u["unit_id"]: u for u in phase_b["units"]}
    for g in phase_b["groups"]:
        if g["concept_group"] == "META-NONE":
            continue
        members = [units[i] for i in g["unit_ids"] if i in units]
        first = members[0] if members else {}
        novelty = collections.Counter(verdict[i]["novelty"] for i in g["unit_ids"] if i in verdict)
        related = sorted({h for i in g["unit_ids"] if i in verdict for h in verdict[i]["related_historical_ids"]})
        out.append(
            {
                "id": f"CA-{g['concept_group']}",
                "name": " / ".join(sorted({m["name"] for m in members}))[:120],
                "race": first.get("race"),
                "class": g["class"],
                "concept_tier": "phase_a_concept_group",
                "defining_interaction": g["engine_signature"],
                "source_mission": "claude-opus-mission-phase-a",
                "generating_provider_model": "claude/claude-opus-5-5 via native HowlDream command provider",
                "member_units": g["unit_ids"],
                "novelty_vs_history": dict(novelty),
                "related": related,
                "mechanical_fingerprint": {"engine_tags": [g["concept_group"].lower()], "signature": g["engine_signature"]},
            }
        )
    return out


def build_concept(b: dict) -> dict:
    return {
        "id": b["id"],
        "name": b["name"],
        "race": b["race"],
        "class": b["class"],
        "concept_tier": "published_build",
        "defining_interaction": b["engine"]["loop"][:400],
        "combat_loop": b["engine"]["loop"],
        "resource_engine": b["engine"]["resource"],
        "primary_objective": b["objective"],
        "source_mission": "claude-opus-mission",
        "generating_provider_model": "; ".join(b["generated_by"].get("models", [])) or "unknown",
        "novelty": b["novelty"]["classification"],
        "related": b["novelty"].get("related_ids", []),
        "talent_split": b["talents"]["split"],
        "mechanical_fingerprint": {
            "engine_tags": [b["archetype"].lower()],
            "key_talents": [t["name"] for t in b["talents"]["talents"] if t.get("role") == "required"],
            "primary_environment": b["environments"],
        },
    }


def run_metrics(pattern: str) -> list[dict]:
    rows = []
    for run in sorted(glob.glob(str(M / pattern))):
        mpath = Path(run) / "manifest.json"
        if not mpath.exists():
            rows.append({"run_id": Path(run).name, "status": "NO_ARTIFACTS (lost before persistence fix)"})
            continue
        man = json.loads(mpath.read_text())
        exp = json.loads((Path(run) / "experiment.json").read_text())
        recs = [json.loads(x) for g in ("baseline", "candidates") for x in (Path(run) / f"{g}.jsonl").read_text().splitlines()]
        lat = [r["latency_seconds"] for r in recs if r.get("latency_seconds") is not None]
        out_tok = [((r.get("usage") or {}).get("output_tokens")) for r in recs]
        think = [(((r.get("usage") or {}).get("output_tokens_details") or {}).get("thinking_tokens")) for r in recs]
        rows.append(
            {
                "run_id": man["run_id"],
                "request": exp.get("name"),
                "purpose": exp.get("purpose"),
                "status": man["status"],
                "call_count": man.get("call_count"),
                "generations_kept": len(recs),
                "errors": [e.get("failure", {}).get("category", e.get("code")) for e in man.get("errors", [])],
                "observed_models": man.get("observed_models"),
                "idea_units": sum(r["text"].count("IDEA:") for r in recs),
                "latency_seconds_total": round(sum(lat), 1) if lat else None,
                "output_tokens_total": sum(t for t in out_tok if t) if any(out_tok) else None,
                "thinking_tokens_total": sum(t for t in think if t) if any(think) else None,
                "warnings": man.get("warnings"),
            }
        )
    return rows


def main() -> int:
    frags = load_fragments()
    builds = [b for f in frags for b in f["builds"]]
    historical = json.loads((M / "historical/historical_catalog.json").read_text())
    phase_b = json.loads((M / "phase_b/phase_b_classification.json").read_text())
    units = {u["unit_id"]: u for u in json.loads((M / "phase_b/phase_a_units.json").read_text())["units"]}
    now = datetime.now(UTC).isoformat()

    (M / "wow_forever_builds.json").write_text(
        json.dumps(
            {
                "schema": "howldream.wow.builds/v1",
                "generated": now,
                "schema_doc": "schema/BUILD_SCHEMA.md",
                "shared_reference": SHARED_REFERENCE,
                "convergence": [c for f in frags for c in f.get("convergence", [])],
                "fragments": [dict(fr, stream=f.get("stream")) for f in frags for fr in f.get("fragments", [])],
                "active_character_notes": {f.get("stream"): f.get("active_character_notes") for f in frags},
                "synthesis_agents": {f.get("stream"): f.get("agent_model") for f in frags},
                "builds": builds,
            },
            indent=1,
        )
        + "\n"
    )
    concepts = list(historical["concepts"]) + phase_b_concepts(phase_b, units) + [build_concept(b) for b in builds]
    (M / "wow_forever_discovery_catalog.json").write_text(
        json.dumps(
            {
                "schema": "howldream.wow.discovery_catalog/v1",
                "generated": now,
                "description": "Cumulative WoW Forever discovery catalog across HowlDream missions. "
                "H1-* Mission I (AGY Hydrogen), H2P-* Hydrogen Mission II snapshot (in progress), "
                "CA-* Claude Opus Phase A concept groups, C1-* Claude Opus published builds.",
                "sources": historical.get("sources", []) + ["phase_b/phase_b_classification.json", "synthesis/builds_*.json"],
                "explored_engines": historical.get("explored_engines", {}),
                "concepts": concepts,
            },
            indent=1,
        )
        + "\n"
    )
    phase_a = run_metrics("phase_a/runs/hd-*")
    phase_c = run_metrics("phase_c/runs/hd-*")
    counts = collections.Counter(u["novelty"] for u in phase_b["units"])
    pub = collections.Counter(b["novelty"]["classification"] for b in builds)
    metrics = {
        "schema": "howldream.wow.dreaming_metrics/v1",
        "generated": now,
        "note": "Measured from run artifacts and curator outputs. Null means not measured.",
        "orchestrator_model": "claude-opus-5-5 (Claude Code); session began on claude-sonnet-5-5",
        "dream_provider": {"kind": "command", "adapter": "claude-json", "requested_model": "claude-opus-5-5", "effort": "high (max attempted: timed out at the 600 s per-call cap)"},
        "phase_a_runs": phase_a,
        "phase_c_runs": phase_c,
        "raw_candidates": {
            "phase_a_idea_units": len(units),
            "phase_a_dream_units": sum(u["condition"] == "dream" for u in units.values()),
            "phase_c_idea_units": sum(r.get("idea_units") or 0 for r in phase_c),
        },
        "phase_b": {
            "concept_groups": len([g for g in phase_b["groups"] if g["concept_group"] != "META-NONE"]),
            "novelty_counts": dict(counts),
            "structural_status": dict(collections.Counter(u["structural_status"] for u in phase_b["units"])),
            "duplicate_categories": {"exact_duplicate": counts.get("exact_duplicate", 0), "mechanical_duplicate": counts.get("mechanical_duplicate", 0)},
            "independent_rediscoveries": counts.get("independent_rediscovery", 0),
            "shortlisted": len(phase_b["shortlist"]),
        },
        "structurally_inaccessible_concepts": {
            "phase_a_invalid_mechanic": sum(u["structural_status"] == "invalid_mechanic" for u in phase_b["units"]),
            "synthesis_fragments": sum(len(f.get("fragments", [])) for f in frags),
        },
        "phase_c_allocation_legality": {
            name: {"legal": sum(not r["errors"] for r in rows), "total": len(rows)}
            for name, rows in ((p.name, json.loads(p.read_text())) for p in sorted((M / "phase_c").glob("*_allocation_check.json")))
        },
        "published": {"total": len(builds), "by_classification": dict(pub), "by_class": dict(collections.Counter(b["class"] for b in builds))},
        "novelty_yield_by_cycle": {
            "phase_a_dream": {"units": sum(u["condition"] == "dream" for u in units.values()), "genuine_new_or_evolution": sum(1 for u in phase_b["units"] if u["novelty"] in ("genuine_new_discovery", "substantial_evolution") and units.get(u["unit_id"], {}).get("condition") == "dream")},
            "phase_c": {"units": sum(r.get("idea_units") or 0 for r in phase_c), "curated": None},
            "published": {"builds": len(builds)},
        },
        "agent_participation": {
            "native_howldream_runs": len([r for r in phase_a + phase_c if r.get("status") != "NO_ARTIFACTS (lost before persistence fix)"]),
            "subagents": ["talent-data researcher", "historical curator", "phase B novelty curator"]
            + [f"{f.get('stream')} synthesis ({f.get('agent_model')})" for f in frags]
            + ["engineering reviewer (checkpoint, 2 rounds)", "engineering reviewer (cluster basis)"],
        },
        "actual_generating_models": sorted({m for r in phase_a + phase_c for m in (r.get("observed_models") or [])}),
    }
    (M / "wow_forever_dreaming_metrics.json").write_text(json.dumps(metrics, indent=1) + "\n")
    print(f"builds={len(builds)} catalog={len(concepts)} phase_a_runs={len(phase_a)} phase_c_runs={len(phase_c)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
