"""Validate canonical build data and generate mission reports from it.

Usage: python3 build_reports.py MISSION_DIR

Reads MISSION_DIR/wow_forever_builds.json (canonical) and
MISSION_DIR/wow_forever_discovery_catalog.json (cumulative catalog), validates them,
and writes the generated Markdown portfolio, comparison matrix, hidden-gems list and the
self-contained offline explorer. Hand-written reports (active characters, cross-model
comparison, dogfood, improvements) are not generated here.

Validation is structural only (point totals, identifiers, legality, references). It is not
a combat-effectiveness check.
"""

import html
import json
import sys
from pathlib import Path

LEGAL = {
    "Human": {"Warrior", "Paladin", "Hunter", "Rogue", "Priest", "Mage", "Warlock"},
    "Dwarf": {"Warrior", "Paladin", "Hunter", "Rogue", "Priest", "Shaman"},
    "Gnome": {"Warrior", "Rogue", "Priest", "Mage", "Warlock"},
    "Night Elf": {"Warrior", "Hunter", "Rogue", "Priest", "Druid"},
}
sys.path.insert(0, str(Path(__file__).parent))
import talent_check  # noqa: E402

TREES = {cls: list(talent_check.load(cls)) for cls in (
    "Warlock", "Priest", "Shaman", "Rogue", "Mage", "Druid", "Paladin", "Hunter", "Warrior")}
NOVELTY = {
    "genuine_new_discovery",
    "substantial_evolution",
    "meaningful_variant",
    "independent_rediscovery",
    "mechanical_duplicate",
    "exact_duplicate",
}
PUBLISHABLE = {"genuine_new_discovery", "substantial_evolution", "meaningful_variant"}
RATINGS = {
    "Exceptional potential",
    "Strong potential",
    "Moderate potential",
    "Situational potential",
    "Limited potential",
    "Insufficient information",
    "Not applicable",
}
TALENT_STATUS = {
    "complete_rank_verified",
    "complete_split_ranks_partially_verified",
    "split_only_unverified",
}
EFFECT_KEYS = [
    "solo_leveling",
    "solo_elites",
    "sustained_grinding",
    "dungeons",
    "healing",
    "tanking",
    "world_pvp",
    "battlegrounds",
    "exploration",
    "resource_efficiency",
    "survivability",
    "equipment_accessibility",
]
REQUIRED = [
    "id",
    "name",
    "race",
    "class",
    "archetype",
    "environments",
    "objective",
    "novelty",
    "generated_by",
    "why_claude_chose_it",
    "talents",
    "engine",
    "advantage",
    "tradeoffs",
    "effectiveness",
    "confidence",
    "professions",
    "equipment",
    "blind_spot",
    "recommendation",
    "open_questions",
]


def validate(builds: list[dict], catalog_ids: set[str]) -> list[str]:
    errors: list[str] = []
    seen: set[str] = set()
    for b in builds:
        bid = b.get("id", "<missing id>")
        for key in REQUIRED:
            if key not in b:
                errors.append(f"{bid}: missing field {key}")
        if bid in seen:
            errors.append(f"{bid}: duplicate id")
        seen.add(bid)
        race, cls = b.get("race"), b.get("class")
        if cls not in LEGAL.get(race, set()):
            errors.append(f"{bid}: illegal race/class {race} {cls}")
        nov = b.get("novelty", {})
        if nov.get("classification") not in NOVELTY:
            errors.append(f"{bid}: bad novelty classification")
        if nov.get("classification") not in PUBLISHABLE:
            errors.append(f"{bid}: non-publishable classification published")
        for rel in nov.get("related_ids", []):
            if rel not in catalog_ids:
                errors.append(f"{bid}: related id {rel} not in catalog")
        t = b.get("talents", {})
        split = t.get("split", {})
        if set(split) != set(TREES.get(cls, [])):
            errors.append(f"{bid}: split trees {sorted(split)} do not match {cls}")
        if sum(split.values()) != 51:
            errors.append(f"{bid}: split totals {sum(split.values())}, not 51")
        if t.get("status") not in TALENT_STATUS:
            errors.append(f"{bid}: bad talent status")
        listed: dict[str, int] = {}
        for tal in t.get("talents", []):
            if tal.get("tree") not in split:
                errors.append(f"{bid}: talent {tal.get('name')} tree {tal.get('tree')} invalid")
                continue
            rank, mx = tal.get("rank"), tal.get("max_rank")
            if isinstance(rank, int) and isinstance(mx, int) and not 0 < rank <= mx:
                errors.append(f"{bid}: {tal.get('name')} rank {rank}/{mx}")
            if isinstance(rank, int):
                listed[tal["tree"]] = listed.get(tal["tree"], 0) + rank
            row, req = tal.get("row"), tal.get("points_required")
            if isinstance(req, int) and req > split[tal["tree"]] - (rank or 0):
                errors.append(
                    f"{bid}: {tal.get('name')} needs {req} prior points in {tal['tree']}"
                    f" but only {split[tal['tree']] - (rank or 0)} other points are spent there"
                )
            del row
        for tree, pts in listed.items():
            if pts > split.get(tree, 0):
                errors.append(f"{bid}: listed ranks in {tree} ({pts}) exceed split")
        if t.get("status") == "complete_rank_verified":
            for tree, pts in split.items():
                if listed.get(tree, 0) != pts:
                    errors.append(
                        f"{bid}: status claims complete but {tree} lists {listed.get(tree, 0)}"
                        f" of {pts} points"
                    )
        eff = b.get("effectiveness", {})
        for key in EFFECT_KEYS:
            row = eff.get(key)
            if not row or row.get("rating") not in RATINGS or not row.get("reason"):
                errors.append(f"{bid}: effectiveness.{key} missing rating/reason")
        profs = [p for p in b.get("professions", []) if p.get("primary", True)]
        if len(profs) > 2:
            errors.append(f"{bid}: more than two primary professions")
    return errors


