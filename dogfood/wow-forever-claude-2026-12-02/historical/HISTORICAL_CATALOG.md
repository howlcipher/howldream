# Historical Discovery Catalog: WoW Forever

Generated 2026-12-03T04:06:36Z. Machine-readable source of truth: `historical_catalog.json` (schema `howldream.wow.historical_catalog/v1`).
Use it to deduplicate new ideas by `mechanical_fingerprint.engine_tags`, not by name.

## Counts

- **78 distinct concepts** after merging duplicates: 69 from Hydrogen Mission I and 9 from the in-progress Mission II (snapshot 2026-12-03T03:53:50Z).
- Mission I tiers: 40 full 6-section builds (BUILD-01..40), 6 Cycle 5/6 descendant variants, 23 unexpanded IDEA-fragment concepts.
- 116 merged source references are attached to concepts, 70 of them IDEA-unit references (seeds or duplicates) folded into an existing concept instead of being listed separately.

### Mission I by class and race (all tiers)

| Class | Human | Dwarf | Gnome | Night Elf | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Warrior | 2 | 1 | 1 | 1 | 5 |
| Paladin | 1 | 2 | 0 | 0 | 3 |
| Hunter | 1 | 3 | 0 | 2 | 6 |
| Rogue | 2 | 9 | 9 | 2 | 22 |
| Priest | 1 | 1 | 1 | 3 | 6 |
| Shaman | 0 | 5 | 0 | 0 | 5 |
| Mage | 3 | 0 | 9 | 0 | 12 |
| Warlock | 5 | 0 | 2 | 0 | 7 |
| Druid | 0 | 0 | 0 | 3 | 3 |
| **Total** | 15 | 21 | 22 | 11 | **69** |

### Mission I full builds only

| Class | Human | Dwarf | Gnome | Night Elf | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Warrior | 1 | 1 | 1 | 1 | 4 |
| Paladin | 1 | 1 | 0 | 0 | 2 |
| Hunter | 1 | 1 | 0 | 1 | 3 |
| Rogue | 1 | 4 | 3 | 1 | 9 |
| Priest | 0 | 1 | 1 | 2 | 4 |
| Shaman | 0 | 5 | 0 | 0 | 5 |
| Mage | 2 | 0 | 4 | 0 | 6 |
| Warlock | 4 | 0 | 1 | 0 | 5 |
| Druid | 0 | 0 | 0 | 2 | 2 |
| **Total** | 10 | 13 | 10 | 7 | **40** |

### Mission II (in progress)

| Class | Human | Dwarf | Gnome | Night Elf | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Warrior | 0 | 0 | 0 | 0 | 0 |
| Paladin | 0 | 1 | 0 | 0 | 1 |
| Hunter | 0 | 0 | 0 | 0 | 0 |
| Rogue | 0 | 0 | 0 | 1 | 1 |
| Priest | 0 | 0 | 1 | 2 | 3 |
| Shaman | 0 | 2 | 0 | 0 | 2 |
| Mage | 0 | 0 | 0 | 0 | 0 |
| Warlock | 2 | 0 | 0 | 0 | 2 |
| Druid | 0 | 0 | 0 | 0 | 0 |
| **Total** | 2 | 3 | 1 | 3 | **9** |

## Artifact presence

None of the requested later-stage artifacts exist under `dev/howldream` or `dev/howldream-claude`:

- `WOW_FOREVER_HOWLDREAM_BEYOND_THE_META.md`: absent
- `WOW_FOREVER_HIDDEN_GEMS.md`: absent
- `WOW_FOREVER_BUILD_COMPARISON.md`: absent
- `wow_forever_builds.json`: absent
- `wow_forever_discovery_catalog.json`: absent

## Concepts

One-line engine = `engine_tags`. Tier: B = full build, D = descendant variant, F = fragment.

### Warrior (5)

