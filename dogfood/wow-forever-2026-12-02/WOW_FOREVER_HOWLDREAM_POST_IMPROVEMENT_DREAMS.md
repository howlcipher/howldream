# World of Warcraft: Forever — Post-Improvement Native HowlDream Runs

**Executed:** 2026-12-03T02:28–02:30 UTC (after all Round 1–3 remediations verified)  
**Model / Profile:** `gemini-4-hydrogen-medium` via reviewed operator bridge (`/tmp/howldream-wow-operator/agy_hydrogen_medium.json`) · Offline deterministic `cluster --external`, `export`, `trace`  
**Artifact Directory:** [post_improvement_runs/](file:///run/host/run/media/system/tallgeese/dev/howldream/dogfood/wow-forever-2026-12-02/post_improvement_runs/)  
**Historical Preservation Guarantee:** All original Cycles 1A–1D and Cycles 5–6 directories in [runs/](file:///run/host/run/media/system/tallgeese/dev/howldream/dogfood/wow-forever-2026-12-02/runs/) remain 100% unmodified.

---

## 1. Before-vs-After Quantitative Comparison

| Workflow | Pre-Fix Run / Artifact | Post-Fix Run / Artifact | Measured Improvement |
| --- | --- | --- | --- |
| **External Specialist Clustering** (`24` ideas) | [`hdx-85446a380698`](file:///run/host/run/media/system/tallgeese/dev/howldream/dogfood/wow-forever-2026-12-02/external/clustered_ideas.json) (`11` clusters) | [`hdx-c6ae96611bda`](file:///run/host/run/media/system/tallgeese/dev/howldream/dogfood/wow-forever-2026-12-02/post_improvement_runs/clustered_ideas_after.json) (**`22` clusters**) | `repeated_family_ratio` **0.542 -> 0.083**; `context_echo_ratio` **0.625 -> 0.0**; `DISCOVERY_ANCHORING_HIGH` **cleared**; `"IDEA: IDEA:"` doubling **eliminated**. |
| **Rogue Discovery (`c1a_rogues_req.json`)** | [`hd-20261202-211220-17b3b5f9ccf2`](file:///run/host/run/media/system/tallgeese/dev/howldream/dogfood/wow-forever-2026-12-02/runs/hd-20261202-211220-17b3b5f9ccf2/metrics.json) (`4` clusters / `15` ideas) | [`hd-20261203-022822-67097ca435f7`](file:///run/host/run/media/system/tallgeese/dev/howldream/dogfood/wow-forever-2026-12-02/post_improvement_runs/hd-20261203-022822-67097ca435f7/metrics.json) (**`7` clusters / `10` ideas**) | `repeated_family_ratio` **0.733 -> 0.300**; `evidence_echo_ratio` **1.0 -> 0.0**; `novel_concept_ratio` **0.400 -> 0.800**; `lexical_diversity` **0.681 -> 0.745**; `NIGHTMARE_CHALLENGE` nodes **omitted** in `dream` mode; live `--progress` streamed to stderr; `compact_families()` readable (`dwarf, rogue, shinobi...`). |
| **Atomic Unit Export + Trace** | [`c1a_exported_unit.json`](file:///run/host/run/media/system/tallgeese/dev/howldream/dogfood/wow-forever-2026-12-02/c1a_exported_unit.json) (`14` issues incl. `4` sibling `IDEA`s; `trace` on `.../idea/2` -> exit `2` / `[]`) | [`exported_unit_after.json`](file:///run/host/run/media/system/tallgeese/dev/howldream/dogfood/wow-forever-2026-12-02/post_improvement_runs/exported_unit_after.json) (**`6` issues: `5` `ASSUMPTION`s + own `IDEA`**, **`0` leaked siblings**) | Sibling `IDEA:` leakage **eliminated** while keeping unit's own claim + assumptions; `howldream trace .../candidates/0/0/idea/2 --output ...` exits `0` with full objective-to-candidate DAG chain. |
| **Cycle 1D Command Replay (`hd-20261202-212803-d64edae40c8e`)** | Exit `2` (`"command requires explicit operator --command-config"`); Cycle 1D `wake`: `3` clusters / `33` ideas (`0.909` repeated) | [`hd-20261203-022929-79c2e1a9953b`](file:///run/host/run/media/system/tallgeese/dev/howldream/dogfood/wow-forever-2026-12-02/post_improvement_runs/hd-20261203-022929-79c2e1a9953b/manifest.json) (`status: COMPLETE`, `parent_run: d64edae40c8e`, **`13` clusters / `18` ideas**) | `--allow-remote --command-config` **succeeds cleanly** (`COMPLETE`); `repeated_family_ratio` **0.909 -> 0.278**; `context_echo_ratio` **0.333 -> 0.056**; `novel_concept_ratio` **0.889**. |

---

## 2. Post-Improvement Generated Rogue Concepts (`hd-20261203-022822-67097ca435f7`)

With fixed `compact_families()` (`['dwarf, rogue, counter, duelist, riposte, bruiser, subtlety, combat', 'dwarf, rogue, shinobi, saboteur, poison, trap, infiltrator, assassination', ...]`), Candidate 1 produced five distinct builds instead of repeating Candidate 0's Shinobi archetype:

- `candidates/0/0/idea/1` (`cluster-1`): **Dwarf Rogue — Counter-Duelist Riposte Bruiser** (`Setup`, `Deflection`, `Riposte`, `Ghostly Strike`, `Hemorrhage`, `Rupture`, `Stoneform`, slow MH Mace/Fist + fast OH Dagger, Engineering + Mining)
- `candidates/0/0/idea/2` (`cluster-2`): **Dwarf Rogue — Shinobi Saboteur & Poison-Trap Infiltrator** (`Shank`/`Venom`, `Master of Deception`, `Sap`/`Distract`, `Find Treasure`/`Lockpicking`, dual fast Daggers, Engineering + Herbalism)
- `candidates/0/0/idea/3` (`cluster-3`): **Dwarf Rogue — Stoneform Anti-Attrition Poison-Brewer** (Deep Assassination `Improved/Vile Poisons`/`Seal Fate`, `Shank`/`Venom` without haste racials, Alchemy + Herbalism)
- `candidates/0/0/idea/4` (`cluster-4`): **Gnome Rogue — Eureka! Energy-Pooling Burst Assassin** (`Expansive Mind` +5% max energy + `Vigor` + `Preparation` + `Eureka!` -10% cost / +10% dmg + `Escape Artist`, slow MH / stat OH Dagger, Engineering + Enchanting)
- `candidates/0/0/idea/5` (`cluster-5`): **Gnome Rogue — Gadget-Kiting Bleed & Poison Skirmisher** (`Garrote`/`Rupture` + Crippling + `Escape Artist`/`Vanish` + Engineering gadgets, dual fast Fist Weapons or Daggers, Engineering + Alchemy)
- `candidates/0/1/idea/1` (`cluster-1`): **Dwarf Rogue — Vault-Breacher & Node-Hijacker** (`Find Treasure`, `Lockpicking`, `Sap`/`Blind`/`Distract`/`Preparation` + `Stoneform` purge-before-Vanish, MH Mace + OH Dagger, Mining + Engineering)
- `candidates/0/1/idea/2` (`cluster-6`): **Dwarf Rogue — Anti-Plate Chokepoint Disruptor** (`Improved Expose Armor`, Mace stun-locks, `Ghostly Strike`, `Riposte`, `Evasion`, `Stoneform`, dual Maces or Mace/Sword, Blacksmithing sharpening stones + Mining)
- `candidates/0/1/idea/3` (`cluster-3`): **Dwarf Rogue — Shank/Venom Rapid-Application Poison Assassin** (`Cold Blood`/`Kidney Shot` burst poison cadence compensating for zero haste racial, ultra-fast dual Daggers, Herbalism + Alchemy)
- `candidates/0/1/idea/4` (`cluster-4`): **Gnome Rogue — Sticky Anti-Caster Reflector & Interrupt Specialist** (`Escape Artist`, `Expansive Mind`, `Eureka!` `Kick`/`Gouge`/`Kidney` + Mind-Numbing chains, Engineering Spell Reflectors + `Net-o-Matic`, Enchanting self-disenchant + weapon/resist enchants)
- `candidates/0/1/idea/5` (`cluster-7`): **Gnome Rogue — Twin-Fist On-Hit Proc & Buff-Stacker** (`Expansive Mind` + `Eureka!` + `Adrenaline Rush`/`Blade Flurry`/`Slice and Dice` proc rolls on dual Fist Weapons, Enchanting *Crusader*/*Fiery*/*Lifestealing* + Alchemy elixirs)

---

## 3. Post-Improvement Replayed Cycle 1D Concepts (`hd-20261203-022929-79c2e1a9953b`)

Replayed directly from historical `hd-20261202-212803-d64edae40c8e` (`dream` -> `replay --allow-remote --command-config`):

- **Concept Group A (Cand 0):** **Dwarf Paladin** (`Blacksmithing + Enchanting`, buckles/repair + ring enchants/oils + First Aid curatives + Camping), **Night Elf Druid** (`Alchemy + Leatherworking`, Speed Saddles/kits + `Mixology`/*Philosopher's Stone* + `Shadowmeld` camp resets), **Human Priest** (`Tailoring + Alchemy`, *Cloth Scavenging* -> First Aid curatives/Embroidery/Waylaid Crates + *Mixology* elixirs — note minor `"diplomacy"` drift in `0/0/idea/8` due to ungrounded Cycle 1D `discovery` request preserving historical prompt verbatim).
- **Concept Group B (Cand 1):** **Gnome Mage** (`Enchanting + Tailoring`, `Expansive Mind` + ring enchants + Wizard Oils + `Polymorph`/First Aid resets + *Cloth Scavenging* crates), **Human Warrior** (`Blacksmithing + Alchemy`, buckles/field repair + *Mixology*/*Philosopher's Stone* + *Intimidating Shout* First Aid curative windows), **Dwarf Hunter** (`Leatherworking + Engineering`, Speed Saddles/kits + non-bomb Engineering tinkers/scopes + `Feign Death`/`Stoneform`/First Aid curatives).

*(All concepts preserve `status: UNVERIFIED`, `authority: NONE / ADVISORY`, `Skyborne` excluded, and explicit provenance `origin_provider: "agy"` / `origin_model: "gemini-4-hydrogen-medium"`.)*
