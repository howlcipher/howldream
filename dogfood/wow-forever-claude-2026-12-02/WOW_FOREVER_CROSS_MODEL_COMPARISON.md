# Cross-model comparison: Claude Opus 5.5 vs AGY Hydrogen (WoW Forever)

Scope: one Claude Opus mission (this directory) against Mission I (AGY Hydrogen,
`dogfood/wow-forever-2026-12-02/`, gemini-4-hydrogen xhigh/high/medium) and a snapshot of
Hydrogen's Mission II, which stalled after two raw runs. One mission per model, different
prompts, different grounding, different orchestration. **Nothing here supports a claim that
one model is generally better.** Each row is labeled **[Observed]** (measured from
artifacts) or **[Impression]** (my reading).

## 1. Independent convergence (same engine, reached without seeing the other)

Claude's Phase A never saw the historical portfolio. The Phase B curator found 60
independent rediscoveries (28 dream, 32 baseline) and no copies. **[Observed]**

| Engine | Hydrogen id | Claude rediscovery |
| --- | --- | --- |
| Shieldsworn spell-block mana tank | H1-PAL-001 | all 4 Claude Paladin units (all also tried Holy Shock, which needs 52 points) |
| Rockbiter shield shaman, mana when struck | H1-SHA-002 | Undertow Brawler, almost verbatim, including the same Maelstrom-heal error |
| Water Shield crit battery | H2P-SHA-002 | found 3 times |
| Eureka! timed on Decimation Soul Fire | H1-WLK-005 | Eureka Executioner baseline, exact |
| Shadow and Flame cross-school alternation | H1-WLK-003 | 3 times |
| Demonic Pact dual buff | H1-WLK-002 | 3 times |
| Soul Siphon drain/tap loop | H2P-WLK-002 | 3 times |
| Coldflame Saber freeze-melee mage | H1-MAG-001 | yes |
| Litany alternating heals | H1-PRI-002 | Litany Metronome |
| Totemic Projection relocation (dead mechanic) | H1-SHA-003/004/005 | 3 times; the Phase A brief also seeded it |

Convergence is evidence that both models find the same "obvious unconventional" engines from
the same public mechanics. It is not evidence those engines are effective. **[Interpretation]**

## 2. Where Claude went somewhere Hydrogen did not

The curator judged 13 Claude dream engines genuinely new against 78 historical concepts.
**[Observed]** The published builds that carry those engines:

| Build | Engine no historical concept uses |
| --- | --- |
| C1-WLK-001 Waylight Shepherd | Voidwalker escort/bodyguard with Demonic Brand threat redirection and no-threat Health Funnel |
| C1-WLK-002 Harvest Tempo | mana from Drain Soul kills (Soul Harvest) rather than Life Tap |
| C1-WLK-006 Tap Mill | Felhunter sacrifice health regeneration as Life Tap income (replaces the removed Dark Pact) |
| C1-PRI-001 Soulclock Lantern | Soul Warding + Renewed Hope cancelling Weakened Soul for near-continuous tank shields |
| C1-PRI-002 Mending Detonator | Holy Nova's party heal detonating Prayer of Mending on demand |
| C1-PRI-004 Counterspy Relay | offensive dispel, Mana Burn, Silence, Mind Control: resource denial as the main role |
| C1-PRI-005 Mooncourier | priest flag carrier built on Elune's Grace and recurring self-shields |
| C1-PAL-901 Verdict Lock Arbiter | Seal of Command judgement doubled on stunned targets with Swift Judgement |
| C1-MAG-002 / -003 | Winter's Chill spent by point-blank Cone of Cold; Arcane Blast charged inside Eureka! |
| C1-SHA-001 Reel-Line Kiln | Fire totems as remote Fire Nova mines plus Totemic Call reeling the lure and roots back (inverts H1-SHA-005) |
| C1-SHA-003 Parry-Current Auditor | Improved Stormstrike resets on enemy dodge/parry to hunt healers, with Purge and Grounding denial |
| C1-SHA-006 Ankh Courier | Reincarnation timer as the risk budget for a Ghost Wolf objective runner |

**[Impression]** Claude's distinct ideas lean toward *roles* (escort, flag carrier, resource
denial, pull control) and *timing interactions* (cooldown cancellation, proc detonation),
where Hydrogen's lean toward *stat and resource stacking* across many talents and
professions. Two prompts and two grounding documents confound this.