| ID | T | Race | Name | Split | Engine |
| --- | --- | --- | --- | --- | --- |
| `H1-WAR-001` | B | Gnome | Eureka! Rend-to-Overpower Bleed-Weaver | 31/20/0 | eureka-burst-window, max-resource-pooling, rend-overpower-proc, rage-banking |
| `H1-WAR-002` | B | Night Elf | Shadowmeld Defensive-Stance Peeler | 19/0/32 | combat-stealth-reset, crit-window-racial, stance-dance-peel |
| `H1-WAR-003` | B | Dwarf | Stoneform Weaponmaster Counter-Juggernaut | 26/0/25 | rend-overpower-proc, stance-dance-peel, stoneform-physical-dr, dual-weapon-crusader |
| `H1-WAR-004` | B | Human | Human-Spirit Marathon Spell-Breaker | 21/30/0 | crit-rage-generation, spirit-downtime-elimination, stealth-detection-preempt, rend-overpower-proc |
| `H1-WAR-005` | F | Human | Blacksmithing/Alchemy Self-Sustaining Frontline Bruiser | not specified | curative-reset-loop, field-repair-sustain, mixology-elixir-sustain |

### Paladin (4)

| ID | T | Race | Name | Split | Engine |
| --- | --- | --- | --- | --- | --- |
| `H1-PAL-001` | B | Human | Shieldsworn Spell-Block Non-Consumed-Seal Bastion | 0/35/16 | spell-block-mana-return, non-consumed-seal-uptime, spellpower-tanking |
| `H1-PAL-002` | B | Dwarf | Intellect-Scaled 2H Holy Shock Inquisitor | 21/0/30 | intellect-to-spellpower, 2h-holy-damage-scaling, holy-shock-burst |
| `H1-PAL-003` | F | Dwarf | Blacksmithing/Enchanting Small-Group Skirmish Anchor | not specified | field-repair-sustain, curative-mana-conservation |
| `H2P-PAL-001` | F | Dwarf | Spellpower-Reckoning Holy/Protection Hybrid | 26/25/0 | spellpower-melee-hybrid, holy-shock-burst, extra-swing-procs |

### Hunter (6)

| ID | T | Race | Name | Split | Engine |
| --- | --- | --- | --- | --- | --- |
| `H1-HUN-001` | B | Human | Perception Survival Deadzone Melee-Trap Fencer | 0/16/35 | deadzone-melee-bridge, mongoose-reset-bleed, trap-anchor, stealth-detection-preempt |
| `H1-HUN-002` | B | Dwarf | Summon Hawk Multi-Beast Flock Commander | 35/16/0 | multi-pet-swarm, pet-crit-inheritance, camp-crit-buff |
| `H1-HUN-003` | B | Night Elf | Petless 45-Yard Shadowmeld Sniper | 0/35/16 | petless-damage-bonus, max-range-opener, combat-stealth-reset, crit-window-racial |
| `H1-HUN-004` | F | Dwarf | Stoneform Dual-Trap Siege-Camp Quartermaster | Survival/Beast Mastery (points not specified) | trap-anchor, mongoose-reset-bleed, field-repair-sustain, multi-pet-swarm |
| `H1-HUN-005` | F | Night Elf | Quickness Speed-Saddle Courier & Mid-Combat Shadowmeld Trapper | not specified | mounted-interception, combat-stealth-reset, camp-crit-buff |
| `H1-HUN-006` | F | Dwarf | Leatherworking/Engineering Open-Field Pursuit Controller | not specified | speed-saddle-engagement-control, curative-reset-loop |

### Rogue (23)

