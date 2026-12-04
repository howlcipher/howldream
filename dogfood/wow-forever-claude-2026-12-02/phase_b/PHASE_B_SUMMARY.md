# Phase B summary: novelty curation of Claude Phase A

Curator: claude-opus-5-5. Full data: `phase_b_classification.json`.

## Scope

- 106 units: 40 baseline (conventional controls), 66 dream. One dream unit (Shaman run, `candidates/0/0/idea/5`) is the generator's cross-cutting summary line, not a build. It is labelled `not_applicable`.
- Units were grouped by mechanical engine (core loop plus resource engine, per class) into 59 concept groups. 27 groups hold more than one unit, and 21 groups mix baseline and dream units.
- No group spans runs. Each run had its own class focus: Night Elf Priest, broader, Dwarf Shaman, Human Warlock. The one priest from the broader run (Triage Tinker) has an engine of its own.
- Grouping convention: Eureka! is a cost-reduction window, so it counts as its own resource engine. Elune's Light only adds crit, so it is folded into the base loop.

## Novelty counts

| Label | All | Dream | Baseline |
| --- | --- | --- | --- |
| exact_duplicate | 0 | 0 | 0 |
| mechanical_duplicate | 0 | 0 | 0 |
| independent_rediscovery | 60 | 28 | 32 |
| meaningful_variant | 31 | 23 | 8 |
| substantial_evolution | 1 | 1 | 0 |
| genuine_new_discovery | 13 | 13 | 0 |
| not_applicable | 1 | 1 | 0 |

The two duplicate labels are unused because Phase A never saw the historical catalog. Every close match is therefore an independent rediscovery.

## Structural status

| Status | All | Dream |
| --- | --- | --- |
| ok | 58 | 33 |
| fixable | 40 | 28 |
| invalid_mechanic | 5 | 2 |
| unverified | 3 | 3 |

## Creative convergence worth noting

Claude reached these historical engines without seeing them:

- **Shieldsworn spell-block mana tank** (H1-PAL-001). All 4 Paladin units found it. Every one also tried to pair it with Holy Shock, which needs 52 points.
- **Rockbiter shield shaman that gains mana when struck** (H1-SHA-002). Undertow Brawler is nearly verbatim. It even repeats the historical error of spending Maelstrom Weapon on heals.
- **Water Shield crit battery** (H2P-SHA-002). Found 3 times: two baselines plus Static Tide. Static Tide spends the mana on healing, which is a new purpose.
- **Eureka! timed on Decimation Soul Fire** (H1-WLK-005). The Eureka Executioner baseline is the historical concept exactly.
- **Shadow and Flame cross-school alternation** (H1-WLK-003), Demonic Pact dual-buff (H1-WLK-002), and Soul Siphon drain/tap loop (H2P-WLK-002). Each was found 3 times across baseline and dream.
- **Coldflame Saber freeze-melee mage** (H1-MAG-001), Litany alternating heals (H1-PRI-002), Elune's Light plus Shadowform crit (H2P-PRI-002), Venom/Shank poisons (H1-ROG-001), and petless Shadowmeld sniper (H1-HUN-003).
- **Totemic Projection relocation** (H1-SHA-003/004/005, H2P-SHA-002). Rediscovered 3 times, so the dead mechanic is attractive to both model families. The Phase A prompt also seeded it.

## Genuinely new engines (dream)

- Aegis Crit Lantern: crits scheduled into Divine Aegis absorbs.
- Ward Breaker Counterspy and Null Auditor: offensive dispel denial.
- Puppet Relay: Mind Control as the primary engine.
- Mooncourier: priest flag carrier.
- Canopy Prospector: non-combat traversal.
- Malediction Quartermaster: per-pull demon-swap support.
- Ember Shepherd: GCD-free fire totems.
- Silencer's Bulwark and Hex Auditor: Purge/shock denial.
- Wolfline Courier: Ghost Wolf runner.
- Ankh Gambit: Reincarnation as a scheduled resource.
- Capacitor Arcanist: Arcane Blast charged in Eureka!.
- Umbral Aggro Broker is the one substantial_evolution. Combat Shadowmeld, a historical side trick, becomes a threat-as-resource engine.

## Main structural error patterns

1. **Prompt-seeded nonexistent mechanics.**
   - Earth Shield appears in 8 units. It is fatal in none of them, so each is fixable.
   - Totemic Projection is the core of 3 units (Totem Cartographer, Ley-Line Warden, Ley Surveyor), which are `invalid_mechanic`. Totemic Call only pulls totems to you. It is incidental in 3 more units.
   - Dark Pact is the core of 2 units (Blood Battery, Closed-Loop Battery), which are `invalid_mechanic`. It is incidental in 1 unit.
2. **Binding Heal was removed in Forever by the 2 Nov notes.** It appears in 6 priest units. This is not in the prompt's known-facts list, and the automated screen flagged only some of them.
3. **Off-by-one tier gates.**
   - Shadowform at Shadow 30.
   - Searing Light at Holy 15.
   - Venom at Assassination 20.
   - Call of Thunder at Elemental 20.
   - Hack and Slash at Combat 20.
   - Fingers of Frost at Frost 20.
   - Master Demonologist at Demonology 21.
4. **Two capstone-depth talents in one build.**
   - Shieldsworn plus Holy Shock (52 points).
   - Shieldsworn plus Champion of the Light.
   - Venom plus Seal Fate in a 20-point Assassination tree.
   - Primal Bite or Shifting Power at Feral 30.
5. **Invented talent names**: Shield Specialization, Nature's Guidance, Elemental Mastery, Elemental Precision, Unbreakable Will, Improved Healthstone, Devastation, and Fel Intellect.
6. **Smaller rules errors.**
   - Maelstrom Weapon used for heals. It affects Lightning Bolt only.
   - Sacrifice buffs given to the wrong demon.
   - A "soul shard bank" for Decimation Soul Fire, which costs no shard inside the Decimation window.

## Shortlist and fragments

- 33 dream units are shortlisted:
  - Night Elf Priest: 12
  - Human Warlock: 8
  - Dwarf Shaman: 10
  - one each for Druid, Mage and Rogue
- All shortlisted units are `ok` or `fixable`, with one representative per engine where possible.
- 10 units are kept only as dream fragments. The reasons are in the JSON.
