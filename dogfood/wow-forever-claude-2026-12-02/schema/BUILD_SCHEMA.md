# Canonical build schema: `howldream.wow.build/v1`

One JSON object per published build. `wow_forever_builds.json` is
`{"schema": "howldream.wow.builds/v1", "generated": ISO, "shared_reference": [str], "builds": [build]}`.
Markdown reports, the comparison matrix, hidden gems and the HTML explorer are generated
from it by `scripts/build_reports.py`. `scripts/talent_check.py check` verifies every
allocation against the verified Forever talent data (`research/talents_<class>.json`).

Epistemic labels inside prose: **[Documented]** (from the verified talent text or cited
source), **[Interpretation]**, **[Speculative]**, **[Unknown]**, **[Structural]**,
**[Community]**. Never invent numbers, DPS, win rates or percentages that are not in the
talent text. Do not repeat universal mechanics (camping, consumable +25%, Stamina 15 HP)
in every build: they live in `shared_reference`; mention them only where they make a
build different.

| Field | Type | Rules |
| --- | --- | --- |
| `id` | str | `C1-<CLS>-NNN` (CLS: WLK PRI SHA ROG MAG DRU PAL HUN WAR). Unique. |
| `name` | str | Build name. |
| `race`, `class` | str | Legal Alliance pair. |
| `archetype` | str | Short role phrase, e.g. "offensive dispel support". |
| `environments` | [str] | Subset of: solo questing, solo elites, sustained grinding, five-player dungeons, battlegrounds, world PvP, exploration. |
| `objective` | str | Primary optimization objective, one sentence. |
| `novelty` | obj | `classification` (genuine_new_discovery / substantial_evolution / meaningful_variant only; duplicates are never published), `related_ids` (catalog ids: H1-*, H2P-*, or Phase A unit concept ids `CA-*`), `rationale` (one line), `assessment` (what distinguishes it from the related ids). |
| `generated_by` | obj | `summary` (e.g. "Claude Opus 5.5 via native HowlDream (Phase A/C) + Claude Opus synthesis agent"), `dream_units` ([unit ids it descends from]), `models` ([actual model ids]), `synthesis_agent` (str). |
| `why_claude_chose_it` | str | Why these talents, race, professions; the attracting interaction; the assumption challenged; why it might be worth playing. |
| `talents` | obj | See below. |
| `engine` | obj | `loop`, `resource`, `reinforcement` (how abilities, racials, resources, professions, equipment reinforce each other), `limits` (what interrupts or limits the engine). |
| `advantage` | str | What it might do better than a conventional alternative, and why that could emerge. |
| `tradeoffs` | str | What is sacrificed. Be willing to say "interesting but likely limited". |
| `effectiveness` | obj | Keys: solo_leveling, solo_elites, sustained_grinding, dungeons, healing, tanking, world_pvp, battlegrounds, exploration, resource_efficiency, survivability, equipment_accessibility. Each `{rating, reason}`; rating one of: Exceptional potential, Strong potential, Moderate potential, Situational potential, Limited potential, Insufficient information, Not applicable. |
| `confidence` | obj | `documented`, `structural`, `speculative`: each "high" / "medium" / "low" plus a short reason. |
| `professions` | [obj] | At most two with `primary: true`. Each `{name, primary, kind, benefit}`; kind: profession_exclusive / crafting_convenience / economic / purchasable_consumable / thematic. Never justify a profession by a consumable anyone can buy. |
| `equipment` | obj | `weapons`, `stats`, `essential`, `optional`, `consumables`, `affordable`, `aspirational`. Avoid rare-item dependence. |
| `blind_spot` | obj | `conventional`, `different`, `advantage_where`, `conventional_better_where`, `similar_exists`, `why_overlooked`. |
| `recommendation` | str | When it becomes interesting while leveling; what would make it worth playing. |
| `open_questions` | [str] | Unresolved interactions (not mandatory experiments). |
| `hidden_gem` | obj or omitted | `{interaction, why, where_it_loses, how_to_try}` only for the strongest overlooked-advantage candidates. |
| `active_character` | str or omitted | "Howl Haze", "Howl Cipher" or "Howl Stray" when written for that character. |
| `sources` | [str] | Talent data refs, plus any community sources consulted. |

## `talents`

```json
{
  "split": {"Affliction": 31, "Demonology": 20, "Destruction": 0},
  "status": "complete_rank_verified",
  "status_note": "talent_check.py: OK",
  "talents": [
    {"name": "Soul Siphon", "tree": "Affliction", "row": 5, "rank": 3, "max_rank": 3,
     "points_required": 20, "role": "required", "note": "core drain scaling"}
  ],
  "substitutions": ["..."],
  "leveling": [{"level": 20, "milestone": "..."}]
}
```

- `split` keys are exactly the class's three trees and sum to 51.
- `talents` lists EVERY talent point (ranks sum to 51) with exact names from the talent
  data; `role` is required / supporting / filler. `points_required` = 5*(row-1).
- `status`: `complete_rank_verified` only if `python3 scripts/talent_check.py check` passes
  for that build. Otherwise fix it. Do not publish an illegal allocation.
- `leveling`: important mechanical milestones (when the engine turns on).