def esc(s: object) -> str:
    return html.escape(str(s))


def md_build(b: dict) -> str:
    t = b["talents"]
    split = " / ".join(f"{v} {k}" for k, v in t["split"].items())
    lines = [
        f"### {b['id']}: {b['name']}",
        "",
        f"**{b['race']} {b['class']}** · {b['archetype']} · Novelty: "
        f"`{b['novelty']['classification']}` · Generated by: {b['generated_by']['summary']}",
        "",
        f"- **Environments:** {', '.join(b['environments'])}",
        f"- **Primary objective:** {b['objective']}",
        f"- **Related historical builds:** {', '.join(b['novelty'].get('related_ids') or ['none'])}"
        f" — {b['novelty']['rationale']}",
        "",
        "#### Why Claude chose it",
        "",
        b["why_claude_chose_it"],
        "",
        "#### Talent architecture",
        "",
        f"- **Split:** {split} (51) · **Status:** `{t['status']}`",
        f"- **Status note:** {t.get('status_note', '')}",
        "",
        "| Talent | Tree | Ranks | Role | Notes |",
        "| --- | --- | --- | --- | --- |",
    ]
    for tal in t["talents"]:
        rank = tal.get("rank")
        mx = tal.get("max_rank")
        lines.append(
            f"| {tal['name']} | {tal['tree']} | {rank if rank is not None else '?'}/"
            f"{mx if mx is not None else '?'} | {tal.get('role', '')} | {tal.get('note', '')} |"
        )
    if t.get("substitutions"):
        lines += ["", "**Optional substitutions:** " + "; ".join(t["substitutions"])]
    if t.get("leveling"):
        lines += ["", "**Leveling milestones:**", ""]
        lines += [f"- Level {m['level']}: {m['milestone']}" for m in t["leveling"]]
    e = b["engine"]
    lines += [
        "",
        "#### Defining mechanical engine",
        "",
        f"- **Loop:** {e['loop']}",
        f"- **Resource engine:** {e['resource']}",
        f"- **How the pieces reinforce each other:** {e['reinforcement']}",
        f"- **What interrupts it:** {e['limits']}",
        "",
        "#### Potential advantage",
        "",
        b["advantage"],
        "",
        "#### Trade-offs",
        "",
        b["tradeoffs"],
        "",
        "#### Speculative effectiveness",
        "",
        "| Area | Rating | Reasoning |",
        "| --- | --- | --- |",
    ]
    for key in EFFECT_KEYS:
        row = b["effectiveness"][key]
        lines.append(f"| {key.replace('_', ' ')} | {row['rating']} | {row['reason']} |")
    c = b["confidence"]
    lines += [
        "",
        f"**Confidence:** documented mechanics: {c['documented']}; structural feasibility: "
        f"{c['structural']}; speculative interactions: {c['speculative']}.",
        "",
        "#### Professions",
        "",
    ]
    for p in b["professions"]:
        lines.append(f"- **{p['name']}** (`{p['kind']}`): {p['benefit']}")
    q = b["equipment"]
    lines += [
        "",
        "#### Equipment",
        "",
        f"- **Weapons:** {q['weapons']}",
        f"- **Stats:** {q['stats']}",
        f"- **Essential:** {q['essential']}",
        f"- **Consumables:** {q['consumables']}",
        f"- **Affordable path:** {q['affordable']}",
        f"- **Aspirational:** {q['aspirational']}",
        "",
        "#### Community blind spot",
        "",
    ]
    bs = b["blind_spot"]
    lines += [
        f"- **Conventional priority:** {bs['conventional']}",
        f"- **This build prioritizes:** {bs['different']}",
        f"- **Where it may win:** {bs['advantage_where']}",
        f"- **Where the conventional build stays better:** {bs['conventional_better_where']}",
        f"- **Similar ideas known:** {bs['similar_exists']}",
        f"- **Why it may be overlooked:** {bs['why_overlooked']}",
        "",
        "#### Novelty assessment",
        "",
        b["novelty"]["assessment"],
        "",
        "#### Personal recommendation",
        "",
        b["recommendation"],
        "",
        "#### Open questions",
        "",
    ]
    lines += [f"- {q}" for q in b["open_questions"]]
    lines.append("")
    return "\n".join(lines)


