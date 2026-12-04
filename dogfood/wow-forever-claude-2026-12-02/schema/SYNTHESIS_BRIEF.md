# Synthesis brief (Phases D and E)

You turn native HowlDream dream output into fully specified, structurally legal builds in
the canonical schema (`schema/BUILD_SCHEMA.md`). All paths are relative to the mission dir
`/run/host/run/media/system/tallgeese/dev/howldream-claude/dogfood/wow-forever-claude-2026-12-02/`.

## Inputs
- Phase A (blind) units: `phase_b/phase_a_units.json`; curator verdicts, concept groups,
  shortlist and fragments: `phase_b/phase_b_classification.json`, `phase_b/PHASE_B_SUMMARY.md`.
- Phase C (directed novelty, talent sheet supplied, all allocations legal) runs:
  `phase_c/runs/hd-*/candidates.jsonl` and `baseline.jsonl` (each line has `text`; the
  `experiment.json` `name` tells you the stream). Allocation check: `phase_c/*_allocation_check.json`.
- Historical catalog (AGY Hydrogen Mission I `H1-*`, Mission II in progress `H2P-*`):
  `historical/historical_catalog.json` (mechanical fingerprints, explored_engines).
- Verified talent data: `research/talents_<class>.json`, compact `research/sheets/<Class>.md`,
  findings `research/FOREVER_TALENT_RESEARCH.md`. Checker: `scripts/talent_check.py`.
- Grounding (mechanics outside talents): `../wow-forever-2026-12-02/WOW_FOREVER_MECHANICS_GROUNDING.md`
  with corrections below taking precedence.

## Corrections that override older grounding
Dark Pact and Curse of Shadow were removed (Warlock). Earth Shield does not exist (Shaman).
Binding Heal was removed (Priest). Totemic Projection is now Totemic Call (pulls totems to
you); Totemic Recall is baseline. Maelstrom Weapon affects Lightning Bolt only. Water Shield
is a 1-point Restoration row-3 talent. Shadowform (Shadow row 7, needs Vampiric Embrace)
blocks healing spells. No evidence that Shamans can dual-wield. Penance, Holy Fire and Smite
are Holy school; Starshards is Arcane. Demonic Pact only stops a different summon from
cancelling Demonic Sacrifice. Life Tap's Spirit scaling has no published coefficient.
Consumables: a purchasable sharpening stone needs no profession; bandages reportedly need
First Aid skill (weakly sourced). Treat anything else unverified as **[Unknown]**.

## The player
Active characters: Howl Haze (Human Warlock), Howl Cipher (Night Elf Priest), Howl Stray
(Dwarf Shaman). Holding off on Warrior, Mage, Rogue but curious. Values mechanical depth,
rare or unusual race/class pairs, meaningful solo play, five-player dungeons, healing and
group utility, battlegrounds, world PvP, resource management, exploration, independent
progression, engineering/hacking flavor, discovering interactions rather than copying guides,
and accessible equipment. Not interested in 40-player raids or parses. A character must be
interesting to play, not just unusual on paper. US PvP realm, Alliance, level 60, 51 points,
two primary professions, Skyborne excluded.

## Rules
1. Publish only genuine_new_discovery, substantial_evolution or meaningful_variant. A new
   name, biography, swapped gathering profession or minor talent shuffle is not new. If the
   best idea is an independent rediscovery of a historical engine, do not publish it as a
   build; record it in your `convergence` list instead.
2. Every published build has a complete 51-point allocation that passes
   `python3 scripts/talent_check.py check <your file>`. Run it. Fix until it passes. Use only
   talent names from the talent data. List every rank.
3. If a dream depends on a removed or nonexistent mechanic: preserve it in `fragments` with
   the structural reason, then publish a legal alternative only if it keeps meaningful value.
4. No combat simulation, invented damage, DPS, win rates or performance percentages. Numbers
   may only come from verified talent text. Use the epistemic labels.
5. Ratings are reasoned forecasts with reasons, not measurements. Be willing to say a concept
   is interesting but limited.
6. Professions: distinguish exclusive advantages from convenience, economy, purchasable
   consumables and theme. Never justify a profession by something anyone can buy.
7. Do not repeat universal mechanics in every build. Mention camping, the consumable bonus or
   Stamina scaling only where they make this build different.
8. Phase D (cross-model synthesis): include at least one build per stream that deliberately
   combines a Claude engine with a historical Hydrogen engine (cite both) into something
   neither explored. Classify it honestly (usually substantial_evolution).
9. Mark 1 or 2 builds per stream `hidden_gem` only if the overlooked interaction is
   genuinely strong.
10. Community blind spot: you may use WebSearch to check whether similar ideas are already
    discussed; record what you found or "no search performed". Absence from a quick search is
    not proof of originality.

## Output (write only your own file)
`synthesis/builds_<stream>.json`:
```json
{"stream": "...", "agent_model": "<your model id>", "builds": [ ... schema builds ... ],
 "convergence": [{"dream_unit_ids": [...], "historical_ids": [...], "note": "..."}],
 "fragments": [{"source": "unit id or idea", "idea": "...", "structural_reason": "...", "legal_alternative": "build id or none"}],
 "active_character_notes": "free text: which builds you would recommend for the active character and why, including the best historical (H1/H2P) options, judged without favoring Claude's"}
```
Build ids: `C1-<CLS>-NNN` with the number range given in your task. `related_ids` may cite
`H1-*`, `H2P-*` or Phase B concept groups written as `CA-<concept_group>` (for example
`CA-PRI-LITANY`). `generated_by.dream_units` lists the HowlDream unit ids the build descends
from (Phase A unit ids or Phase C `run_id/candidates/0/N/idea/M`).