| ID | T | Race | Name | Split | Engine |
| --- | --- | --- | --- | --- | --- |
| `H1-ROG-001` | B | Dwarf | Non-Haste-Racial Venom/Shank Poison & Bleed Specialist | 36/3/12 (Assassination/Combat/Subtlety) | shank-venom-poison-window, poison-stone-stacking, bleed-extension, stoneform-dot-reversal |
| `H1-ROG-002` | B | Dwarf | Shinobi Infiltration, Lockpicking & Sabotage Specialist | 11/5/35 | death-mark-burst-window, boot-knife-shank-cp, stealth-infiltration-lockpick, explosive-finisher |
| `H1-ROG-003` | B | Dwarf | Parry/Riposte/Dodge Counter-Duelist | 0/35/16 | parry-riposte-disarm, setup-dodge-cp, evasion-cd-compression, stoneform-physical-dr |
| `H1-ROG-004` | B | Dwarf | Big Game Hunter Dual-Axe Track-Raider & Field Apothecary | 16/35/0 | axe-extra-attack-procs, beast-damage-bonus, mixology-elixir-sustain |
| `H1-ROG-005` | B | Gnome | Expansive Mind + Vigor + Eureka! Energy-Compression Finisher Burst | 37/0/14 | eureka-burst-window, max-resource-pooling, energy-cost-compression, double-finisher-chain |
| `H1-ROG-006` | B | Gnome | Flash of Steel / Shank / Boot Knife Rapid-Attack Mobility Skirmisher | 0/31/20 | shank-cd-energy-battery, boot-knife-shank-cp, root-break-sticking |
| `H1-ROG-007` | B | Gnome | Gadget / Mixed-Weapon Adrenaline Rush Burst Hybrid | 11/40/0 | eureka-burst-window, doubled-energy-regen, mixed-weapon-spec-procs, gadget-burst |
| `H1-ROG-008` | B | Human | Perception + Will to Survive Counter-Infiltrator | 16/0/35 | stealth-detection-preempt, stun-break-racial, death-mark-burst-window, boot-knife-shank-cp |
| `H1-ROG-009` | B | Night Elf | Elune's Light + Combat-Shadowmeld Ambush Reset Loop | 20/0/31 | crit-window-racial, combat-stealth-reset, shank-venom-poison-window, death-mark-burst-window |
| `H1-ROG-010` | D | Dwarf | Dual-Dagger Shank/Venom/Boot Knife Infiltrator (Engineering/Tailoring) | not specified (16/32/48 milestone allocation + 3 flex) | shank-venom-poison-window, boot-knife-shank-cp, explosive-finisher |
| `H1-ROG-011` | D | Dwarf | Poison-Apothecary Speed-Saddle Skirmisher (Alchemy/Leatherworking) | not specified (16/32/48 milestone allocation + 3 flex) | shank-venom-poison-window, speed-saddle-engagement-control, mixology-elixir-sustain |
| `H1-ROG-012` | D | Dwarf | Curative & Chest-Economy Objective Saboteur (First Aid + Find Treasure) | not specified (16/32/48 milestone allocation + 3 flex) | objective-chest-denial, curative-reset-loop, stoneform-dot-reversal |
| `H1-ROG-013` | F | Gnome | Debuff-Architect & CC-Chain Enabler | 24/5/22 | debuff-support-finishers, cc-chain-lockdown, eureka-burst-window |
| `H1-ROG-014` | F | Night Elf | Shadowmeld-Sentry Stealth-vs-Stealth Interceptor | 21/5/25 (unit 0/1/5) | stealth-vs-stealth-detection, objective-guard-sap |
| `H1-ROG-015` | F | Gnome | Escape-Artist Gadget Kiter / Bleed-Poison Skirmisher | not specified | root-break-kiting, cc-chain-lockdown, gadget-cc |
| `H1-ROG-016` | F | Dwarf | Anti-Plate Chokepoint Disruptor | not specified | armor-shred-debuff, chokepoint-hold, parry-riposte-disarm |
| `H1-ROG-017` | F | Gnome | Sticky Anti-Caster Reflector & Interrupt Specialist | not specified | interrupt-lockdown, spell-reflect-gadget, eureka-burst-window |
| `H1-ROG-018` | F | Gnome | Consumable-Fueled Solo Scout & Caravan Raider | Subtlety (points not specified) | curative-reset-loop, speed-saddle-engagement-control, mixology-elixir-sustain |
| `H1-ROG-019` | F | Gnome | Humanoid-Camp Cloth Scavenger / Pick-Pocket Syndicate Financier | 21/0/30 (ext-23); Subtlety/Combat (1D) | cloth-scavenging-economy, pickpocket-economy, stealth-camp-clear |
| `H1-ROG-020` | F | Gnome | Necrotic Apothecary-Thief & Eureka Vial-Saboteur | 21/14/16 | shank-venom-poison-window, poison-stone-stacking, eureka-burst-window, dual-dot-attrition |
| `H1-ROG-021` | F | Dwarf | Thrown-Weapon Kite & Shank-Venom Skirmisher | 16/5/30 | thrown-kite, poison-tag-kite |
| `H1-ROG-022` | F | Human | Human Spirit & Collaborative Camp Marathon Soloer | 16/35/0 | spirit-downtime-elimination, shank-cd-energy-battery, camp-buff-stacking |
| `H2P-ROG-001` | F | Night Elf | Avoidance-Riposte Dungeon Off-Tank / Elite Kiter | 0/30/21 | parry-riposte-disarm, evasion-cd-compression, avoidance-stacking |