def write_discoveries(mission: Path, data: dict) -> None:
    builds = data["builds"]
    head = [
        "# WoW Forever: Claude Opus Discoveries",
        "",
        "Generated from `wow_forever_builds.json` by `scripts/build_reports.py`. Do not edit by hand.",
        "",
        "These are creative, speculative build concepts. Structural checks (talent totals, tiers,",
        "legality) are not combat validation. Epistemic labels used in the text: **[Documented]**,",
        "**[Interpretation]**, **[Speculative]**, **[Unknown]**, **[Structural]**, **[Community]**.",
        "",
        "## Shared reference (applies to every build; not repeated per build)",
        "",
    ]
    head += [f"- {s}" for s in data["shared_reference"]]
    head += ["", "## Index", "", "| ID | Name | Race/Class | Novelty | Talents |", "| --- | --- | --- | --- | --- |"]
    for b in builds:
        split = "/".join(str(v) for v in b["talents"]["split"].values())
        head.append(
            f"| [{b['id']}](#{b['id'].lower()}-{slug(b['name'])}) | {b['name']} | "
            f"{b['race']} {b['class']} | {b['novelty']['classification']} | {split} |"
        )
    head.append("")
    body = [md_build(b) for b in builds]
    (mission / "WOW_FOREVER_CLAUDE_DISCOVERIES.md").write_text("\n".join(head + body))


def slug(s: str) -> str:
    out = "".join(ch.lower() if ch.isalnum() else "-" for ch in s)
    while "--" in out:
        out = out.replace("--", "-")
    return out.strip("-")