## 3. Cross-model synthesis (Phase D)

Each synthesis stream was required to fuse a Claude engine with a Hydrogen one:

- C1-WLK-005 Pact Quartermaster: Claude's per-pull demon swapping + H1-WLK-002's Demonic Pact
  sacrifice retention.
- C1-PRI-003 Moonwake Sexton: Claude's Spirit Tap via Vampiric Embrace kills + H2P-PRI-002's
  Night Elf Shadow crit, keeping heals by skipping Shadowform.
- C1-ROG-001 Ghoststep Counter-Ambusher: Claude's Gouge-pivot + H1-ROG-003 counter-attack
  rogue, using Ghostly Strike's Forever stealth-skip clause that no historical build used.
- C1-MAG-001 Spell-Sink Warden: Magic Absorption mana return closing H1-MAG-003's
  mana-as-health loop.
- C1-DRU-901 Furor Battery Warden: Forever Furor's out-of-Bear energy banking vs
  H1-DRU-001's mana-spending Shifting Power.

## 4. Mechanical grounding

| Measure | Hydrogen | Claude | Notes |
| --- | --- | --- | --- |
| Published builds with an unreachable talent (same screen) | 12 / 40 **[Observed]** | 0 / all **[Observed]** | Claude builds were checked with `talent_check.py` against verified data; Hydrogen's were not. **Tooling, not model.** |
| Unknown talent names in published builds | 9 / 40 **[Observed]** | 0 **[Observed]** | same caveat |
| Raw dream units with structural problems (blind phase) | not comparable | 40 fixable + 5 invalid of 106 **[Observed]** | Claude's own blind output made the same classes of error |
| Errors inherited from grounding | Maelstrom-heal, Demonic Pact "+30%" | Dark Pact, Earth Shield, Totemic Projection, Binding Heal | both inherited the same stale grounding (`H1` file) |
| With verified talent sheet as evidence | not tried | 59 / 59 given Phase C allocations legal (4 of 63 omitted one) **[Observed]** | the strongest lever, independent of model |

Evidence: `evidence/structural_screen_cross_model.txt`, `phase_b/PHASE_B_SUMMARY.md`,
`phase_c/*_allocation_check.json`.

## 5. Explanatory depth, accessibility, consistency

- **Explanatory depth [Impression]:** Claude's raw IDEA lines were long (8–10 KB per
  5-idea call) and carried explicit ASSUMPTION and UNKNOWN lines; Hydrogen's Mission I raw units
  were shorter and often split one concept across several IDEA lines (curator finding 8), which
  hurt clustering.
- **Honesty markers [Observed]:** Claude wrote "allocation unverified" or "tier placement
  unverified" in many Phase A ideas instead of inventing placements; Mission I's compendium
  headers disagreed with build bodies for 13 builds (curator finding 1).
- **Accessibility [Impression]:** both favor craftable or questable gear; Claude's synthesis
  more often justified professions by exclusive effects and rejected purchasable-consumable
  justifications, which the brief required explicitly.
- **Output consistency [Observed]:** this mission has one canonical JSON from which every
  report is generated, so no header/body drift is possible. Mission I hand-wrote parallel
  Markdown files. This is orchestration, not model.

## 6. Application and orchestration differences

| | Mission I (Hydrogen) | This mission (Claude) |
| --- | --- | --- |
| Native provider path | needed an external bridge script, later an `agy-json` adapter | existing `claude-json` adapter, no code |
| Reasoning cost | xhigh ~10 min / 4 calls | max > 600 s / call (unusable); high 50–180 s / call |
| Rate limits | not reported | hit 4 times (shared account with the orchestrator's own subagents) |
| Long-form synthesis | Hydrogen specialists, hand-written reports | Claude Opus subagents writing schema JSON, validated and rendered by scripts |
| Data loss | not observed | observed once, then fixed in the engine |

## 7. Limitations

One mission per model; different prompts, grounding versions, effort levels and
orchestrators; one curator (a Claude model) judged novelty for both, which could bias
toward Claude's framing; no combat validation of any build; Mission II for Hydrogen is
incomplete. Treat every comparative statement as a hypothesis for the next mission.