### Priest (9)

| ID | T | Race | Name | Split | Engine |
| --- | --- | --- | --- | --- | --- |
| `H1-PRI-001` | B | Gnome | Eureka! Penance/SW:Death Dual-School Burst Saboteur | 31/0/20 | eureka-burst-window, holy-fire-primer-amp, instant-cast-amp, dual-school-burst |
| `H1-PRI-002` | B | Night Elf | Litany Alternating-Heal & Starshards Hybrid Weaver | 21/30/0 | alternating-heal-mana-refund, lockout-school-swap, crit-window-racial |
| `H1-PRI-003` | B | Dwarf | Multi-School Siege Inquisitor | 21/16/14 | lockout-school-swap, holy-fire-primer-amp, stoneform-dot-reversal, pbaoe-melee-weave |
| `H1-PRI-004` | B | Night Elf | Shadowform Speed-Saddle Burst Ambusher | 16/0/35 | crit-window-racial, camp-crit-buff, mounted-interception, shadowform-burst |
| `H1-PRI-005` | F | Night Elf | Stealth-Enabled Cloth-to-Enchant Attrition Caster | Discipline or Shadow (points not specified) | cloth-scavenging-economy, curative-mana-conservation, combat-stealth-reset |
| `H1-PRI-006` | F | Human | Cloth-Scavenging Attrition Caster (Tailoring/Alchemy) | not specified | cloth-scavenging-economy, mixology-elixir-sustain |
| `H2P-PRI-001` | F | Night Elf | Elune Arcane-Light Battle-Mender | 31/20/0 (or 26/25/0) | alternating-heal-mana-refund, holy-fire-primer-amp, crit-window-racial, combat-stealth-reset |
| `H2P-PRI-002` | F | Night Elf | Shadow/Discipline Combat-Meld Dark-Inspiration DoT-Crit Engine | 20/0/31 | shadowform-burst, dot-crit-window, crit-window-racial, party-spirit-aura, combat-stealth-reset |
| `H2P-PRI-003` | F | Gnome | Discipline/Holy Eureka-Litany Alternating Burst Engine | 31/20/0 | eureka-burst-window, alternating-heal-mana-refund, holy-fire-primer-amp |

### Shaman (7)

| ID | T | Race | Name | Split | Engine |
| --- | --- | --- | --- | --- | --- |
| `H1-SHA-001` | B | Dwarf | Elemental-Enhancement Totem-Projection Spell-Blade | 21/30/0 | spell-crit-to-melee-tempo, maelstrom-instant-cast, totem-projection-relocation, dual-imbue-oil-stacking |
| `H1-SHA-002` | B | Dwarf | Rockbiter Shield Off-Tank / Combat Medic | 0/32/19 | rockbiter-shield-threat, mana-on-hit-shield, maelstrom-instant-cast, stoneform-physical-dr |
| `H1-SHA-003` | B | Dwarf | Elemental-Restoration Totem-Projection Tempo Kiter | 31/0/20 | ranged-lightning-kite, totem-projection-relocation, curative-reset-loop, mixology-elixir-sustain |
| `H1-SHA-004` | B | Dwarf | Restoration Frontline Totem-Relay & Oil Tactician | 11/9/31 | totem-projection-ally-defense, healer-melee-threat-oil, earth-shield-anchor |
| `H1-SHA-005` | B | Dwarf | Totemic Trap-Lure Quartermaster | 16/19/16 | totem-projection-trap-lure, gadget-pseudo-trap, snare-into-totem |
| `H2P-SHA-001` | F | Dwarf | Stone-Shielded Maelstrom Bruiser | 0/31/20 | maelstrom-instant-cast, spell-crit-mana-shield, spell-crit-to-melee-tempo, rockbiter-shield-threat |
| `H2P-SHA-002` | F | Dwarf | Elemental/Restoration Water-Shield Crit-Battery Totem-Kiter | 31/0/20 | spell-crit-mana-shield, ranged-lightning-kite, totem-projection-relocation |

### Mage (12)