def write_comparison(mission: Path, data: dict, catalog: dict) -> None:
    keys = ["solo_elites", "dungeons", "battlegrounds", "world_pvp", "resource_efficiency"]
    short = {r: r.split()[0] for r in RATINGS}
    lines = [
        "# WoW Forever Build Comparison Matrix",
        "",
        "Generated from canonical JSON. Ratings are speculative forecasts, not measurements.",
        "Columns: Solo elites, Dungeons, Battlegrounds, World PvP, Resource efficiency.",
        "",
        "## Claude Opus mission builds",
        "",
        "| ID | Name | Race | Class | Split | Role | Professions | Elites | Dung | BG | WPvP | Res | Novelty |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for b in data["builds"]:
        split = "/".join(str(v) for v in b["talents"]["split"].values())
        profs = ", ".join(p["name"] for p in b["professions"] if p.get("primary", True))
        cells = [short[b["effectiveness"][k]["rating"]] for k in keys]
        lines.append(
            f"| {b['id']} | {b['name']} | {b['race']} | {b['class']} | {split} | {b['archetype']} | "
            f"{profs} | " + " | ".join(cells) + f" | {b['novelty']['classification']} |"
        )
    lines += [
        "",
        "## Historical concepts (cumulative catalog)",
        "",
        "| ID | Name | Race | Class | Engine tags | Source | Model |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for c in catalog["concepts"]:
        tags = ", ".join(c.get("mechanical_fingerprint", {}).get("engine_tags", [])[:4])
        lines.append(
            f"| {c['id']} | {c['name']} | {c.get('race')} | {c.get('class')} | {tags} | "
            f"{c.get('source_mission')} | {c.get('generating_provider_model')} |"
        )
    (mission / "WOW_FOREVER_BUILD_COMPARISON.md").write_text("\n".join(lines) + "\n")


def write_gems(mission: Path, data: dict) -> None:
    gems = [b for b in data["builds"] if b.get("hidden_gem")]
    lines = [
        "# WoW Forever: Claude Hidden Gems",
        "",
        "The candidates most likely to expose a genuinely overlooked mechanical advantage. Selected",
        "from `wow_forever_builds.json` (`hidden_gem` field). Speculative; see each build for",
        "trade-offs and open questions.",
        "",
    ]
    for i, b in enumerate(gems, 1):
        g = b["hidden_gem"]
        lines += [
            f"## {i}. {b['name']} ({b['id']}, {b['race']} {b['class']})",
            "",
            f"**Overlooked interaction:** {g['interaction']}",
            "",
            f"**Why it deserves consideration:** {g['why']}",
            "",
            f"**Where it probably loses:** {g['where_it_loses']}",
            "",
            f"**Cheapest way to find out:** {g['how_to_try']}",
            "",
        ]
    (mission / "WOW_FOREVER_CLAUDE_HIDDEN_GEMS.md").write_text("\n".join(lines))


def write_fragments(mission: Path, data: dict) -> None:
    phase_b = json.loads((mission / "phase_b/phase_b_classification.json").read_text())
    units = {
        u["unit_id"]: u
        for u in json.loads((mission / "phase_b/phase_a_units.json").read_text())["units"]
    }
    lines = [
        "# WoW Forever: dream fragments (Claude Opus mission)",
        "",
        "Unfinished ideas, inaccessible combinations, speculative interactions and abandoned",
        "branches, preserved rather than published. Generated from `wow_forever_builds.json`",
        "and `phase_b/phase_b_classification.json`. Raw dream text stays in the native run",
        "artifacts under `phase_a/runs` and `phase_c/runs` (unit ids below).",
        "",
        "## Structurally blocked or merged during synthesis",
        "",
        "| Stream | Idea | Source unit | Why not published | Legal alternative |",
        "| --- | --- | --- | --- | --- |",
    ]
    for f in data.get("fragments", []):
        lines.append(
            f"| {f.get('stream')} | {str(f.get('idea', '')).replace('|', '/')} | `{f.get('source')}` | "
            f"{str(f.get('structural_reason', '')).replace('|', '/')} | {f.get('legal_alternative') or 'none'} |"
        )
    lines += [
        "",
        "## Phase B curator: kept as fragments only",
        "",
        "| Idea | Class | Unit | Why |",
        "| --- | --- | --- | --- |",
    ]
    for f in phase_b.get("fragments", []):
        u = units.get(f["unit_id"], {})
        lines.append(
            f"| {u.get('name', '?')} | {u.get('race')} {u.get('class')} | `{f['unit_id']}` | "
            f"{f['why'].replace('|', '/')} |"
        )
    lines += [
        "",
        "## Independent rediscoveries (convergence, not published as new)",
        "",
        "Claude reached these historical engines without seeing them. Evidence of creative",
        "convergence, not of effectiveness.",
        "",
        "| Historical ids | Claude units | Note |",
        "| --- | --- | --- |",
    ]
    for c in data.get("convergence", []):
        lines.append(
            f"| {', '.join(c.get('historical_ids', []))} | {len(c.get('dream_unit_ids', []))} units | "
            f"{str(c.get('note', '')).replace('|', '/')} |"
        )
    (mission / "WOW_FOREVER_DREAM_FRAGMENTS.md").write_text("\n".join(lines) + "\n")


def write_explorer(mission: Path, data: dict, catalog: dict) -> None:
    template = (Path(__file__).parent / "explorer_template.html").read_text()
    payload = json.dumps(
        {"builds": data["builds"], "catalog": catalog["concepts"], "shared": data["shared_reference"]}
    ).replace("</", "<\\/")
    (mission / "WOW_FOREVER_BUILD_EXPLORER.html").write_text(
        template.replace("__DATA__", payload)
    )


def main() -> int:
    mission = Path(sys.argv[1])
    data = json.loads((mission / "wow_forever_builds.json").read_text())
    catalog = json.loads((mission / "wow_forever_discovery_catalog.json").read_text())
    ids = {c["id"] for c in catalog["concepts"]}
    errors = validate(data["builds"], ids)
    cat_ids = [c["id"] for c in catalog["concepts"]]
    if len(cat_ids) != len(set(cat_ids)):
        errors.append("catalog: duplicate concept ids")
    for b in data["builds"]:
        if b["id"] not in ids:
            errors.append(f"{b['id']}: published build missing from cumulative catalog")
    if errors:
        print("\n".join(errors))
        return 1
    write_discoveries(mission, data)
    write_comparison(mission, data, catalog)
    write_gems(mission, data)
    write_fragments(mission, data)
    write_explorer(mission, data, catalog)
    print(f"ok: {len(data['builds'])} builds, {len(ids)} catalog concepts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