| ID | T | Race | Name | Split | Engine |
| --- | --- | --- | --- | --- | --- |
| `H1-MAG-001` | B | Gnome | Comprehension Weapon-Imbue Frost Battlemage | 16/0/35 | comprehension-imbue-blade, frozen-target-melee-bonus, eureka-burst-window, shatter-combo |
| `H1-MAG-002` | B | Gnome | Wand + Staff-Imbue Five-Second-Rule Tempo Controller | 21/0/30 | wand-five-second-rule, staff-imbue-wand-haste, zero-drink-regen |
| `H1-MAG-003` | B | Gnome | Mana-Shield Gadgeteer Fire Duelist | 18/33/0 | mana-shield-effective-hp, crit-mana-refund, melee-hit-fireblast-reset, gadget-cc |
| `H1-MAG-004` | B | Gnome | Tri-School Frostfire Crit Architect | 16/19/16 | dual-school-spell-proc-fishing, crit-mana-refund, pyroblast-cast-acceleration |
| `H1-MAG-005` | B | Human | Human-Spirit Wand & Frostfire Sustainer | 16/21/14 | spirit-regen-battery, wand-five-second-rule, stun-break-racial |
| `H1-MAG-006` | B | Human | Perception Ambush-Breaker Frost/Fire Archivist | 0/21/30 | stealth-detection-preempt, stun-break-racial, melee-hit-fireblast-reset, shatter-combo |
| `H1-MAG-007` | D | Gnome | Comprehension-Failure Decoy Solo Survivor (Tailoring/Leatherworking) | 32/19 or 16/35 Frost-Arcane (unit 0/1/1) | self-polymorph-bait, frozen-target-melee-bonus, eureka-burst-window |
| `H1-MAG-008` | D | Gnome | Engineering Gadget-Decoy Wand Battle-Scout | not specified | decoy-target-split, wand-five-second-rule, eureka-burst-window |
| `H1-MAG-009` | D | Gnome | Enchanting Ring/Oil Liminal Courier Group Rescuer | not specified (Arcane 16-pt + Frost 32-pt milestones) | group-teleport-rescue, frost-nova-peel |
| `H1-MAG-010` | F | Gnome | Wit's Edge Arcane-Explosion Melee Bruiser | not specified | melee-hit-clearcasting, pbaoe-melee-weave, comprehension-imbue-blade |
| `H1-MAG-011` | F | Human | Three-Corners Waylaid Quartermaster & Mixology Scholar | not specified | reputation-crate-economy, camp-buff-stacking |
| `H1-MAG-012` | F | Gnome | Enchanting/Tailoring Burst Skirmisher & Dungeon-Cleave Supplier | not specified | curative-reset-loop, ring-oil-stat-stacking |

### Warlock (9)

| ID | T | Race | Name | Split | Engine |
| --- | --- | --- | --- | --- | --- |
| `H1-WLK-001` | B | Human | Bane/Curse Dual-Slot Spirit-Tap Wrack Controller | 35/16/0 | bane-curse-dual-slot, life-tap-spirit-loop, dot-tick-acceleration, pet-mana-battery |
| `H1-WLK-002` | B | Human | Demonic Pact Soul-Link Dual-Buff Summoner | 0/35/16 | sacrifice-buff-plus-pet, damage-split-to-pet, spell-damage-heals-pet, execute-soul-fire |
| `H1-WLK-003` | B | Human | Shadow and Flame Cross-School Havoc Duelist | 0/16/35 | cross-school-alternation-buff, secondary-target-replication, bane-curse-dual-slot |
| `H1-WLK-004` | B | Human | Mounted Dismount-Snare Pet-Battery Outrider | 16/24/11 | mounted-interception, bane-curse-dual-slot, damage-split-to-pet, spell-damage-heals-pet |
| `H1-WLK-005` | B | Gnome | Eureka! Decimation Non-Periodic Execute Saboteur | 0/26/25 | eureka-burst-window, execute-soul-fire, secondary-target-replication, root-break-sticking |
| `H1-WLK-006` | F | Human | Collaborative-Camp Logistics & Fishing-Fueled Drain Tank | Affliction/Demonology (points not specified) | life-tap-spirit-loop, drain-tank-farming, camp-buff-stacking |
| `H1-WLK-007` | F | Gnome | Fel-Iron Field Engineer & Soul-Link Decimation Bruiser | Demonology/Destruction (points not specified) | damage-split-to-pet, sacrifice-buff-plus-pet, field-repair-sustain, eureka-burst-window |
| `H2P-WLK-001` | F | Human | Dual-Demon Pact Weaver | 0/31/20 | sacrifice-buff-plus-pet, cross-school-alternation-buff, secondary-target-replication, pet-mana-battery |
| `H2P-WLK-002` | F | Human | Affliction/Destruction Bane-Wrack Cross-Burn Siphoner | 35/0/16 | bane-curse-dual-slot, dot-count-drain-scaling, dot-tick-acceleration, life-tap-spirit-loop |

### Druid (3)

| ID | T | Race | Name | Split | Engine |
| --- | --- | --- | --- | --- | --- |
| `H1-DRU-001` | B | Night Elf | In-Form Eclipse + Shifting Power Tri-Hybrid | 25/26/0 | mana-to-energy-in-form, in-form-consumables, weapon-proc-in-form, caster-feral-weave |
| `H1-DRU-002` | B | Night Elf | Bloom HoT-Burst Mounted Escort & Proc Bear | 0/20/31 | hot-expiry-burst, mounted-interception, weapon-proc-in-form |
| `H1-DRU-003` | F | Night Elf | Alchemy/Leatherworking Mobile Outrider | not specified | combat-stealth-reset, curative-reset-loop, speed-saddle-engagement-control |

## Data-quality problems in the historical artifacts (dogfooding evidence)

1. **Compendium header and build index disagree with build bodies.** The `51 pts:` header split differs from the body split for BUILD-01..08 (and BUILD-09 and 18 match only the header's alternate). The header `Primary Professions` differs from the body for 13 builds: 01, 03, 04, 05, 06, 08, 09, 10, 12, 13, 14, 15, 19. `WOW_FOREVER_BUILD_INDEX.md` copies the wrong header values. The `external/*.md` sources match the bodies, and `mage_builds.md` confirms only one mage uses Engineering, so the bodies are canonical. The catalog uses the bodies.
2. **Talents a build cannot reach, per Mission II's grounding v2.** BUILD-16 (21/30/0) relies on Water Shield, which v2 places at Restoration Tier 3 (10 points); the build has 0 Restoration points. BUILD-09 (20 Assassination) takes Venom, a 20-point-tier talent; the build flags this itself.
3. **Grounding errors carried into builds.** Mission I grounding called Maelstrom Weapon 'instant zero-mana Lightning Bolt / Chain Heal'. v2 says it reduces Lightning Bolt cast time and mana by 20% per stack (Tier 6, 25 points). Builds 16 and 17 and the Cycle 1C seeds depend on the Chain Heal discharge. Mission I also summarized Demonic Pact as '~30% amplification', which v2 calls inaccurate; BUILD-29's uncertainty note cites it. v2 describes Eclipse as +Wrath crit, not the alternating-cast mechanic BUILD-26 uses.
4. **Classic-era drift in native units.** Removed racials and talents appear in native units: Dwarf gun bonus, Night Elf Nature Resistance, Gnome Arcane Resistance, Human weapon skill and 'diplomacy', and Mace Specialization stuns. The 'Mace Specialization stun-locks' (post-improvement run 022822, unit 0/1/2) and 'diplomacy' (022929, unit 0/0/8) cases come **after** the engine fixes.
5. **Duplication.** Cycle 1A produced the Dwarf 'Shinobi Poison-Saboteur' three times and the Riposte duelist three times. Cycle 1B and 1C repeated nearly every archetype across candidates 0 and 1. Cycle 5/6 candidate 0/1 restates candidate 0/0 facet by facet. ext-1..5 and ext-7..12 restate full builds, and ext-14 and ext-22 restate BUILD-11 and BUILD-03.
6. **Mission II repeats Mission I.** 6 of 9 in-progress concepts are near-duplicates or recombinations of Mission I engines (H2P-ROG-001≈H1-ROG-003, H2P-WLK-002≈H1-WLK-001 with the same professions, H2P-SHA-002≈H1-SHA-003, H2P-PRI-001≈H1-PRI-002, H2P-SHA-001≈H1-SHA-002, H2P-PRI-002≈H1-PRI-004). No historical dedup was applied. Run 033318 also repeats its own 0/0 archetypes in 0/2 and fired `DISCOVERY_ANCHORING_HIGH`.
7. **Provenance gaps.** The 40 full builds have no per-build run manifest; only the external IDEA bundle records `google-antigravity/gemini-4-hydrogen`, so most builds carry `generating_provider_model: unknown`. Mission II manifests record `provider.model=gemini-4-hydrogen-medium` but `participation.origin_model='unknown'`. The compendium cites the provider loosely as `agy / gemini-4-hydrogen`, while the run manifests say xhigh, high or medium.
8. **Labeling and formatting errors.** In the external cluster, ext-1/ext-2 are labeled `cross_pollination_part2` but live in part1, and ext-7 is labeled `hybrid_part2` but lives in hybrid_part1. `IDEA: IDEA:` prefixes are doubled (OBS-20). DREAM_FRAGMENTS repeats its section 1 heading. hybrid_part2 announces 'Five' fragments but lists six. The Cycle 1D heading names the wake run `213002`, but the units carry the dream run id `212803`.
9. **Per-aspect IDEA lines.** Cycle 1D, Cycle 5/6 and Mission II split one concept into 3-6 IDEA lines (identity, loop, leveling, professions). Clustering then groups by labels such as 'Concept 1' or 'Variant 2' instead of mechanics (OBS-18).

## Coverage gaps (Mission I + II)

- Thin classes: Paladin (2 full builds, Human/Dwarf only), Druid (2), Hunter (3, plus 3 fragments). Rogue is over-represented (22 Mission I concepts).
- Thin race/class cells: Gnome Warlock (1 full build), Dwarf Priest (1), Human Hunter (1), Dwarf Hunter (1). No Night Elf Mage, Human Shaman and so on: those combinations are not legal in the source scope.
- Mechanics never used as a core engine: Arcane Blast intellect stacking, Judgement of Command melee procs, Exorcism crit scaling, Oath of Light, Druid Overgrowth multi-root, Dreamstate Innervate return, Berserk fear immunity, Warrior Iron Will, Riptide, Divine Aegis/Soul Warding absorption, Mana Burn attrition, Beast Mastery melee-weave and pet-type engines, deep Arcane Mage. Mission II grounding v2 section 3 lists several of these as community blind spots.
- Environments: almost everything targets world PvP. Dedicated 5-man roles beyond off-peeling, exploration-first loops and pure economy builds are fragments only.

## Explored engines per class

Mechanical summaries without build names, for directed-novelty prompts. Full text is in `historical_catalog.json` under `explored_engines`.

**Rogue.** Off-hand Shank energy refunds have been used as an energy battery and as the trigger for a short poison-amplification window, sometimes with combo-point riders and cooldown reduction from Combat. Poison and sharpening-stone stacking with extended bleeds, and burst stored then detonated in a 6s damage window, are both well covered. Avoidance-to-offense loops (parry into disarm counterstrike, dodge into bonus combo point, shortened evasion) are covered repeatedly, including as a non-tank dungeon peeler, and Mission II re-proposed this engine. Gnome resource pooling (larger max energy dumped inside the 8s cost/damage racial window), doubled-regen cleave bursts with mixed weapon-type procs, and root-break sticking or kiting with CC chains and gadgets are explored. Stealth-economy angles (chest/node denial, pickpocket plus cloth scavenging, curative resets) exist only as fragments. Racial stealth plays (crit-window ambush with in-combat stealth reset, stealth detection plus stun-break anti-infiltration) are covered. Thrown-weapon kiting, armor-shred debuff support and interrupt lockdown exist only as one-line fragments.

**Mage.** Comprehension weapon imbues are the dominant engine: imbued blades bonus-damaging frozen targets for melee-range spellblade play, melee-hit Fire Blast resets, and staff imbues that speed up wands so five-second-rule regen fills mana without drinking. Mana-as-health via a cheapened Mana Shield on a larger mana pool, crit-refund fire burst and dual-school Frostfire proc fishing are covered. Self-polymorph baiting, decoy target splitting and group-teleport rescue appear only as descendant variants. Arcane Blast intellect stacking, deep Arcane capstones, AoE-centric play and Clearcasting on melee hit exist at most as fragments; mages built around Spirit regen and anti-ambush racials are covered once each.

**Shaman.** Every Shaman concept relocates 5-minute totems with Projection and refunds them with Recall. Spell crits feeding melee tempo, Maelstrom-stack instant casts, and two 60-minute imbues stacked with oils or stones are the recurring hybrid core. Shield-and-1H Rockbiter off-peeling with mana-on-hit and instant emergency heals, ranged lightning kiting with totems flung behind, a deep-Restoration frontline healer projecting defensive totems onto allies, and totem-plus-gadget remote trap-lures are all covered. Mission II re-proposed the shield bruiser and the Elemental/Restoration kiter. Water Shield's mana-on-spell-crit battery appears only in Mission II. Pure Restoration, Riptide and 2H Enhancement are not explored (deliberately, as conventional).

**Warrior.** Rend-to-Overpower proc pressure with flexible weapon-type mastery and stance swapping is shared by most Warrior concepts, paired with Defensive Stance threat, Thunder Clap and shield peeling or with Fury rage banking and Flurry. Burst windows pairing a larger rage pool with the gnome cost/damage racial, crit-rage generation from crit racials (temporary crit window or +1% crit), and in-combat stealth drop for peel or aggro resets are covered. Downtime elimination through Spirit, self-heals and potion amplification is covered once. Iron Will stun reduction, Gore Drinker or Raging Blows as a core engine, and a profession-defined (non-sustain) warrior remain thin.

**Paladin.** Explored engines: spell blocking with a shield that returns mana and charges counterstrikes, continuous Seal uptime because Judgement no longer consumes Seals, and spell-power tanking. Intellect converted to spell power on a two-hander, with all Holy damage amplified while wielding a 2H, feeding a short-cooldown Holy Shock striker. Mission II adds a Holy/Protection hybrid with Reckoning extra swings. Judgement of Command melee-proc triggers, single-target blessing interactions, Exorcism crit scaling and Gnome or Night Elf alternatives (not legal races) are unexplored.

**Priest.** Holy Fire priming a Smite/Penance damage amplifier, instant-cast amplification of Shadow Word: Death, and gnome cost/damage windows around Penance are covered more than once, including a three-school anti-lockout caster. Litany-style mana refunds from alternating heals combined with an Arcane racial channel when Holy is locked out is covered, and Mission II re-proposed it twice. Shadowform crit-window ambushes with mounted interception and in-combat stealth resets are covered. Party Spirit auras from Shadow channels, shield/aegis absorption engines, mana-burn attrition and profession-economy priests exist only as fragments or in Mission II.

**Druid.** Explored engines: converting mana to energy without leaving form, consumables and weapon procs working while shifted, and caster-to-feral weaving without powershifting. HoTs that burst on expiry, pre-placed on escorts with mounted interception speed stacking, combined with a proc-weapon bear for peels; a mounted alchemy outrider exists as a fragment. Root-spreading control, Innervate-return loops, fear-immunity berserk play and pure Balance or Bear engines are unexplored.

**Warlock.** Separate Bane and Curse slots, so a damage Bane coexists with a utility Curse, are used in most Warlock concepts, often with channeled DoT-tick acceleration and Spirit-scaled Life Tap draining a pet battery. Mission II re-proposed this nearly verbatim. Retaining a sacrifice buff while a different combat pet is active, damage splitting to the pet, spell damage healing the pet, and execute-range fast shard nukes are covered. So is cross-school alternation, where each school buffs the other, with damage replicated onto a secondary target. Gnome non-periodic execute bursts and mounted dismount-snare interception are covered once each. DoT-count drain scaling appears only in Mission II, and drain-tank camp farming only as a fragment.

**Hunter.** Survival deadzone melee is covered: a speed burst bridging the minimum-range gap into a bleed-applying strike with proc resets, anchored by traps and stealth detection. Multi-pet swarms (extra summoned birds alongside a primary pet that inherits full hunter crit) and petless max-range sniping with in-combat stealth as a second feign are covered. Trap-camp siege support, mounted courier interception and saddle/gadget pursuit exist only as fragments. Marksmanship without Lone Wolf, Beast Mastery melee-weave and pet-type-specific engines are unexplored.
