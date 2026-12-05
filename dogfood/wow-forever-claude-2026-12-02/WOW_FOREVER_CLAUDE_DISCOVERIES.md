# WoW Forever: Claude Opus Discoveries

Generated from `wow_forever_builds.json` by `scripts/build_reports.py`. Do not edit by hand.

These are creative, speculative build concepts. Structural checks (talent totals, tiers,
legality) are not combat validation. Epistemic labels used in the text: **[Documented]**,
**[Interpretation]**, **[Speculative]**, **[Unknown]**, **[Structural]**, **[Community]**.

## Shared reference (applies to every build; not repeated per build)

- Scope: WoW Forever US PvP realm, Alliance (Human, Dwarf, Gnome, Night Elf), level 60, 51 talent points, two primary professions plus all secondary skills; Skyborne excluded.
- Talent rows: 7 per tree; row N needs 5*(N-1) points spent in earlier rows of that tree; a prerequisite must be at full rank. Every allocation here passed scripts/talent_check.py against talentsforever.com client 1.60.1 data cross-checked with timesaver.gg (2026-12-02). This is structural legality only, not combat validation. Only the level-60 allocation is checked; leveling milestones are guidance and are NOT structurally verified (some order talents faster than the per-tree row gates allow while leveling).
- [Documented] Stamina gives 15 HP per point above 20; food, bandage, potion healing and drink mana are increased by 25% (Mission II grounding). Applies to every build.
- [Documented] Collaborative camping: professions add campfire upgrades (mutually exclusive with class buffs). Treated as a shared convenience, not a build distinction.
- [Documented] Racial summaries: Human Will to Survive, Perception, Ruthless +1% crit, The Human Spirit +10% Spirit; Dwarf Stoneform, Find Treasure, Artisan's Precision +1% hit, Big Game Hunter +5% vs beasts; Gnome Escape Artist, Eureka!, Expansive Mind +5% resource, Engineering Specialization; Night Elf Elune's Light +10% crit 15s, combat Shadowmeld, Quickness +1% dodge +2% speed, Wisp Spirit.
- Removed or nonexistent (do not build on them): Dark Pact, Curse of Shadow, Binding Heal, Earth Shield, Totemic Projection (now Totemic Call, which pulls totems to you), Shaman dual wield (no evidence). Maelstrom Weapon affects Lightning Bolt only.
- Epistemic labels: [Documented], [Interpretation], [Speculative], [Unknown], [Structural], [Community]. Ratings are reasoned forecasts, never measurements; no DPS, damage or win-rate numbers are claimed anywhere.

## Index

| ID | Name | Race/Class | Novelty | Talents |
| --- | --- | --- | --- | --- |
| [C1-WLK-001](#c1-wlk-001-waylight-shepherd) | Waylight Shepherd | Human Warlock | genuine_new_discovery | 19/32/0 |
| [C1-WLK-002](#c1-wlk-002-harvest-tempo) | Harvest Tempo | Human Warlock | genuine_new_discovery | 32/0/19 |
| [C1-WLK-003](#c1-wlk-003-cinder-bastion) | Cinder Bastion | Human Warlock | meaningful_variant | 0/30/21 |
| [C1-WLK-004](#c1-wlk-004-ember-turnstile) | Ember Turnstile | Human Warlock | meaningful_variant | 0/21/30 |
| [C1-WLK-005](#c1-wlk-005-pact-quartermaster) | Pact Quartermaster | Human Warlock | substantial_evolution | 20/31/0 |
| [C1-WLK-006](#c1-wlk-006-tap-mill) | Tap Mill | Human Warlock | meaningful_variant | 29/11/11 |
| [C1-PRI-001](#c1-pri-001-soulclock-lantern) | Soulclock Lantern | Night Elf Priest | genuine_new_discovery | 31/20/0 |
| [C1-PRI-002](#c1-pri-002-mending-detonator) | Mending Detonator | Night Elf Priest | genuine_new_discovery | 20/31/0 |
| [C1-PRI-003](#c1-pri-003-moonwake-sexton) | Moonwake Sexton | Night Elf Priest | substantial_evolution | 0/29/22 |
| [C1-PRI-004](#c1-pri-004-counterspy-relay) | Counterspy Relay | Night Elf Priest | genuine_new_discovery | 21/0/30 |
| [C1-PRI-005](#c1-pri-005-mooncourier) | Mooncourier | Night Elf Priest | genuine_new_discovery | 30/21/0 |
| [C1-PRI-006](#c1-pri-006-ossuary-ledger) | Ossuary Ledger | Night Elf Priest | meaningful_variant | 20/31/0 |
| [C1-SHA-001](#c1-sha-001-reel-line-kiln) | Reel-Line Kiln | Dwarf Shaman | substantial_evolution | 22/9/20 |
| [C1-SHA-002](#c1-sha-002-ember-shepherd) | Ember Shepherd | Dwarf Shaman | genuine_new_discovery | 20/0/31 |
| [C1-SHA-003](#c1-sha-003-parry-current-auditor) | Parry-Current Auditor | Dwarf Shaman | genuine_new_discovery | 20/25/6 |
| [C1-SHA-004](#c1-sha-004-unflinching-thunderwell) | Unflinching Thunderwell | Dwarf Shaman | substantial_evolution | 21/15/15 |
| [C1-SHA-005](#c1-sha-005-single-ledger-field-medic) | Single-Ledger Field Medic | Dwarf Shaman | substantial_evolution | 0/25/26 |
| [C1-SHA-006](#c1-sha-006-ankh-courier) | Ankh Courier | Dwarf Shaman | genuine_new_discovery | 0/20/31 |
| [C1-SHA-007](#c1-sha-007-totem-caravan-warden) | Totem Caravan Warden | Dwarf Shaman | meaningful_variant | 0/16/35 |
| [C1-ROG-001](#c1-rog-001-ghoststep-counter-ambusher) | Ghoststep Counter-Ambusher | Dwarf Rogue | substantial_evolution | 13/17/21 |
| [C1-ROG-002](#c1-rog-002-twin-sap-pull-architect) | Twin-Sap Pull Architect | Gnome Rogue | meaningful_variant | 13/15/23 |
| [C1-MAG-001](#c1-mag-001-spell-sink-warden) | Spell-Sink Warden | Gnome Mage | substantial_evolution | 31/0/20 |
| [C1-MAG-002](#c1-mag-002-rime-detonator) | Rime Detonator | Gnome Mage | genuine_new_discovery | 17/0/34 |
| [C1-MAG-003](#c1-mag-003-reservoir-capacitor) | Reservoir Capacitor | Gnome Mage | genuine_new_discovery | 31/10/10 |
| [C1-DRU-901](#c1-dru-901-furor-battery-warden) | Furor Battery Warden | Night Elf Druid | substantial_evolution | 5/22/24 |
| [C1-PAL-901](#c1-pal-901-verdict-lock-arbiter) | Verdict Lock Arbiter | Dwarf Paladin | genuine_new_discovery | 11/16/24 |

### C1-WLK-001: Waylight Shepherd

**Human Warlock** · third-party bodyguard: routed threat and health relay · Novelty: `genuine_new_discovery` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A/C) + Claude Opus synthesis agent

- **Environments:** solo questing, five-player dungeons, world PvP, battlegrounds
- **Primary objective:** Keep a third party (escort NPC, healer, low-level friend, flag carrier) untouched by routing enemies onto a Voidwalker with Demonic Brand and feeding that Voidwalker the warlock's own health.
- **Related historical builds:** H1-WLK-002, H1-WLK-004, CA-WLK-SOULLINK-BULWARK — Every historical Voidwalker build protects the warlock (Soul Link, Demonic Energies); this one protects someone else with an active threat router and a one-way health pipe.

#### Why Claude chose it

Four Phase C ideas (Waylight Shepherd, Lantern Bearer, Funnel Relay Warden, Brand Warden) converged on the same question: what if the warlock's pet protects someone other than the warlock? Waylight Shepherd is the strongest form because it joins the two documented halves: Demonic Brand turns Searing Pain into a 'go there' command with 50% less warlock threat and six high-threat Shadow hits from the pet [Documented; Voidwalker melee being Shadow is Interpretation], and Improved Health Funnel removes Funnel's threat and its demon-health gate [Documented]. Human Perception finds stealthed ambushers on escort routes and Will to Survive breaks the stun that would otherwise free an attacker to reach the ally. It challenges the assumption that warlock defensive play is self-defensive and that Searing Pain is a threat liability.

#### Talent architecture

- **Split:** 19 Affliction / 32 Demonology / 0 Destruction (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Suppression | Affliction | 5/5 | required | keeps the warlock's own threat under the Voidwalker's so the protected ally stays the pet's job |
| Improved Corruption | Affliction | 2/5 | filler | row-2 gate; shorter Corruption cast |
| Grim Reach | Affliction | 2/2 | supporting | Affliction range so the warlock stands back from the fight it is routing |
| Improved Drains | Affliction | 3/3 | required | Drain Life is the intake half of the health relay |
| Fel Concentration | Affliction | 3/3 | required | keeps Drain Life channelling while adds swing at the warlock |
| Amplify Curse | Affliction | 1/1 | required | prereq for Curse of Exhaustion; also a larger Curse of Weakness on an elite hitting the escort |
| Improved Bane of Agony | Affliction | 2/2 | filler | row-4 gate; Bane slot stays independent of the utility Curse |
| Curse of Exhaustion | Affliction | 1/1 | required | slows the runner heading for the protected ally |
| Improved Health Funnel | Demonology | 2/2 | required | zero-threat, cheaper Funnel usable regardless of the demon's health: the outflow half of the relay |
| Demonic Embrace | Demonology | 5/5 | required | larger health pool to spend through Funnel |
| Unholy Power | Demonology | 3/5 | filler | row gates; Voidwalker melee damage |
| Improved Voidwalker | Demonology | 3/3 | required | Torment, Suffering and Consume Shadows +30%: the pet is the bodyguard |
| Fel Vitality | Demonology | 3/3 | supporting | bigger Voidwalker buffer and warlock mana pool |
| Demonic Aegis | Demonology | 2/2 | supporting | stronger Demon Armor/Skin for the warlock who is spending its own health |
| Master Summoner | Demonology | 2/2 | supporting | fast resummon if the bodyguard dies mid-escort; prereq for Fel Domination |
| Fel Domination | Demonology | 1/1 | supporting | emergency instant-ish Voidwalker resummon |
| Demonic Brand | Demonology | 3/3 | required | Searing Pain becomes a low-threat tag that arms six high-threat pet attacks on the tagged enemy |
| Demonic Knowledge | Demonology | 3/3 | supporting | spell damage for warlock and pet while the Voidwalker is out |
| Master Demonologist | Demonology | 5/5 | supporting | Voidwalker: both warlock and demon take 10% less physical damage |

**Optional substitutions:** Improved Bane of Agony 2 -> Improved Corruption +2 (pure gate points either way); Unholy Power 3 -> Improved Imp 3 if the group already has a tank and you run Imp Fire Shield on the healer instead

**Leveling milestones:**

- Level 10: Voidwalker available; Suppression and Demonic Embrace first
- Level 20: Improved Health Funnel online: zero-threat Funnel becomes a routine tool rather than a panic button
- Level 30: Curse of Exhaustion and Fel Domination: escorts become manageable
- Level 39: Demonic Brand 3/3: Searing Pain tag-and-route loop turns on
- Level 60: Master Demonologist 5/5 completes the physical mitigation shared by warlock and Voidwalker

#### Defining mechanical engine

- **Loop:** Voidwalker holds the pack with Torment. When an enemy breaks toward the protected ally, Searing Pain it (Brand: half threat for you, six high-threat pet hits on it), Amplify Curse + Curse of Exhaustion if it is a runner, Bane of Agony on the main target. Between routes, channel Drain Life (Fel Concentration holds it) on whatever is hitting the ally, then pour that health into the Voidwalker with Improved Health Funnel, which generates no threat.
- **Resource engine:** Health is the transfer currency: Drain Life brings it in, Health Funnel sends it to the bodyguard, Life Tap spends any surplus as mana. Threat is the second currency, directed by Searing Pain casts.
- **How the pieces reinforce each other:** Suppression and Improved Health Funnel keep the warlock off the threat table, so the only threat it creates is the Brand it chooses to place. Master Demonologist (Voidwalker) reduces physical damage for both bodies, making the relay cheaper. Perception and Will to Survive are both aimed at the third party's safety rather than the warlock's.
- **What interrupts it:** Fel Concentration does not list Health Funnel, so Funnel can be interrupted by hits [Documented by omission]. Brand needs a Searing Pain cast per route, so many loose enemies at once exceed it. Whether escort NPCs use a normal threat table is [Unknown].

#### Potential advantage

Escort quests and healer protection usually fail because enemies ignore the warlock's pet and target the fragile NPC; a cast-on-demand threat transfer plus a threat-free pet heal answers exactly that. In a dungeon it lets a warlock cover a weak healer from loose adds without pulling them onto itself.

#### Trade-offs

Personal damage is modest (no Destruction, no Affliction capstone). Solo kill speed on single targets is below a conventional Affliction or Sacrifice build. Interesting and useful in its niche; ordinary in open-world grinding.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Moderate potential | Voidwalker-tank leveling is solid; damage is middling |
| solo elites | Moderate potential | Voidwalker + Funnel relay can outlast elites, but no strong finisher |
| sustained grinding | Moderate potential | health relay limits downtime; slow kills |
| dungeons | Strong potential | healer guard and loose-add routing is the design target |
| healing | Limited potential | heals only the pet; protects the healer rather than healing |
| tanking | Moderate potential | the Voidwalker off-tanks; the warlock routes threat |
| world pvp | Situational potential | protecting a gatherer or low-level friend; players are not bound by threat, so Brand matters less |
| battlegrounds | Situational potential | flag-carrier escort via Exhaustion and peels; threat routing does not apply to players |
| exploration | Moderate potential | durable and self-sufficient but not fast |
| resource efficiency | Strong potential | health moves where it is needed instead of being drunk back |
| survivability | Strong potential | Suppression keeps the warlock out of harm; double physical mitigation |
| equipment accessibility | Exceptional potential | Stamina cloth and any staff |

**Confidence:** documented mechanics: high: Brand, Improved Health Funnel, Master Demonologist and Suppression text are verified; structural feasibility: high: allocation passes; no removed talents; speculative interactions: medium: Voidwalker Brand damage being Shadow, and escort NPC threat behaviour.

#### Professions

- **Tailoring** (`profession_exclusive`): Cloth Scavenging (tailor-only passive) on humanoid escort ambushers; Cloak Embroidery for Stamina [Unknown whether usable by non-tailors]
- **Enchanting** (`crafting_convenience`): Stamina ring enchants and disenchanting the cloth gear Scavenging turns up [Unknown whether Forever ring enchants are enchanter-only]
- **First Aid** (`crafting_convenience`): curatives that clear poison, bleed and disease, usable on the protected ally

#### Equipment

- **Weapons:** Stamina staff; wand
- **Stats:** Stamina > spell damage > Intellect
- **Essential:** none
- **Consumables:** Healthstones for the ally, bandages
- **Affordable path:** quest and vendor cloth
- **Aspirational:** dungeon Stamina/spell damage cloth

#### Community blind spot

- **Conventional priority:** Voidwalker as a personal tank, or Soul Link sharing damage with the warlock
- **This build prioritizes:** the pet guards a third party and threat is moved on purpose with Searing Pain
- **Where it may win:** escort quests, weak or undergeared dungeon healers, levelling a friend
- **Where the conventional build stays better:** plain grinding and any situation where speed of kill matters
- **Similar ideas known:** Historical Voidwalker builds (H1-WLK-002, H1-WLK-004) and Phase A Bulwark Covenant, all self-protective
- **Why it may be overlooked:** Demonic Brand reads like a damage talent and Health Funnel like an emergency heal; their threat clauses are easy to skip

#### Novelty assessment

No Soul Link, Demonic Sacrifice, Demonic Energies or Dark Pact. Threat is moved deliberately by Searing Pain tags (Demonic Brand) instead of being absorbed passively, and health flows enemy -> warlock (Drain Life) -> Voidwalker (Improved Health Funnel) by choice rather than by a damage-split aura.

#### Personal recommendation

Worth playing from level 39 (Brand) for anyone who groups with a healer friend or enjoys escort chains. Pair it through dual spec with a damage build.

#### Open questions

- Does the Voidwalker's melee count as Shadow damage for Demonic Brand's high-threat clause?
- Does excess Health Funnel at full demon health do anything, or is it wasted?
- Do escort NPCs in Forever hold normal threat tables?

### C1-WLK-002: Harvest Tempo

**Human Warlock** · kill-timed mana engine, cross-tree crit multiplier · Novelty: `genuine_new_discovery` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A/C) + Claude Opus synthesis agent

- **Environments:** solo questing, solo elites, sustained grinding, exploration
- **Primary objective:** Fund every pull with the Soul Harvest regeneration window earned by ending the previous kill inside Drain Soul, instead of Life Tap or drinking.
- **Related historical builds:** H2P-WLK-002, H1-WLK-001, H1-WLK-006, CA-WLK-DRAIN-TAP-SUSTAIN — Every historical warlock mana engine is Life Tap (Spirit, Dark Pact, pet battery); this one takes no Improved Life Tap and makes mana a reward for kill timing.

#### Why Claude chose it

Soul Harvest is a rare talent that converts a skill event (dying under your Drain Soul) into a resource: doubled mana regeneration plus casting regeneration for 10 sec [Documented]. The Human Spirit's +10% Spirit [Documented grounding] then matters during the window, if Spirit drives the regeneration it unlocks [Interpretation]. Fracture Ledger and Critline Mortgage added the second half: Pandemic and Ruin are both crit-damage multipliers, so one crit pool (Malevolence, Ruthless, Improved Shadow Bolt) pays in both trees. It challenges the assumption that Life Tap is the warlock's only real mana engine.

#### Talent architecture

- **Split:** 32 Affliction / 0 Demonology / 19 Destruction (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Suppression | Affliction | 5/5 | supporting | hit for solo elites |
| Improved Corruption | Affliction | 5/5 | required | instant Corruption opener |
| Soul Harvest | Affliction | 2/2 | required | Drain Soul kills double regen for 10 sec and let regen continue while casting: the mana engine |
| Improved Drains | Affliction | 3/3 | required | stronger Drain Soul finish and Drain Life |
| Fel Concentration | Affliction | 3/3 | required | Drain Soul finishing channel survives hits |
| Pandemic | Affliction | 3/3 | required | doubles crit damage bonus of Corruption, Drain Soul, Drain Life, Siphon Life |
| Malevolence | Affliction | 5/5 | required | Shadow crit chance feeding both Pandemic and Ruin |
| Siphon Life | Affliction | 1/1 | supporting | health trickle in place of a Life Tap-Drain loop |
| Shadow Mastery | Affliction | 5/5 | supporting | Shadow damage |
| Improved Shadow Bolt | Destruction | 5/5 | required | Shadow Bolt crits make the target take more Shadow damage for 12 sec |
| Bane | Destruction | 5/5 | supporting | faster Shadow Bolt, more crit rolls per window |
| Cataclysm | Destruction | 3/3 | supporting | cheaper Destruction casts while mana comes only from kills |
| Ruin | Destruction | 5/5 | required | doubles Destruction crit bonus (Shadow Bolt as Destruction spell is Interpretation) |
| Intensity | Destruction | 1/3 | filler | some Shadow Bolt pushback protection |

**Optional substitutions:** Intensity 1 -> Molten Skin 1 if elites punish you more than pushback does; Siphon Life -> nothing better at row 5 for this engine; keep it

**Leveling milestones:**

- Level 10: Improved Corruption; Drain Soul finishing habit starts at 10
- Level 16: Soul Harvest 2/2: kill-timed regen windows begin
- Level 30: Pandemic + Malevolence: DoT and drain crits matter
- Level 40: Dual spec; Destruction side (Improved Shadow Bolt, Ruin) starts at 41+
- Level 60: Ruin 5/5 joins the two crit multipliers

#### Defining mechanical engine

- **Loop:** Corruption + Siphon Life, Shadow Bolt until a crit opens the Improved Shadow Bolt window, DoT and Drain Life ticks inside it, then end every kill in Drain Soul. Soul Harvest fires on death and the next pull's opener is cast at doubled, casting-uninterrupted regeneration.
- **Resource engine:** Kill tempo. Mana comes in 10-second post-kill windows; Soul Shards accumulate as a side effect and fund Healthstones and Soulstones.
- **How the pieces reinforce each other:** Fel Concentration protects the Drain Soul finish that triggers the engine. Malevolence and Ruthless feed one crit chance pool that both Pandemic (Affliction) and Ruin (Destruction) double. Cataclysm keeps Shadow Bolt cheap between windows.
- **What interrupts it:** Trivial (grey) targets do not trigger Soul Harvest [Documented: 'non-trivial']. Misjudging the finish wastes the window. Whether DoT ticks can crit and whether the Shadow-damage-taken debuff covers periodic damage are [Unknown].

#### Potential advantage

In a pull-after-pull chain the warlock never stops to drink or Life Taps into low health before the next pull; downtime is paid by good finishes. That suits open-world chaining and exploration routes better than a closed Life Tap loop that slowly eats health.

#### Trade-offs

Weak in single long fights (one kill, one window) and against lone bosses. Without a pet, mistakes are punished. Needs skill to time Drain Soul; poor timing collapses the economy.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Strong potential | chained pulls reward the engine directly |
| solo elites | Moderate potential | crit multipliers help, but a single elite yields only one window |
| sustained grinding | Strong potential | mana from kills is the engine's home |
| dungeons | Situational potential | trash chains work; bosses give no windows |
| healing | Not applicable | no healing role |
| tanking | Not applicable | no tanking role |
| world pvp | Situational potential | crit burst can spike, but no regen engine between fights |
| battlegrounds | Limited potential | players dying under Drain Soul is uncommon |
| exploration | Strong potential | self-funded route travel |
| resource efficiency | Strong potential | mana is earned rather than paid in health |
| survivability | Moderate potential | petless-feeling; Siphon Life only |
| equipment accessibility | Strong potential | Spirit/spell damage cloth is common |

**Confidence:** documented mechanics: high: Soul Harvest, Pandemic, Ruin and Improved Shadow Bolt text verified; structural feasibility: high: allocation passes; speculative interactions: medium: Spirit's role inside the window, DoT crit capability, Ruin applying to Shadow Bolt.

#### Professions

- **Enchanting** (`crafting_convenience`): ring enchants toward spell power or crit and disenchanting quest greens [Unknown whether ring enchants are enchanter-only in Forever]
- **Tailoring** (`profession_exclusive`): Cloth Scavenging passive on the humanoid mobs the route chains through; reworked caster cloth

#### Equipment

- **Weapons:** staff, or dagger + off-hand; wand
- **Stats:** spell damage, crit, Spirit secondary
- **Essential:** none
- **Consumables:** none required beyond food
- **Affordable path:** quest crit/Spirit cloth
- **Aspirational:** dungeon spell crit gear

#### Community blind spot

- **Conventional priority:** Life Tap plus drinking, or the Spirit Life Tap loop
- **This build prioritizes:** mana is a reward for killing under Drain Soul; crit size rather than DoT count is the damage scaler
- **Where it may win:** dense open-world mobs, chained trash
- **Where the conventional build stays better:** single long fights and bosses
- **Similar ideas known:** Phase A Spirit Furnace and H2P-WLK-002 are Life Tap/Soul Siphon loops; none uses Soul Harvest as the engine
- **Why it may be overlooked:** Soul Harvest looks like a shard-farming convenience

#### Novelty assessment

No Wrack, Soul Siphon, Life Tap investment or Decimation. Damage scales through crit size (Pandemic on Affliction, Ruin on Destruction, Improved Shadow Bolt window) rather than DoT count, and mana comes from a 10-second post-kill window in which regeneration continues while casting.

#### Personal recommendation

Interesting from level 16 and strongest while questing in dense zones. Try it on Howl Haze's next chain of kill quests.

#### Open questions

- Does Soul Harvest regeneration scale with Spirit, so The Human Spirit matters?
- Can Corruption and drain ticks crit in Forever?
- Does Ruin apply to Shadow Bolt?

### C1-WLK-003: Cinder Bastion

**Human Warlock** · cloth self-tank: defensive offense with an aura pet · Novelty: `meaningful_variant` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A/C) + Claude Opus synthesis agent

- **Environments:** solo elites, five-player dungeons, solo questing
- **Primary objective:** Let the warlock itself hold and survive elites or a two-mob pull by stacking Molten Skin, Master Demonologist (Voidwalker) and Demon Armor under Searing Pain threat, with Bane of Havoc tethering the second enemy.
- **Related historical builds:** H1-WLK-002, H1-WLK-003, CA-WLK-SOULLINK-BULWARK, CA-WLK-HAVOC-RELAY — The Voidwalker is kept for the aura it gives the warlock, not for its body, and Bane of Havoc is used as threat glue rather than damage.

#### Why Claude chose it

Master Demonologist's Voidwalker effect applies to the warlock as well as the demon [Documented: 'Grants both the Warlock and the summoned demon']. Combined with Molten Skin (all damage -10%) and Demonic Aegis Demon Armor, it lets a warlock pick a demon for its passive aura rather than its job. Intensity keeps Searing Pain casting while being hit. Will to Survive answers the elite stun that ends a cloth tank. It challenges the assumptions that a cloth caster cannot hold a mob and that Bane of Havoc is only a damage tool.

#### Talent architecture

- **Split:** 0 Affliction / 30 Demonology / 21 Destruction (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Demonic Embrace | Demonology | 5/5 | required | health pool for the tank |
| Improved Health Funnel | Demonology | 2/2 | supporting | keep the aura pet alive at no threat cost |
| Unholy Power | Demonology | 4/5 | filler | row gates |
| Demonic Aegis | Demonology | 2/2 | required | Demon Armor/Skin +30% for the cloth tank |
| Fel Vitality | Demonology | 3/3 | supporting | mana for Searing Pain spam; tougher Voidwalker |
| Improved Voidwalker | Demonology | 3/3 | required | Sacrifice shield +30% as the emergency cooldown |
| Master Summoner | Demonology | 2/2 | supporting | prereq; fast Voidwalker return after Sacrifice |
| Fel Domination | Demonology | 1/1 | required | resummon the Voidwalker right after its Sacrifice shield |
| Demonic Knowledge | Demonology | 3/3 | supporting | spell damage while a demon is out, so Searing Pain holds threat |
| Master Demonologist | Demonology | 5/5 | required | Voidwalker: the warlock takes 10% less physical damage; the pet is an aura |
| Destructive Reach | Destruction | 2/2 | filler | row gate; Searing Pain range for pulls |
| Bane | Destruction | 3/5 | filler | row gate; faster Immolate |
| Molten Skin | Destruction | 5/5 | required | 10% less damage taken from everything |
| Cataclysm | Destruction | 3/3 | supporting | cheaper Searing Pain |
| Ruin | Destruction | 2/5 | supporting | bigger Searing Pain crits |
| Intensity | Destruction | 3/3 | required | 70% chance to keep cast time while being hit: the tank still casts |
| Agonizing Flames | Destruction | 2/3 | required | Searing Pain crit chance and Destruction damage |
| Bane of Havoc | Destruction | 1/1 | required | threat tether: part of damage on the main target is copied to the second enemy |

**Optional substitutions:** Agonizing Flames 2 + Bane of Havoc 1 -> Agonizing Flames 3 if Havoc's threat behaviour disappoints; Unholy Power 4 -> Improved Imp 3 + Unholy Power 1 when Imp Fire Shield on a melee partner is worth more

**Leveling milestones:**

- Level 20: Demonic Aegis and Improved Voidwalker: Sacrifice shield becomes a real cooldown
- Level 30: Fel Domination: Sacrifice then instant resummon
- Level 40: dual spec; Destruction Molten Skin starts the cloth-tank layer
- Level 50: Master Demonologist 5/5 (Voidwalker physical reduction for the warlock)
- Level 60: Intensity, Agonizing Flames and Bane of Havoc complete the tank kit

#### Defining mechanical engine

- **Loop:** Pull with Searing Pain; Bane of Havoc on the second enemy; Immolate and Searing Pain (Agonizing Flames crits) on the main target while it hits you. Drain Life when health dips. When a spike comes, Voidwalker Sacrifice (+30% shield), then Fel Domination the Voidwalker back to restore Master Demonologist.
- **Resource engine:** Health is buffered by three reductions (Molten Skin, Master Demonologist Voidwalker, Demon Armor) and refilled by Drain Life and Healthstones; mana is protected by Cataclysm and Fel Vitality.
- **How the pieces reinforce each other:** Intensity lets the tank keep casting under hits; Demonic Knowledge raises spell damage, hence threat, only while the aura demon is out, so the build is rewarded for keeping the Voidwalker alive (Improved Health Funnel) rather than sacrificing it permanently.
- **What interrupts it:** Searing Pain's base threat in Forever and whether Havoc-copied damage generates threat on the copy target are [Unknown]. Casters and magic damage bypass the physical layer. Holding more than two mobs is beyond it.

#### Potential advantage

A warlock that can take an elite's attention itself frees the Voidwalker to grab a third mob and saves a group from a wipe when the tank dies; solo it lets the pet's damage and the warlock's survival coexist without Soul Link.

#### Trade-offs

Neither a true tank nor a top damage dealer. Interesting but limited in dungeons, where a real tank is better; strongest as a solo-elite and backup-tank kit.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Moderate potential | safe but not fast |
| solo elites | Strong potential | the design target: layered mitigation plus Sacrifice cooldown |
| sustained grinding | Moderate potential | durable; Searing Pain costs mana |
| dungeons | Situational potential | emergency or off-tank; real tanks remain better |
| healing | Not applicable | no healing role |
| tanking | Moderate potential | plausible against physical elites; Speculative threat |
| world pvp | Moderate potential | Molten Skin and Voidwalker reduction help against melee |
| battlegrounds | Situational potential | durable node defender against melee; threat irrelevant |
| exploration | Moderate potential | survives surprises |
| resource efficiency | Moderate potential | Cataclysm helps, but Searing Pain spam is costly |
| survivability | Strong potential | three documented damage reductions |
| equipment accessibility | Exceptional potential | Stamina cloth |

**Confidence:** documented mechanics: high: Molten Skin, Master Demonologist, Improved Voidwalker, Intensity text verified; structural feasibility: high: allocation passes; speculative interactions: medium-low: Searing Pain threat and Havoc threat are unverified.

#### Professions

- **Blacksmithing** (`profession_exclusive`): Repair All camp/portable utility for a character that takes hits, and belt socket buckles [Unknown whether buckles are crafter-only]
- **Mining** (`economic`): supplies Blacksmithing; the Mining camp upgrade is melee AP, so no combat value for a warlock

#### Equipment

- **Weapons:** Stamina staff; wand
- **Stats:** Stamina, armor where possible, spell damage
- **Essential:** Stamina cloth
- **Consumables:** Healthstones, armor elixirs
- **Affordable path:** vendor and quest Stamina cloth
- **Aspirational:** dungeon Stamina cloth sets

#### Community blind spot

- **Conventional priority:** pet tanks or Soul Link damage share
- **This build prioritizes:** the pet is an aura; the warlock tanks
- **Where it may win:** physical elites, two-mob pulls, emergency tanking
- **Where the conventional build stays better:** caster mobs, large packs
- **Similar ideas known:** Phase A Bulwark Covenant (Soul Link Voidwalker) and Havoc Relay (Havoc for damage)
- **Why it may be overlooked:** Master Demonologist reads as a pet bonus; its warlock half is easy to miss

#### Novelty assessment

Historical tank-ish warlocks share damage via Soul Link (H1-WLK-002) or let the pet tank; Havoc appears only as damage replication (H1-WLK-003, Havoc Relay). Here the warlock is the tank, mitigation is three documented multiplicative layers without Soul Link, and Havoc's copied damage is meant to keep the second mob's attention [Speculative].

#### Personal recommendation

Becomes interesting at 50+ when Master Demonologist and Molten Skin both apply. Worth trying for players who solo elite quests without a group.

#### Open questions

- Does Bane of Havoc's copied damage generate threat on the Havoc target?
- What is Searing Pain's threat modifier in Forever?
- Does Master Demonologist stack multiplicatively with Molten Skin?

### C1-WLK-004: Ember Turnstile

**Human Warlock** · choke-point area denial · Novelty: `meaningful_variant` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A/C) + Claude Opus synthesis agent

- **Environments:** battlegrounds, world PvP, five-player dungeons
- **Primary objective:** Hold a choke (flag room, node ramp, bridge, doorway behind the tank) with Pyroclasm stun chances on Rain of Fire and Hellfire, Aftermath Conflagrate dazes on whoever breaks through, and an Imp Fire Shield on the ally being protected.
- **Related historical builds:** H1-WLK-003, H1-WLK-005, CA-WLK-CROSS-SCHOOL — Uses the Destruction tree for control by probability over an area rather than for single-target burst or cross-school alternation.

#### Why Claude chose it

Battlegrounds reward holding ground, and Pyroclasm gives Rain of Fire and Hellfire a 26% stun chance over their duration [Documented], while Aftermath makes every Conflagrate a 50% Daze [Documented]. The Kilrogg Picket idea is folded in as a habit (scout with Eye of Kilrogg before the attackers arrive) rather than a talent engine. Perception reveals stealthed flag runners before they reach the zone; Will to Survive breaks the stun that ends a Hellfire stand. It challenges the assumption that warlock AoE is only a farming tool.

#### Talent architecture

- **Split:** 0 Affliction / 21 Demonology / 30 Destruction (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Improved Imp | Demonology | 3/3 | required | Fire Shield +30% on the flag carrier or node defender |
| Demonic Embrace | Demonology | 5/5 | required | health to pay Hellfire |
| Unholy Power | Demonology | 5/5 | supporting | Imp Firebolt damage |
| Demonic Aegis | Demonology | 2/2 | supporting | Demon Armor for Hellfire turns |
| Fel Vitality | Demonology | 3/3 | supporting | mana pool for area spells |
| Master Summoner | Demonology | 2/2 | required | fast Imp return after a battleground death |
| Fel Domination | Demonology | 1/1 | required | instant resummon at the graveyard |
| Destructive Reach | Destruction | 2/2 | required | Rain of Fire placed further from the choke |
| Bane | Destruction | 5/5 | supporting | faster Immolate and Soul Fire |
| Molten Skin | Destruction | 5/5 | required | pays for Hellfire turns |
| Cataclysm | Destruction | 3/3 | required | cheaper area denial |
| Aftermath | Destruction | 5/5 | required | Conflagrate always Dazes (50% slow, 5 sec) |
| Shadowburn | Destruction | 1/1 | supporting | instant finisher on a runner |
| Intensity | Destruction | 3/3 | required | prereq for Pyroclasm; channels and casts survive hits |
| Agonizing Flames | Destruction | 3/3 | supporting | Destruction damage and Searing Pain crit |
| Conflagrate | Destruction | 1/1 | required | Daze delivery via Aftermath |
| Pyroclasm | Destruction | 2/2 | required | Rain of Fire, Hellfire and Soul Fire carry a 26% stun chance |

**Optional substitutions:** Shadowburn 1 -> Ruin 1 if shard economy is tight; Unholy Power 5 -> Improved Health Funnel 2 + Unholy Power 3 for longer Imp life

**Leveling milestones:**

- Level 20: Rain of Fire; Improved Imp and Demonic Embrace
- Level 40: dual spec; Destructive Reach and Molten Skin
- Level 50: Aftermath + Conflagrate daze
- Level 60: Intensity and Pyroclasm complete the stun-probability layer

#### Defining mechanical engine

- **Loop:** Scout the approach (Eye of Kilrogg), pre-place Rain of Fire on the choke at Destructive Reach range, Hellfire when melee arrives, Immolate + Conflagrate (Aftermath daze) on the one who breaks through, Shadowburn or Searing Pain to finish. Imp keeps Fire Shield on the carrier or defender; Fel Domination brings it back after a death.
- **Resource engine:** Mana per second of denied ground; Cataclysm lowers the price of each area cast, Molten Skin and Demon Armor pay the health price of Hellfire.
- **How the pieces reinforce each other:** Intensity protects the Rain of Fire and Hellfire channels from pushback [Interpretation: 'casting time' includes channels], which is what keeps Pyroclasm rolling. Perception and Eye of Kilrogg turn the Human's detection into setup time.
- **What interrupts it:** Pyroclasm is a chance, not a guarantee, and PvP diminishing returns in Forever are [Unknown]. Hellfire damages the caster. A coordinated group with a healer simply walks through.

#### Potential advantage

A defender who makes a choke expensive to cross protects a flag or node far better than a single-target burst build that loses to two attackers.

#### Trade-offs

Poor single-target damage and weak in open-field world PvP. Little value outside chokes and trash packs.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Limited potential | AoE leveling is possible, but Hellfire costs health |
| solo elites | Limited potential | area control is wasted on one target |
| sustained grinding | Situational potential | AoE pulls in safe zones |
| dungeons | Moderate potential | trash packs and peeling adds off the healer |
| healing | Not applicable | no healing |
| tanking | Not applicable | no tanking |
| world pvp | Situational potential | bridges and chokes only |
| battlegrounds | Strong potential | flag rooms and node ramps are the design target |
| exploration | Limited potential | no special value |
| resource efficiency | Moderate potential | Cataclysm helps; AoE is still expensive |
| survivability | Moderate potential | Molten Skin and Demon Armor, but Hellfire costs health |
| equipment accessibility | Exceptional potential | Stamina cloth and a staff |

**Confidence:** documented mechanics: high: Pyroclasm, Aftermath and Improved Imp text verified; structural feasibility: high: allocation passes; speculative interactions: medium: Intensity on channels, Fire Shield on party members, PvP stun rules.

#### Professions

- **Engineering** (`profession_exclusive`): tinkers and explosives that add control after a Pyroclasm roll misses [Community: Classic engineering gadgets require the profession; Forever Unknown]
- **Alchemy** (`profession_exclusive`): Mixology makes elixirs last longer while holding a post

#### Equipment

- **Weapons:** Stamina staff; wand
- **Stats:** Stamina, fire spell damage
- **Essential:** none
- **Consumables:** Healthstones for Hellfire turns
- **Affordable path:** PvP vendor cloth
- **Aspirational:** battleground reputation cloth

#### Community blind spot

- **Conventional priority:** single-target burst or DoT pressure in battlegrounds
- **This build prioritizes:** seconds of denied ground as the measure
- **Where it may win:** Warsong flag room, Arathi node ramps, dungeon doorways
- **Where the conventional build stays better:** open field, single duels
- **Similar ideas known:** community Pyroclasm AoE warlocks (later expansions); H1-WLK-003 uses Conflagrate for damage
- **Why it may be overlooked:** AoE talents are associated with farming

#### Novelty assessment

No Shadow and Flame, Havoc, Decimation or Sacrifice. Value is measured in seconds a choke is denied, not damage. Pyroclasm area-stun warlocks are a known community pattern in later expansions, so this is a variant rather than a discovery; the Forever-specific part is Aftermath's guaranteed Conflagrate daze and the Kilrogg scouting habit.

#### Personal recommendation

Only becomes itself at 60; take it as the battleground half of a dual spec.

#### Open questions

- Does Pyroclasm roll per target per cast or per tick?
- Does Intensity protect channelled area spells?
- Do Forever battlegrounds apply stun diminishing returns?

### C1-WLK-005: Pact Quartermaster

**Human Warlock** · dungeon support: per-pull demon swap on a sacrificed mana aura · Novelty: `substantial_evolution` · Generated by: Claude Opus 5.5 via native HowlDream Phase A + historical Hydrogen H1-WLK-002, fused by the Claude Opus synthesis agent

- **Environments:** five-player dungeons, solo questing
- **Primary objective:** Answer each dungeon pull with the right demon and matched Curse while a sacrificed Voidwalker's mana aura, kept alive by Demonic Pact, pays for the swaps, curses, Healthstones and Soulstone.
- **Related historical builds:** H1-WLK-002, H2P-WLK-001, CA-WLK-DEMON-SWAP-SUPPORT, CA-WLK-DEMONIC-PACT-DUALBUFF — Cross-model synthesis: Claude's Phase A Malediction Quartermaster (per-pull demon swap support, genuine_new_discovery) fused with Hydrogen's Demonic Pact retention engine (H1-WLK-002).

#### Why Claude chose it

Demonic Sacrifice's Voidwalker option restores 2% of total mana every 4 sec for 2 hrs [Documented], and Demonic Pact keeps it when a different demon is summoned [Documented]. A dungeon warlock that swaps demons each pull spends mana on summons, curses and stones; this aura pays for exactly that, and Fel Vitality raises the total it is a percentage of. Master Demonologist then makes each swap change the warlock's own aura (Imp fire, Felhunter magic reduction, Sayaad shadow). The Human Spirit gives a little to Life Tap between pulls, and Perception spots stealthed dungeon mobs heading for the healer. It challenges the assumption that a warlock's dungeon value is its damage and that Demonic Sacrifice is a damage talent.

#### Talent architecture

- **Split:** 20 Affliction / 31 Demonology / 0 Destruction (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Suppression | Affliction | 5/5 | supporting | hit and lower threat in groups |
| Improved Corruption | Affliction | 3/5 | filler | row gate |
| Grim Reach | Affliction | 2/2 | supporting | curse range from behind the group |
| Improved Drains | Affliction | 3/3 | filler | row gate; Drain Life |
| Amplify Curse | Affliction | 1/1 | required | +50% on the matched Curse of Weakness, +20% Curse of Exhaustion |
| Fel Concentration | Affliction | 3/3 | supporting | drains while adds reach the back line |
| Curse of Exhaustion | Affliction | 1/1 | supporting | runner control in the matched-curse kit |
| Nightfall | Affliction | 2/2 | filler | instant Shadow Bolt procs |
| Demonic Embrace | Demonology | 5/5 | supporting | group Stamina sink; bigger Healthstone-free buffer |
| Improved Imp | Demonology | 3/3 | required | Fire Shield on the tank for physical packs |
| Fel Vitality | Demonology | 3/3 | supporting | larger mana pool, which the Voidwalker sacrifice restores as a percentage |
| Demonic Aegis | Demonology | 2/2 | filler | row gate; Demon Armor |
| Demonic Sacrifice | Demonology | 1/1 | required | sacrifice the Voidwalker: 2% total mana every 4 sec for 2 hrs |
| Master Summoner | Demonology | 2/2 | required | pet swap per pull costs less time and mana |
| Improved Sayaad | Demonology | 3/3 | required | longer Seduction for caster packs that need crowd control |
| Fel Domination | Demonology | 1/1 | required | instant mid-fight swap |
| Soul Link | Demonology | 1/1 | supporting | prereq; whichever demon is out shares 30% of damage taken |
| Improved Felhunter | Demonology | 3/3 | required | Spell Lock 6 sec faster, stronger Devour Magic for caster packs |
| Demonic Knowledge | Demonology | 3/3 | supporting | spell damage while any demon is out |
| Master Demonologist | Demonology | 3/5 | required | each swapped demon grants its own 6% aura to warlock and pet |
| Demonic Pact | Demonology | 1/1 | required | the Voidwalker sacrifice survives summoning Imp, Felhunter or Sayaad |

**Optional substitutions:** Improved Sayaad 3 -> Improved Voidwalker 3 if you sacrifice the Felhunter instead and keep the Voidwalker for off-tanking; Nightfall 2 -> Improved Life Tap 2 if the Voidwalker aura proves too small

**Leveling milestones:**

- Level 20: Demonic Sacrifice: sacrifice the Voidwalker while soloing for mana regen
- Level 30: Felhunter and Fel Domination: per-pull swapping becomes practical
- Level 40: Soul Link; dual spec
- Level 50: Demonic Pact: the mana aura survives the swaps (the engine turns on)

#### Defining mechanical engine

- **Loop:** Before the run: summon Voidwalker, Demonic Sacrifice it. Per pull: Felhunter (Spell Lock, Devour Magic) for caster packs, Imp (Fire Shield on the tank) for physical packs, Sayaad (Seduction) when a pack needs crowd control. Pair a Bane with the matched Curse (Amplified Weakness vs melee bosses, Elements for casters, Tongues vs caster bosses). Between pulls, Healthstones, Soulstone on the healer, Ritual of Summoning.
- **Resource engine:** The sacrificed Voidwalker's 2% mana per 4 sec funds swaps and curses; Master Summoner halves the cost of each swap.
- **How the pieces reinforce each other:** Pact makes the sacrifice persistent across all swaps except the Voidwalker itself. Master Demonologist turns each swap into a change of the warlock's own aura. Soul Link (forced prerequisite) gives the active demon a share of the warlock's incoming damage, which matters when adds reach the back line.
- **What interrupts it:** Resummoning the Voidwalker cancels the aura [Documented]. Swap tempo is limited by summon casts and Fel Domination's cooldown. Soulstone, Healthstone and Ritual rules in Forever are [Unknown].

#### Potential advantage

A dungeon group gains interrupts, dispels, crowd control or a tank shield on demand, and the warlock does not need to Life Tap or drink to fund them.

#### Trade-offs

Personal damage is low and the kit is busy. Solo it is merely solid. Without Pact (before 50) the swaps cancel the aura.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Moderate potential | the Voidwalker aura alone is a fine solo mana engine with Felhunter out |
| solo elites | Moderate potential | Felhunter or Sayaad control, modest damage |
| sustained grinding | Strong potential | percentage mana regen for 2 hrs at a time |
| dungeons | Strong potential | designed as a five-player support role |
| healing | Limited potential | Healthstones and Soulstone only |
| tanking | Not applicable | not a tank |
| world pvp | Situational potential | Felhunter and Sayaad are both useful, but the kit is wide not deep |
| battlegrounds | Situational potential | Spell Lock and Devour Magic help; low pressure |
| exploration | Moderate potential | self-sufficient mana |
| resource efficiency | Strong potential | documented percentage mana aura |
| survivability | Moderate potential | Soul Link with any demon |
| equipment accessibility | Exceptional potential | no gear dependence |

**Confidence:** documented mechanics: high: Demonic Sacrifice, Demonic Pact, Master Demonologist, Improved Felhunter text verified; structural feasibility: high: allocation passes; speculative interactions: medium: dungeon value of swaps, Forever rules for Healthstone, Soulstone and Ritual of Summoning.

#### Professions

- **Alchemy** (`profession_exclusive`): Mixology lengthens the elixirs and flasks a support character keeps up across a dungeon; Philosopher's Stone adds potion healing
- **Herbalism** (`economic`): feeds Alchemy; Intellect candle camp upgrade (crafted by an herbalist) for the group camp
- **First Aid** (`crafting_convenience`): curatives against poison and disease handed to the group

#### Equipment

- **Weapons:** staff or dagger + off-hand; wand
- **Stats:** Intellect (raises the total the aura is a percentage of), Stamina
- **Essential:** none
- **Consumables:** elixirs
- **Affordable path:** any caster cloth
- **Aspirational:** dungeon Intellect cloth

#### Community blind spot

- **Conventional priority:** one damage pet plus Life Tap; Sacrifice for Shadow or Fire damage
- **This build prioritizes:** sacrifice for mana, then swap pets per pull
- **Where it may win:** five-player groups without a dispeller or interrupter
- **Where the conventional build stays better:** damage checks, speed runs
- **Similar ideas known:** H1-WLK-002 and H2P-WLK-001 (Pact for damage buff); Phase A Malediction Quartermaster (swap support without an engine)
- **Why it may be overlooked:** the Voidwalker sacrifice reads as a filler option next to the damage sacrifices

#### Novelty assessment

H1-WLK-002 sacrifices Imp or Succubus for damage and keeps one combat pet. Quartermaster alone had no resource engine and an unverified allocation. Together: sacrifice the demon the group does not need (Voidwalker, since a real tank is present) for a percentage-mana aura, then rotate Imp, Felhunter and Sayaad per pull, each bringing a different Master Demonologist aura. Neither source explored a sacrifice chosen for resource and a pet chosen per pull.

#### Personal recommendation

Play it from 50 when Pact is online, in a regular dungeon group with friends. Before 50, use the Voidwalker sacrifice solo with the Felhunter out.

#### Open questions

- Does Demonic Sacrifice restore mana as a percentage of total mana including Fel Vitality's bonus?
- Are Blood Pact, Healthstone, Soulstone and Ritual of Summoning unchanged in Forever?
- Does Soul Link transfer to each newly summoned demon?

### C1-WLK-006: Tap Mill

**Human Warlock** · petless health-regen battery feeding Life Tap · Novelty: `meaningful_variant` · Generated by: Claude Opus 5.5 synthesis agent, extending native HowlDream Phase A Spirit Furnace and Sacrificial Shadowbolter

- **Environments:** solo questing, sustained grinding, exploration, world PvP
- **Primary objective:** Turn the sacrificed Felhunter's passive 3%-health-per-4-sec aura into mana through Improved Life Tap, so a petless Shadow caster runs without drinking or a Drain Life refill loop.
- **Related historical builds:** CA-WLK-PETLESS-SACRIFICE, CA-WLK-CONSUMABLE-TAP, H1-WLK-001, H2P-WLK-002 — Petless sacrifice and Life Tap loops both exist; feeding Life Tap from the Felhunter sacrifice's health regeneration does not appear in either catalog.

#### Why Claude chose it

The user asked for resource conversion, Demonic Sacrifice, Life Tap and petless play. Every historical petless warlock sacrifices the Imp for damage, but the Felhunter option restores 3% of total health every 4 sec for 2 hrs [Documented], and Life Tap converts health to mana (Improved Life Tap +20% [Documented]). That gives Life Tap an income it never had before: health is now a renewable stream rather than a stock. Demonic Embrace raises the total the 3% is taken from, and Molten Skin reduces how much of the stream combat eats. The Human Spirit raises Life Tap's conversion [Documented that Spirit increases it; coefficient Unknown]. Dark Pact, which older plans used as the second converter, is removed, so this replaces it.

#### Talent architecture

- **Split:** 29 Affliction / 11 Demonology / 11 Destruction (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Improved Life Tap | Affliction | 2/2 | required | +20% mana from each Life Tap: the converter |
| Suppression | Affliction | 5/5 | supporting | hit while petless |
| Improved Corruption | Affliction | 5/5 | required | instant Corruption |
| Grim Reach | Affliction | 2/2 | supporting | longer kiting range for DoTs |
| Improved Drains | Affliction | 3/3 | supporting | Drain Life as a backup refill |
| Fel Concentration | Affliction | 2/3 | supporting | Drain Life while being hit |
| Amplify Curse | Affliction | 1/1 | supporting | +50% on the next Bane of Agony or Curse of Weakness |
| Nightfall | Affliction | 2/2 | required | instant Shadow Bolts while kiting |
| Malevolence | Affliction | 2/5 | filler | row gate; Shadow crit |
| Siphon Life | Affliction | 1/1 | supporting | small health trickle on top of the aura |
| Shadow Mastery | Affliction | 4/5 | supporting | Shadow damage to offset losing the Imp sacrifice |
| Demonic Embrace | Demonology | 5/5 | required | +15% Stamina raises the total health the aura is a percentage of |
| Fel Vitality | Demonology | 3/3 | supporting | +15% maximum mana |
| Demonic Aegis | Demonology | 2/2 | supporting | Demon Armor for a petless caster |
| Demonic Sacrifice | Demonology | 1/1 | required | sacrifice the Felhunter: 3% total health every 4 sec for 2 hrs |
| Bane | Destruction | 5/5 | supporting | faster Shadow Bolt |
| Molten Skin | Destruction | 5/5 | required | 10% less damage taken, so more of the aura is free to Life Tap |
| Cataclysm | Destruction | 1/3 | filler | spare point |

**Optional substitutions:** Cataclysm 1 -> Destructive Reach 1 (no Destruction spells beyond Shadow Bolt, so either is filler); Shadow Mastery 4 -> Wrack path is deliberately avoided (historical)

**Leveling milestones:**

- Level 10: Improved Life Tap and Improved Corruption
- Level 20: Demonic Sacrifice; sacrifice the Voidwalker for mana until the Felhunter arrives
- Level 30: Felhunter quest: switch to the Felhunter sacrifice and the health-to-mana mill turns on
- Level 40: Nightfall kiting and dual spec
- Level 60: Shadow Mastery and Molten Skin complete it

#### Defining mechanical engine

- **Loop:** Summon Felhunter, sacrifice it (2 hrs). Pull with Corruption, Amplified Bane of Agony, Siphon Life; Shadow Bolt and Nightfall instants while kiting; Life Tap whenever health is above what the next pull needs, because the aura keeps refilling it.
- **Resource engine:** Health is income, not savings: the sacrifice aura produces it continuously, Life Tap converts it, Siphon Life and Drain Life are only backups.
- **How the pieces reinforce each other:** Demonic Embrace and Stamina raise the aura's yield (it is a percentage of total health); Molten Skin and Demon Armor (Aegis) lower combat's share; Fel Vitality enlarges the mana tank the conversion fills. Will to Survive protects a petless caster from stun-locks; Perception covers the missing pet's warning role.
- **What interrupts it:** Any demon summon cancels the aura (no Demonic Pact here) [Documented]. No pet tank means melee reach the warlock. The +15% Shadow damage of the Imp sacrifice is given up. Life Tap's Spirit coefficient is unpublished.

#### Potential advantage

Compared with Life Tap plus drinking, downtime shrinks because health refills itself while travelling and fighting; compared with the Drain Life loop, no cast time is spent on refilling.

#### Trade-offs

Lower damage than the Imp-sacrifice petless build, no pet for control or tanking, and summoning any demon (for example a Felhunter for Spell Lock in PvP) throws the aura away.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Strong potential | continuous mana with minimal downtime |
| solo elites | Limited potential | no pet tank, no burst |
| sustained grinding | Exceptional potential | the engine runs for 2 hrs at a time and in combat |
| dungeons | Situational potential | a self-sufficient damage dealer; damage below the Imp sacrifice |
| healing | Not applicable | no healing |
| tanking | Not applicable | no tanking |
| world pvp | Moderate potential | health regeneration plus Nightfall kiting; no Spell Lock |
| battlegrounds | Situational potential | sustain is fine; pressure is low |
| exploration | Strong potential | pet-free and nearly downtime-free travel |
| resource efficiency | Exceptional potential | documented passive health converted by documented Life Tap |
| survivability | Moderate potential | regen and Molten Skin, but nothing peels |
| equipment accessibility | Exceptional potential | Stamina cloth suffices |

**Confidence:** documented mechanics: high: Felhunter sacrifice, Improved Life Tap, Demonic Embrace, Molten Skin text verified; structural feasibility: high: allocation passes; speculative interactions: low: only the practical size of the stream versus combat damage needs play.

#### Professions

- **Tailoring** (`profession_exclusive`): Cloth Scavenging passive while grinding humanoids; Stamina cloak embroidery raises the aura's base [Unknown whether embroidery is crafter-only]
- **Skinning** (`economic`): income while grinding beasts; the Skinning camp crit upgrade is crafted by skinners [Documented in grounding]

#### Equipment

- **Weapons:** Stamina staff or dagger + off-hand; wand
- **Stats:** Stamina (multiplies the aura), spell damage, Spirit for Life Tap
- **Essential:** none
- **Consumables:** almost none: that is the point
- **Affordable path:** any Stamina cloth
- **Aspirational:** Stamina/spell damage dungeon cloth

#### Community blind spot

- **Conventional priority:** sacrifice Imp or Succubus for damage; refill health with Drain Life or food
- **This build prioritizes:** sacrifice the Felhunter for a health stream and mill it into mana
- **Where it may win:** long solo sessions, exploration, gathering routes
- **Where the conventional build stays better:** damage checks and any content where a pet matters
- **Similar ideas known:** Phase A Sacrificial Shadowbolter (Imp sacrifice, petless) and Ledger Warlock (consumable-refilled Life Tap)
- **Why it may be overlooked:** the Felhunter sacrifice looks like a defensive option, not a mana engine

#### Novelty assessment

Phase A Sacrificial Shadowbolter sacrifices for damage and repays Life Tap with consumables; Spirit Furnace and H2P-WLK-002 repay it with Soul Siphon Drain Life. Tap Mill gives up the +15% Shadow aura to buy a passive health stream that exists in and out of combat, and builds health-pool size (Demonic Embrace) and damage reduction (Molten Skin) to enlarge that stream.

#### Personal recommendation

Try at 30 when the Felhunter quest is done; it should be immediately noticeable while questing. Best Howl Haze solo levelling and exploration spec.

#### Open questions

- How large is the stream compared with incoming damage on typical pulls?
- How much does Spirit (The Human Spirit) raise Life Tap in Forever?
- Does Demonic Sacrifice's health restore work while at full health (wasted) or bank anywhere?

### C1-PRI-001: Soulclock Lantern

**Night Elf Priest** · Weakened Soul compression shield healer with crit-to-absorb payload · Novelty: `genuine_new_discovery` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A blind + Phase C directed) + Claude Opus 5.5 synthesis agent

- **Environments:** five-player dungeons, battlegrounds, solo questing, world PvP
- **Primary objective:** Re-shield the same tank or flag carrier far more often than the 15 sec Weakened Soul lockout normally allows, and turn every crit heal in between into Divine Aegis absorbs and Inspiration armor.
- **Related historical builds:** CA-PRI-AEGIS-CRIT, H2P-PRI-003, H2P-PRI-001 — Treats Weakened Soul as a timer the healer shortens on purpose: Soul Warding removes the shield cooldown entirely and Renewed Hope cuts 5 sec off Weakened Soul per qualifying heal.

#### Why Claude chose it

The client text makes the arithmetic visible: Power Word: Shield has a 4 sec cooldown and a 15 sec Weakened Soul, Soul Warding reduces the cooldown by 4 sec, and Renewed Hope 5/5 reduces the remaining Weakened Soul by 5 sec per Flash Heal, Lesser Heal, Heal, Greater Heal or Penance on that target. Two qualifying heals bring the lockout from 15 to about 5 sec, so the shield becomes a repeatable spell instead of an opener. Every one of those heals also carries +10% crit from Renewed Hope, Holy Specialization adds crit to all Holy spells, and Elune's Light and Inner Focus stack on top; each non-periodic crit leaves a Divine Aegis absorb and Inspiration armor. The assumption challenged is that Weakened Soul is a fixed lockout. Divine Fury, Power in Light and Holy Specialization were kept so Smite, Penance and Holy Fire are still a real solo kit, and Night Elf Starshards gives a talent-free Arcane channel for solo damage.

#### Talent architecture

- **Split:** 31 Discipline / 20 Holy / 0 Shadow (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Power in Light | Discipline | 2/5 | supporting | Smite/Penance +4% on targets with Holy Fire or SW:P; keeps solo offense honest |
| Twin Disciplines | Discipline | 5/5 | required | +5% to instant heals and shields, Renew, SW:P |
| Silent Resolve | Discipline | 3/3 | required | -30% spell threat; the healer re-shielding a tank all pull needs it |
| Mental Agility | Discipline | 3/3 | required | -10% cost on instants, including every re-shield |
| Inner Focus | Discipline | 1/1 | required | free +25% crit heal into a Weakened Soul target |
| Meditation | Discipline | 3/3 | supporting | 50% regen while casting |
| Improved Power Word: Shield | Discipline | 3/3 | required | +20% absorb; prerequisite for Soul Warding |
| Soul Warding | Discipline | 1/1 | required | -4 sec cooldown removes PW:S's 4 sec cooldown; -15% cost |
| Penance | Discipline | 1/1 | required | heal-mode Penance is a Renewed Hope trigger; damage mode for solo |
| Renewed Hope | Discipline | 5/5 | required | +10% crit and -5 sec Weakened Soul per qualifying heal |
| Divine Aegis | Discipline | 3/3 | required | crit heals leave a 15% absorb (cap 1,200, 12 sec) |
| Power Infusion | Discipline | 1/1 | supporting | donate to the party mage or warlock on a hard pull, or self for burst |
| Holy Specialization | Holy | 5/5 | required | +5% crit on Holy spells, which feeds Divine Aegis and Inspiration and Smite |
| Improved Renew | Holy | 2/3 | filler | row gate; Renew on the tank between shields |
| Divine Fury | Holy | 5/5 | supporting | Smite, Holy Fire, Heal and Greater Heal 0.5 sec faster |
| Inspiration | Holy | 3/3 | required | crit heals give +25% armor for 15 sec |
| Holy Nova | Holy | 1/1 | filler | row gate and an emergency party top-up |
| Improved Healing | Holy | 3/3 | required | -15% cost on Heal, Greater Heal, Penance, PoM |
| Holy Binding | Holy | 1/1 | supporting | Flash Heal on the tank heals you for 50%, no threat |

**Optional substitutions:** Power Infusion -> Mental Strength 1 if you never give it away.; Power in Light 2 -> Mental Strength 2 for a pure dungeon healer who does not solo.; Holy Binding -> Improved Renew 3/3 if Flash Heal is rarely used on others.

**Leveling milestones:**

- Level 20: Fear Ward and Devouring Plague are baseline; Twin Disciplines, Silent Resolve and Improved PW:S taken
- Level 24: Soul Warding: shield is cooldown-free, Weakened Soul is the only limit
- Level 30: Penance (21st Discipline point); Divine Spirit baseline
- Level 35: Renewed Hope 5/5: the Weakened Soul compression loop is fully on
- Level 38: Divine Aegis: crit heals start leaving absorbs
- Level 39: Power Infusion
- Level 60: Holy side complete: Holy Specialization, Divine Fury, Inspiration, Improved Healing, Holy Binding

#### Defining mechanical engine

- **Loop:** Dungeon: Power Word: Shield the tank (no cooldown with Soul Warding) -> Renew -> Flash Heal or heal-mode Penance on the tank while Weakened Soul is up (each cuts up to 5 sec from it and gets +10% crit) -> re-shield when Weakened Soul clears -> repeat. Crits leave Divine Aegis absorbs and Inspiration armor. On a hard pull: Elune's Light + Inner Focus into a Greater Heal on the Weakened Soul tank; Power Infusion goes to whoever's burst matters. Solo: SW:P or Holy Fire -> Starshards (racial Arcane channel, 30 sec cooldown) -> Smite / damage Penance with Power in Light -> wand; shield yourself whenever Weakened Soul allows.
- **Resource engine:** Mana is spent on cheap instants (Soul Warding -15%, Mental Agility -10% on shields and Renew) plus a few Renewed Hope heals per shield cycle. Improved Healing lowers Penance and Heal costs. Inner Focus is the free crit opener.
- **How the pieces reinforce each other:** Renewed Hope both shortens the lockout and raises the crit chance of the heals that shorten it, and those crits are exactly what Divine Aegis and Inspiration need: shields create the Weakened Soul window, the window powers crits, the crits create absorbs on top of the shield. Elune's Light (+10% crit for 15 sec, racial) and Holy Specialization feed the same crit pool. Holy Binding refunds the healer while healing the tank. PW:S also stops spell pushback while it holds, so the self-shield protects Smite and Holy Fire solo.
- **What interrupts it:** Renewed Hope only counts Flash Heal, Lesser Heal, Heal, Greater Heal and Penance (not Renew or PoM). Whether each Penance tick or only the cast reduces Weakened Soul is [Unknown]. Divine Aegis caps at 1,200 per shield. Shield spam on one target is threat; Silent Resolve helps but a fresh pull can still turn on you. Two-target healing breaks the cadence.

#### Potential advantage

[Interpretation] More effective absorb per minute on a single focus target than a conventional Holy healer, because shields and crit absorbs are layered rather than alternated, and the absorb lands before damage. In battlegrounds the same loop keeps a flag carrier under near-continuous shields.

#### Trade-offs

No Spiritual Guidance or Spiritual Healing, so raw heal size is lower; group-wide healing relies on baseline Prayer of Healing. Solo damage is middling (Power in Light only 2/5, no Searing Light) but helped by Starshards. Interesting and probably strong on one target, weaker when damage is spread across the party.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Moderate potential | Smite with Divine Fury, damage Penance, Starshards and a cooldown-free self shield; not a dedicated damage build |
| solo elites | Moderate potential | self shield every ~5-15 sec plus Divine Aegis on self crit heals gives staying power; damage is the bottleneck |
| sustained grinding | Moderate potential | cheap instants and Meditation; no Spirit Tap |
| dungeons | Strong potential | built for keeping one tank shielded continuously, with Power Infusion as group utility |
| healing | Strong potential | single-target layered absorbs; multi-target relies on Prayer of Healing |
| tanking | Not applicable | not a tank |
| world pvp | Moderate potential | self shield cadence and Divine Aegis help in duels; limited kill pressure |
| battlegrounds | Strong potential | flag-carrier shielding is the strongest PvP use |
| exploration | Moderate potential | self-sufficient but not specialized |
| resource efficiency | Strong potential | instant shields with stacked cost reductions; Inner Focus |
| survivability | Strong potential | frequent self shields plus Divine Aegis and Inspiration on self crit heals |
| equipment accessibility | Strong potential | any +healing or Intellect cloth works; crit is a bonus not a requirement |

**Confidence:** documented mechanics: high: PW:S 4 sec cooldown and 15 sec Weakened Soul, Soul Warding, Renewed Hope, Divine Aegis and Inspiration all come from client text; structural feasibility: high: allocation passes talent_check; the loop needs no unverified spell; speculative interactions: medium: Penance tick behavior with Renewed Hope and the real cadence under latency are untested.

#### Professions

- **Tailoring** (`crafting_convenience`): Cloak Embroidery (spell power or Stamina) on your own cloak and caster cloth sets; whether embroidery is tailor-only in Forever is [Unknown].
- **Enchanting** (`profession_exclusive`): Ring enchants. [Interpretation] by analogy with later expansions they are enchanter-only; Forever exclusivity is unverified.

#### Equipment

- **Weapons:** One-hand mace or dagger with off-hand, plus a wand; a staff is fine while leveling.
- **Stats:** Intellect, +healing, Stamina, then spell crit (feeds Divine Aegis and Inspiration).
- **Essential:** Nothing rare; dungeon-blue healing cloth.
- **Consumables:** Standard mana potions and drinks.
- **Affordable path:** Quest and dungeon healing gear; crafted Tailoring cloth.
- **Aspirational:** Crit-heavy healing set pieces from five-player dungeons.

#### Community blind spot

- **Conventional priority:** Holy 31 Spiritual Healing healer that shields once per pull and then casts Greater Heal.
- **This build prioritizes:** The shield is the main heal, re-cast every few seconds by shortening Weakened Soul, and the in-between heals are chosen for their Renewed Hope crit.
- **Where it may win:** One tank or one flag carrier taking steady damage; burst windows where absorbs before damage matter.
- **Where the conventional build stays better:** Spread party damage, large pulls with many hurt players.
- **Similar ideas known:** Later-expansion Discipline play is shield-centric, but Forever's Renewed Hope plus Soul Warding is a different, Forever-specific rule set. No Forever guide was checked. Community: no search performed.
- **Why it may be overlooked:** Renewed Hope's Weakened Soul reduction looks like a minor rider on a crit talent, and Soul Warding's cooldown cut exactly cancelling the shield cooldown is only visible with the client spell text.

#### Novelty assessment

H2P-PRI-003 also takes Divine Aegis but its engine is Eureka!/Litany cost alternation on a Gnome; H2P-PRI-001 is Power in Light offense plus Litany. Neither uses Renewed Hope, and none of the catalog notices that Soul Warding's -4 sec equals Power Word: Shield's 4 sec base cooldown. Merges Phase A Aegis Crit Lantern and Phase C Soulclock Warden and Overture Broker (Power Infusion handoff becomes a secondary tool).

#### Personal recommendation

Becomes distinct at 35 when Renewed Hope is full; worth playing as Howl Cipher's main dungeon and battleground healer spec. Try it first on a warrior tank in a normal five-player dungeon and count how often the shield goes back up.

#### Open questions

- Does each Penance tick or only the cast count for Renewed Hope's Weakened Soul reduction and crit?
- Do Divine Aegis and Inspiration both trigger from the same crit heal?
- Can Power Infusion be cast on other players (client text says 'the target', 30 yd range, suggesting yes)?
- Does Divine Aegis stack with itself or refresh?

### C1-PRI-002: Mending Detonator

**Night Elf Priest** · stacked-pull group healer with Holy Nova as both damage and Prayer of Mending trigger · Novelty: `genuine_new_discovery` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A blind + Phase C directed) + Claude Opus 5.5 synthesis agent

- **Environments:** five-player dungeons, solo questing, sustained grinding, battlegrounds
- **Primary objective:** Fire Prayer of Mending when the party is stacked, by detonating it with a Holy Nova heal, so one spell becomes a guaranteed multi-target chain while the same Nova damages the pack.
- **Related historical builds:** CA-PRI-HOLY-NOVA-MELEE, CA-PRI-PREARMED-ESCORT, H1-PRI-002, H1-PRI-003 — Prayer of Mending fires on damage taken OR non-periodic healing received; Holy Nova is a non-periodic party heal, so the priest chooses when and where the chain starts.

#### Why Claude chose it

This answers the main request: a real five-player healer that is not slow solo. The healing core is Holy 31 with Prayer of Mending, Spiritual Healing and Inspiration. The solo core uses the same buttons: Holy Fire's ticks can make Holy Nova free (Searing Light), Holy Nova hits every enemy in a Holy Reach-enlarged radius with no threat, Divine Fury makes Smite 2.0 sec, and Power in Light adds damage to Smite after Holy Fire. Night Elf Starshards adds a large Arcane channel on a 30 sec cooldown for single targets. Wand Specialization covers the mana-free part of each fight. The assumption challenged is that Prayer of Mending is set-and-forget, with the enemy choosing when it fires.

#### Talent architecture

- **Split:** 20 Discipline / 31 Holy / 0 Shadow (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Power in Light | Discipline | 3/5 | supporting | Smite +6% after Holy Fire, which you cast anyway for Searing Light |
| Twin Disciplines | Discipline | 5/5 | required | +5% to Holy Nova, PoM, Renew, SW:P |
| Wand Specialization | Discipline | 2/2 | supporting | +25% wand damage for mana-free solo finishing |
| Mental Agility | Discipline | 3/3 | required | -10% on Smite, Holy Fire and every instant (Nova, PoM, Renew) |
| Inner Focus | Discipline | 1/1 | required | free full-cost Holy Nova or Prayer of Healing detonation |
| Meditation | Discipline | 3/3 | required | 50% regen while casting |
| Improved Power Word: Shield | Discipline | 3/3 | supporting | stronger tank and self shield |
| Holy Specialization | Holy | 5/5 | required | +5% Holy crit: Inspiration triggers and Smite crits |
| Twilight Focus | Holy | 1/3 | filler | row gate; slight pushback protection |
| Divine Fury | Holy | 5/5 | required | Smite, Holy Fire, Heal, Greater Heal 0.5 sec faster; Searing Light prerequisite |
| Holy Nova | Holy | 1/1 | required | the detonator and the solo AoE |
| Inspiration | Holy | 3/3 | required | crit heals (Nova, PoM, PoH) give +25% armor for 15 sec |
| Searing Light | Holy | 2/2 | required | +5% Holy damage; Holy Fire ticks can make the next Nova free |
| Holy Reach | Holy | 2/2 | required | +20% Nova and Prayer of Healing radius; +20% Smite/Holy Fire range |
| Improved Healing | Holy | 3/3 | required | -15% on Heal, Greater Heal, Penance, PoM |
| Spirit of Redemption | Holy | 1/1 | filler | prerequisite for Prayer of Mending |
| Spiritual Guidance | Holy | 4/5 | supporting | Spirit adds healing and some spell damage |
| Spiritual Healing | Holy | 3/3 | required | +10% healing |
| Prayer of Mending | Holy | 1/1 | required | the charge being detonated |

**Optional substitutions:** Wand Specialization 2 -> Mental Strength 2 for a dungeon-only character.; Holy Specialization 5 -> Blessed Recovery 3 + Twilight Focus 3 (dropping Inspiration's main feed) for battleground node fights where you get hit a lot.; Power in Light 3 -> Silent Resolve 3 if Prayer of Healing threat pulls adds onto you.

**Leveling milestones:**

- Level 19: First 10 Discipline points: Twin Disciplines, Wand Specialization, Power in Light for fast early solo; then Holy
- Level 29: Holy Nova (Holy 10)
- Level 38: Searing Light and Holy Reach: Holy Fire -> free Nova AoE solo loop is on
- Level 50: Prayer of Mending (Holy 31 reached): detonation loop starts
- Level 60: Discipline side completes: Mental Agility, Inner Focus, Meditation, Improved PW:S

#### Defining mechanical engine

- **Loop:** Dungeon: pre-pull Prayer of Mending on the tank -> pull -> when the melee and casters are stacked within the Holy Reach-enlarged Nova radius, Holy Nova: it damages the pack, heals the party (non-periodic), and triggers PoM on its holder, which jumps up to 5 times within 20 yd while everyone is close. Crits on Nova, PoM jumps or Prayer of Healing grant Inspiration armor. Holy Fire on the kill target keeps Searing Light procs coming. Prayer of Healing (hits pets in Forever) for heavy spread damage. Solo: Holy Fire -> Smite (Power in Light) -> Starshards on cooldown -> wand; on packs, round them up and Holy Nova (free when Searing Light procs).
- **Resource engine:** Holy Nova costs 750 mana at rank 6, so detonations are deliberate, not spam: Searing Light procs and Inner Focus provide free ones, Mental Agility discounts the rest, and PoM itself (390 mana, 10 sec cooldown) is cheap per healed target. Wand and Meditation cover solo downtime.
- **How the pieces reinforce each other:** Holy Fire serves three roles: Power in Light enabler, Searing Light proc source and a damage-over-time. Holy Reach enlarges both the Nova damage radius and the heal radius, and Holy Specialization raises crit for Smite and for Inspiration triggers. Prayer of Mending is the only multi-target heal that keeps paying after cast, and the Nova makes it pay at the best moment. Elune's Light (+10% crit for 15 sec) layered onto a stacked-pull detonation spreads Inspiration armor widely.
- **What interrupts it:** Holy Nova is point-blank 10 yd (+20%), so the priest stands in melee range of the pack; it heals only party members (not pets is [Unknown]). Whether a Nova-triggered PoM jumps immediately or is consumed is [Unknown]. Ranged-heavy pulls lose the stacking benefit. Nova breaks Shackle/Sap/Polymorph crowd control.

#### Potential advantage

[Interpretation] Lets one Holy priest do group healing and pack damage in the same global cooldown on stacked pulls, while the solo spec is the same talents with no respec. Likely the least slow solo of the dedicated group healers.

#### Trade-offs

No Divine Aegis or Renewed Hope, so tank burst is handled by raw heals; standing in Nova range on dangerous pulls is risky. Mana-hungry if Nova is used without procs. Single-target solo damage is moderate, carried by Holy Fire, Smite and Starshards.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Strong potential | Holy Fire -> Smite with Power in Light, Starshards, free Novas on packs, wand finishing |
| solo elites | Moderate potential | single-target damage is moderate; Inspiration self crit heals help survive |
| sustained grinding | Strong potential | pack pulls with Searing Light free Novas and no-threat AoE |
| dungeons | Strong potential | designed for stacked melee pulls; PoM chains plus Prayer of Healing |
| healing | Strong potential | Holy 31 with Spiritual Healing and two multi-target engines |
| tanking | Not applicable | not a tank |
| world pvp | Moderate potential | Nova reveals and damages nearby enemies; fragile in melee range |
| battlegrounds | Strong potential | node defense with clustered allies is a natural detonation spot |
| exploration | Moderate potential | no specific exploration tools |
| resource efficiency | Moderate potential | Nova is expensive without procs; PoM and wand are efficient |
| survivability | Moderate potential | Inspiration armor and shields; no Blessed Recovery |
| equipment accessibility | Strong potential | Intellect, Spirit and +healing cloth from any source |

**Confidence:** documented mechanics: high: PoM's 'take damage or receive non-periodic healing' trigger, Holy Nova's party heal, Searing Light, Holy Reach are client text; structural feasibility: high: allocation passes talent_check; speculative interactions: medium: Nova-triggered PoM jump timing and whether Nova counts as 'non-periodic healing' need one in-game test.

#### Professions

- **Alchemy** (`profession_exclusive`): Mixology (longer, stronger elixirs and flasks for the alchemist) and the upgradeable Philosopher's Stone with bonus potion healing; both are alchemist-side benefits per the grounding.
- **Herbalism** (`economic`): Supplies Alchemy; gathering while solo questing.

#### Equipment

- **Weapons:** Staff or one-hand mace with off-hand, plus a wand (Wand Specialization).
- **Stats:** Intellect, Spirit (Spiritual Guidance), +healing, spell crit.
- **Essential:** A decent wand for solo play.
- **Consumables:** Mana potions for Nova-heavy pulls.
- **Affordable path:** Quest and dungeon cloth; any blue wand.
- **Aspirational:** Five-player dungeon healing sets.

#### Community blind spot

- **Conventional priority:** Pre-place PoM on the tank and let enemy damage decide the bounces.
- **This build prioritizes:** The healer pulls the PoM trigger at the moment the party is stacked, using the same Nova that damages the pack.
- **Where it may win:** Melee-stacked trash packs in dungeons, battleground node fights with clustered defenders.
- **Where the conventional build stays better:** Spread-out fights, ranged pulls, crowd-control-heavy pulls.
- **Similar ideas known:** Holy Nova AoE leveling is a known classic pattern; Nova as a PoM trigger was not found in the catalog. Community: no search performed.
- **Why it may be overlooked:** PoM did not exist alongside a Holy Nova of this kind in classic, and the trigger text 'or receive non-periodic healing' reads like a detail rather than a control input.

#### Novelty assessment

H1-PRI-002 uses PoM inside a Litany alternation and H1-PRI-003 uses point-blank Holy Nova as damage; neither uses Nova's heal as the PoM trigger, and neither adds Inspiration crit armor through PoM and Prayer of Healing. Merges Phase C Mending Detonator, Bastion Chorus (Inspiration armor across a party including pets, since Forever's Prayer of Healing hits pets) and Kennel Chaplain (pet healing), and Phase A Corona Brawler (Searing Light Nova).

#### Personal recommendation

Fun from level 34 as a Holy Fire/Nova AoE leveler; becomes the group healer at 40. The best answer for Howl Cipher if dungeon healing and solo questing must share one spec without respec.

#### Open questions

- Does a Holy Nova heal on the PoM holder trigger PoM (non-periodic healing) and does the jump happen immediately?
- Does Holy Nova heal party pets the way Forever's Prayer of Healing does?
- Does Inspiration trigger from PoM heals (they are non-periodic)?

### C1-PRI-003: Moonwake Sexton

**Night Elf Priest** · form-free Spirit economy hybrid: shadow-lite solo, Holy healer in groups · Novelty: `substantial_evolution` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A blind + Phase C directed) + Claude Opus 5.5 synthesis agent

- **Environments:** five-player dungeons, solo questing, sustained grinding, solo elites
- **Primary objective:** Turn any party member's kill into the healer's Spirit Tap by keeping Vampiric Embrace on the next enemy to die, and convert that Spirit into healing through Spiritual Guidance while Dark Inspiration lifts the whole party's Spirit.
- **Related historical builds:** H2P-PRI-002, CA-PRI-PARTY-SPIRIT, CA-PRI-WAND-SPIRITTAP — Phase D cross-model synthesis: Claude's Grave Lantern Sexton engine (Vampiric Embrace death clause on Spirit Tap feeding Spiritual Guidance) combined with Hydrogen H2P-PRI-002's Dark Inspiration party-Spirit engine, with Shadowform removed so healing stays available.

#### Why Claude chose it

Forever's Spirit Tap text has a second trigger: 'or when an enemy afflicted by your Vampiric Embrace dies'. In a group the healer rarely lands killing blows, so classic Spirit Tap was useless for healers; this clause makes it a group-kill reward. Spiritual Guidance turns 25% of Spirit into healing and 8% into spell damage, so a +100% Spirit spike for 15 sec is a heal-power spike, and Spirit Tap also gives 50% casting regen. Dark Inspiration (+15% Spirit to you and the party for 10 sec on Mind Blast or a full Mind Flay) is H2P-PRI-002's engine; it now feeds the same Spiritual Guidance. Solo, the build plays like a light Shadow priest (SW:P, Mind Blast, Mind Flay slow, Starshards, wand) with Spirit Tap on its own kills and Vampiric Embrace's doubled self-healing. The assumption challenged is that Shadow investment ends in Shadowform and locks out healing.

#### Talent architecture

- **Split:** 0 Discipline / 29 Holy / 22 Shadow (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Spirit Tap | Shadow | 5/5 | required | +100% Spirit 15 sec on kills or when your VE target dies; 50% regen while casting |
| Shadow Focus | Shadow | 2/5 | filler | row gate; slight Shadow hit |
| Improved Shadow Word: Pain | Shadow | 2/2 | supporting | +6 sec SW:P for solo |
| Improved Mind Blast | Shadow | 3/5 | required | shorter Mind Blast cooldown: more Dark Inspiration triggers |
| Mind Flay | Shadow | 1/1 | required | full channel triggers Dark Inspiration; 50% slow solo |
| Improved Mind Flay | Shadow | 2/2 | supporting | later ticks hit harder; solo damage |
| Vampiric Embrace | Shadow | 1/1 | required | the Spirit Tap death trigger; party healing from Shadow damage |
| Dark Inspiration | Shadow | 5/5 | required | +15% Spirit for you and the party for 10 sec |
| Silence | Shadow | 1/1 | supporting | interrupt caster mobs; row 5 utility |
| Twilight Focus | Holy | 3/3 | supporting | heals keep cast time when hit |
| Improved Renew | Holy | 3/3 | supporting | +15% Renew |
| Divine Fury | Holy | 5/5 | required | Heal and Greater Heal 0.5 sec faster; the main Spirit-scaled heals |
| Holy Nova | Holy | 1/1 | filler | row gate; emergency party top-up |
| Blessed Recovery | Holy | 3/3 | supporting | solo-elite survival after big hits |
| Improved Healing | Holy | 3/3 | required | -15% on Heal, Greater Heal, PoM |
| Holy Binding | Holy | 1/1 | supporting | Flash Heal on others heals you for 50% |
| Holy Reach | Holy | 1/2 | filler | row gate; +10% Smite/Holy Fire range |
| Spiritual Guidance | Holy | 5/5 | required | 25% of Spirit to healing, 8% to spell damage |
| Spirit of Redemption | Holy | 1/1 | supporting | post-death free heals to finish a wipe-saving pull |
| Spiritual Healing | Holy | 3/3 | required | +10% healing |

**Optional substitutions:** Silence -> Devouring Contagion 1 for more solo pack damage (Devouring Plague is baseline at 20).; Holy Reach 1 -> Searing Light needs 2; instead consider Inspiration at row 3 by moving Blessed Recovery points if you mainly heal dungeons.; Improved Shadow Word: Pain -> Shadow Reach 2 for battleground range.

**Leveling milestones:**

- Level 14: Spirit Tap 5/5: classic-style kill regen solo
- Level 20: Fear Ward and Devouring Plague baseline
- Level 24: Mind Flay and Improved Mind Flay (Shadow-first order)
- Level 25: Vampiric Embrace (Shadow 16th point): the group-kill Spirit Tap trigger is on
- Level 30: Dark Inspiration 5/5: party Spirit engine on; Divine Spirit baseline
- Level 31: Silence (Shadow 22 done); begin Holy
- Level 60: Holy 29: Spiritual Guidance and Spiritual Healing convert the Spirit spikes into healing

#### Defining mechanical engine

- **Loop:** Dungeon: Vampiric Embrace (30 sec cooldown, 30 sec duration) on the kill target the tank is focusing -> Mind Blast once for Dark Inspiration (+15% party Spirit, 10 sec) -> heal with Renew, Heal, Greater Heal, Flash Heal -> when the VE target dies to anyone, Spirit Tap: +100% Spirit for 15 sec and 50% regen while casting -> spend that window on Greater Heals and Prayer of Healing, scaled by Spiritual Guidance -> re-apply VE to the next kill target when its cooldown returns. Solo: SW:P -> Mind Blast -> Starshards -> Mind Flay (slow) -> wand; VE on tough mobs for doubled self-healing; Spirit Tap after each kill carries regen into the next pull.
- **Resource engine:** Spirit is the resource. Spirit Tap doubles it after group or solo kills, Dark Inspiration adds 15%, Divine Spirit is baseline. High Spirit means both mana regen (with 50% while casting during Spirit Tap) and more healing through Spiritual Guidance.
- **How the pieces reinforce each other:** VE does three jobs: party healing from your Shadow damage, the Spirit Tap trigger in groups and doubled self-healing solo. Mind Blast and Mind Flay are both the solo damage and the Dark Inspiration triggers. Spiritual Guidance makes Spirit a throughput stat, so every regen buff is also a healing buff. Elune's Light can be saved for a Spirit Tap window to stack crit on boosted heals.
- **What interrupts it:** VE has a 30 sec cooldown, so only one Spirit Tap trigger per ~30 sec in groups (plus your own kills). Mind Blast causes high threat, so it should be cast early on the tank's target, not mid-pull. Dark Inspiration needs Mind Blast or a full Mind Flay channel, which is healing time lost. No shields talents, no Divine Aegis; tank burst relies on Greater Heal.

#### Potential advantage

[Interpretation] The group's kills fund the healer's mana and heal size, and the party gets Spirit too, so dungeon runs need fewer drink breaks. Solo, it levels like a Shadow priest without Shadowform's healing lockout.

#### Trade-offs

Neither the strongest healer nor the strongest Shadow damage dealer: no Shadowform, no Darkness, no Divine Aegis. The engine requires judgment about which enemy dies next. Interesting and likely solid, not a ceiling build.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Strong potential | SW:P, Mind Blast, Mind Flay, Starshards and Spirit Tap kill regen; heals available any time |
| solo elites | Moderate potential | VE doubled self-healing and Blessed Recovery; damage is mid |
| sustained grinding | Strong potential | Spirit Tap chains with VE healing keep downtime low |
| dungeons | Strong potential | healer whose mana and heal size scale with the party's kills; party Spirit gift |
| healing | Moderate potential | Spiritual Guidance and Spiritual Healing, but no shield or absorb talents |
| tanking | Not applicable | not a tank |
| world pvp | Moderate potential | Silence, Mind Flay slow and heals; Spirit Tap on honorable kills |
| battlegrounds | Moderate potential | VE party healing plus off-healing; no strong control kit |
| exploration | Moderate potential | self-sufficient regen |
| resource efficiency | Strong potential | two Spirit multipliers and casting regen during Spirit Tap |
| survivability | Moderate potential | VE self-healing doubled, Blessed Recovery, Spirit of Redemption |
| equipment accessibility | Exceptional potential | Spirit and Intellect cloth is the cheapest gear in the game |

**Confidence:** documented mechanics: high: Spirit Tap's VE death clause, VE 30 sec cooldown, Dark Inspiration, Spiritual Guidance are client text; structural feasibility: high: allocation passes talent_check; no Shadowform so heals stay available; speculative interactions: medium: whether Spirit Tap's VE clause fires when another player lands the killing blow on an XP-less mob, and whether Spiritual Guidance updates dynamically.

#### Professions

- **Tailoring** (`crafting_convenience`): Cloth Scavenging (extra humanoid cloth) and Spirit/Intellect cloth crafting for your own gear; Cloak Embroidery. Exclusivity [Unknown].
- **Enchanting** (`profession_exclusive`): Disenchant scavenged-cloth crafts and ring enchants; ring enchant exclusivity [Interpretation].

#### Equipment

- **Weapons:** Staff (Spirit and Intellect) plus a wand.
- **Stats:** Spirit first, then Intellect and +healing.
- **Essential:** Nothing rare; Spirit cloth from quests.
- **Consumables:** Spirit food is a natural fit.
- **Affordable path:** Crafted Tailoring Spirit cloth.
- **Aspirational:** Dungeon healer cloth with Spirit.

#### Community blind spot

- **Conventional priority:** Spirit Tap is a solo leveling talent dropped at 60; dungeon healers avoid Shadow.
- **This build prioritizes:** Spirit Tap is a group talent through VE, and Dark Inspiration feeds a Holy healer's Spirit scaling.
- **Where it may win:** Five-player dungeons with steady kills; long solo grinding sessions.
- **Where the conventional build stays better:** Hard single-target boss healing where shields and Divine Aegis matter more.
- **Similar ideas known:** H2P-PRI-002 uses Dark Inspiration under Shadowform; the VE-death Spirit Tap clause is Forever-specific and not in the catalog. Community: no search performed.
- **Why it may be overlooked:** The VE clause sits at the end of a row-1 talent's tooltip that most players read as 'regen on killing blow'.

#### Novelty assessment

H2P-PRI-002 is a Shadowform DPS (healing blocked) whose Spirit gift is a side effect of damage; Grave Lantern Sexton (Phase C) was Human and had no party Spirit. Here Dark Inspiration feeds both the party's regen and the priest's own Spiritual Guidance, and Spirit Tap fires on kills the priest did not land. Neither source explored a Spirit-scaled healer that gets its Spirit spikes from the group's kills.

#### Personal recommendation

Plays well from level 14 (Spirit Tap) and becomes the hybrid at 30 with Vampiric Embrace. Recommended if Howl Cipher wants one spec that quests like a Shadow priest and heals dungeons without Shadowform's lockout.

#### Open questions

- Does the VE death clause require the mob to be 'non-trivial' (grant XP), like the killing-blow clause?
- Can VE be on several enemies at once (30 sec duration equals the cooldown, so probably one at a time)?
- Does Spiritual Guidance read current Spirit dynamically during Spirit Tap?

### C1-PRI-004: Counterspy Relay

**Night Elf Priest** · enemy-resource denial: strip buffs, burn mana, borrow bodies · Novelty: `genuine_new_discovery` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A blind + Phase C directed) + Claude Opus 5.5 synthesis agent

- **Environments:** battlegrounds, world PvP, five-player dungeons, solo elites
- **Primary objective:** Win fights by removing the enemy's resources (buffs, shields, mana, allies) rather than out-damaging or out-healing them, while keeping heals available because Shadowform is skipped.
- **Related historical builds:** CA-PRI-DISPEL-DENIAL, CA-PRI-MIND-CONTROL, H1-PRI-004, H2P-PRI-002 — Offensive Dispel Magic, Mana Burn, Silence and Mind Control are one engine aimed at the enemy's resource pool; none of the H1/H2P priest builds use any of them as the core.

#### Why Claude chose it

The client text gives the levers: Dispel Magic rank 2 removes 2 beneficial spells from an enemy (instant, Holy school, so Mental Agility discounts it), Mana Burn is Shadow school with a 3 sec cast that Improved Mana Burn cuts to 2 sec, Silence silences for 5 sec, and Mind Control borrows a humanoid up to level 64 for up to a minute. Shadow Focus raises hit for the Shadow ones, Shadow Reach extends their range, Silent Resolve and Martyrdom keep the priest casting under pressure, and Blackout adds stun procs to all Shadow damage. Shadowform is skipped deliberately: at Shadow 30 the priest keeps every heal, so the build is also battleground support. Night Elf Shadowmeld gives the opener, Starshards is an Arcane channel that bypasses Shadow resistance, and Elune's Grace blunts melee that reaches you. The assumption challenged is that offensive dispel and Mind Control are filler.

#### Talent architecture

- **Split:** 21 Discipline / 0 Holy / 30 Shadow (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Blackout | Shadow | 5/5 | required | 10% stun chance on Shadow damage; also gates Improved Psychic Scream |
| Shadow Focus | Shadow | 5/5 | required | +5% hit on Mind Control, Silence, Mana Burn, SW:P |
| Improved Shadow Word: Pain | Shadow | 2/2 | supporting | longer SW:P keeps Blackout rolling |
| Shadow Reach | Shadow | 2/2 | required | +20% range on offensive Shadow spells: Silence, Mana Burn, Mind Control [Interpretation] |
| Improved Mind Blast | Shadow | 1/5 | filler | row gate |
| Mind Flay | Shadow | 1/1 | required | slow and Blackout rolls |
| Improved Mind Flay | Shadow | 2/2 | supporting | ramp on Mind Flay ticks |
| Vampiric Embrace | Shadow | 1/1 | supporting | party healing from Shadow damage in battlegrounds |
| Shadow Weaving | Shadow | 3/3 | supporting | Shadow damage stacks; row 4 gate for Silence |
| Silence | Shadow | 1/1 | required | 5 sec silence on healers and casters |
| Devouring Contagion | Shadow | 2/2 | supporting | half-cost Devouring Plague (baseline in Forever) |
| Early Demise | Shadow | 2/2 | supporting | SW:Death +30% crit below 20%: the closer once the target is stripped |
| Darkness | Shadow | 3/5 | filler | +6% Shadow damage |
| Twin Disciplines | Discipline | 5/5 | supporting | +5% instants: SW:P, DP, SW:Death, shields, Renew |
| Silent Resolve | Discipline | 3/3 | required | -15% stun, fear and silence duration; -30% threat |
| Martyrdom | Discipline | 2/2 | required | crits taken give Focused Casting: no pushback on Mana Burn or Mind Control casts |
| Mental Agility | Discipline | 3/3 | required | -10% on instants: Dispel Magic, Silence, SW:P, shields |
| Inner Focus | Discipline | 1/1 | supporting | free Mind Control (750 mana) or free crit SW:Death |
| Improved Power Word: Shield | Discipline | 3/3 | supporting | shield also stops spell interruption while it holds |
| Meditation | Discipline | 1/3 | filler | row 4 gate |
| Improved Mana Burn | Discipline | 2/2 | required | Mana Burn cast 1.0 sec faster |
| Soul Warding | Discipline | 1/1 | supporting | cooldown-free shield, -15% cost |

**Optional substitutions:** Improved Mana Burn 2 -> Improved Inner Fire 2 if you mostly face melee, not casters.; Darkness 3 -> Shadow Weaving is already 3/3; alternative is Spirit Tap 3 for solo regen (moves row-1 points; recheck gates).; Blackout 5 and the stun theme can be traded for Spirit Tap 5 in PvE, but Improved Psychic Scream is not taken here.

**Leveling milestones:**

- Level 18: Dispel Magic trained; Mind Control earlier; offensive dispel opener usable from Shadowmeld
- Level 20: Fear Ward baseline: pre-ward against warlocks and priests
- Level 25: Shadow Focus and Blackout complete
- Level 30: Vampiric Embrace and Shadow Weaving
- Level 32: Silence (Shadow 22) and Shadow Word: Death baseline
- Level 40: Early Demise; Shadow side complete at 39
- Level 60: Discipline 21: Martyrdom, Mental Agility, Improved Mana Burn, Soul Warding

#### Defining mechanical engine

- **Loop:** PvP: Fear Ward self -> Shadowmeld near the enemy healer -> Dispel Magic (strip 2 buffs: shield, Renew, Blessing) -> Silence -> SW:P and Devouring Plague (Blackout rolls) -> Mana Burn while Silence holds, protected by your shield and Martyrdom -> Starshards or Mind Flay -> SW:Death below 20% with Early Demise. Off-target support: Dispel Magic on allies, shield, Flash Heal. Dungeon: Mind Control a caster in a humanoid pack so its allies attack it, Dispel buffs off buffed casters, Silence the healer mob; release into Psychic Scream if needed. Solo elites: Mind Control one humanoid elite of a pair and let them fight.
- **Resource engine:** The tracked resource is the enemy's: their buffs, their mana and their allies. Your mana goes to cheap instants (Mental Agility) and a few 2 sec Mana Burns; Inner Focus covers a Mind Control.
- **How the pieces reinforce each other:** Silence and Mana Burn compound (a silenced healer cannot spend mana to stop the burn). Dispel removes the shields and HoTs that would absorb the SW:Death closer. Shadow Focus and Shadow Reach improve all the denial spells at once. Martyrdom and PW:S both prevent cast interruption, protecting the cast-time pieces (Mana Burn, Mind Control).
- **What interrupts it:** Mana Burn's damage (0.5 per mana) is weak against low-mana targets; useless against warriors and rogues. Mind Control is a 3 sec cast and leaves you defenceless while channeling. Without Shadowform, Shadow damage is moderate. Offensive dispel cost (18% of base mana) adds up.

#### Potential advantage

[Interpretation] Against enemy healers and caster mobs, it removes the thing that would win the fight, which a pure damage build cannot do. In dungeons Mind Control turns caster packs into self-damaging packs.

#### Trade-offs

Weak against melee classes and against mobs that are not humanoid or not buffed. Lower raw damage than a Shadowform build. Interesting and strong in its niche (healer hunting, caster dungeons), limited outside it.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Moderate potential | SW:P, Mind Flay, Starshards, Blackout stuns; Mind Control on humanoid pairs |
| solo elites | Situational potential | strong against humanoid elite groups through Mind Control; poor against beasts |
| sustained grinding | Moderate potential | no Spirit Tap; Blackout helps |
| dungeons | Moderate potential | caster-pack control and dispel; not a main healer or main DPS |
| healing | Situational potential | all heals available, no healing talents beyond shield ones |
| tanking | Not applicable | not a tank |
| world pvp | Strong potential | Shadowmeld opener, dispel, Silence, Mana Burn, Fear Ward; built for healer and caster duels |
| battlegrounds | Strong potential | healer hunting, offensive dispel of enemy buffs, Mind Control off ledges |
| exploration | Moderate potential | no specific tools |
| resource efficiency | Moderate potential | cheap instants, but Mana Burn and dispel are pricey |
| survivability | Moderate potential | Silent Resolve, shields, Elune's Grace; cloth without Shadowform's -15% physical |
| equipment accessibility | Strong potential | spell hit and Intellect cloth |

**Confidence:** documented mechanics: high: Dispel Magic rank 2 text, Mana Burn Shadow school, Silence, Mind Control limits and Improved Mana Burn are client text; structural feasibility: high: allocation passes talent_check; speculative interactions: medium: Shadow Reach applying to Mind Control and Mana Burn as 'offensive Shadow spells' is [Interpretation].

#### Professions

- **Engineering** (`profession_exclusive`): Engineer-only tinkers and gadgets per the grounding; in classic the Gnomish Mind Control Cap needs Engineering to use, giving a second Mind Control channel ([Community] classic behavior, Forever unverified). Fits the hacking/counterspy theme.
- **Mining** (`economic`): Supplies Engineering parts.

#### Equipment

- **Weapons:** Staff or dagger plus off-hand, wand for retreating targets.
- **Stats:** Spell hit (denial spells must land), Stamina, Intellect.
- **Essential:** Some spell hit gear for PvP.
- **Consumables:** Mana potions for long healer fights.
- **Affordable path:** Quest cloth with hit; battleground reward gear.
- **Aspirational:** Hit and Stamina PvP sets.

#### Community blind spot

- **Conventional priority:** Shadowform Shadow priest that out-damages, or a Holy healer that out-heals.
- **This build prioritizes:** Neither: the priest targets the opponent's buffs, mana and allies, and keeps heals by stopping before Shadowform.
- **Where it may win:** Healer duels, caster-heavy battlegrounds, humanoid caster dungeons.
- **Where the conventional build stays better:** Against melee, beasts, elementals and undead (Mind Control is humanoid-only).
- **Similar ideas known:** Mana Burn and offensive dispel are known classic PvP tools; as the core of a no-Shadowform build they are not in the catalog. Community: no search performed.
- **Why it may be overlooked:** Shadow points usually go to Shadowform, and offensive dispel is seen as a utility press rather than an engine.

#### Novelty assessment

H1-PRI-004 and H2P-PRI-002 are Shadowform crit-burst builds. This merges Phase A Ward Breaker Counterspy, Null Auditor and Puppet Relay with Phase C Fearproof Arbiter (pre-emptive Fear Ward, now baseline) and Blackout Bell (Blackout stun density, Martyrdom channel protection), because their talent allocations converge on the same Shadow 30 / Discipline 21 shell.

#### Personal recommendation

Starts to feel distinct around 32 with Silence and SW:Death. Worth playing as Howl Cipher's world PvP and battleground spec for a player who enjoys outplaying rather than out-numbering; pick a different spec for dungeon healing.

#### Open questions

- Does Shadow Reach extend Mind Control and Mana Burn range?
- Does Blackout roll on periodic SW:P and Devouring Plague ticks or only on direct damage?
- Is the Gnomish Mind Control Cap in Forever and is it engineer-only?

### C1-PRI-005: Mooncourier

**Night Elf Priest** · self-shielding battleground flag carrier and bodyguard · Novelty: `genuine_new_discovery` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A blind + Phase C directed) + Claude Opus 5.5 synthesis agent

- **Environments:** battlegrounds, world PvP, solo elites, exploration
- **Primary objective:** Carry the flag or bodyguard the carrier by re-shielding yourself on a compressed Weakened Soul clock and turning every crit you take into pushback immunity and a heal-over-time.
- **Related historical builds:** CA-PRI-FLAG-CARRIER, CA-PRI-PREARMED-ESCORT, C1-PRI-001 — A priest flag carrier is a role no catalog build covers; its engine is Elune's Grace, Inner Fire charges, Martyrdom and Blessed Recovery converting incoming hits into resources.

#### Why Claude chose it

Night Elf Elune's Grace (client text: 50% less chance to be hit by melee and ranged for 15 sec or until missed 3 times) and Quickness's +2% movement and +1% dodge make the Night Elf priest the most evasive cloth carrier. Inner Fire charges are spent only on hits, so misses from Elune's Grace preserve the 20 base charges plus 12 from Improved Inner Fire. PW:S has no cooldown with Soul Warding and stops spell interruption while it holds; healing yourself while Weakened Soul is up shortens it by 5 sec (Renewed Hope). Crits taken trigger Martyrdom (no pushback, +20% interrupt resistance) and Blessed Recovery (25% of the hit healed over 6 sec). Holy Binding lets a bodyguard Flash Heal the carrier and heal itself for half. The assumption challenged is that cloth priests cannot carry objectives.

#### Talent architecture

- **Split:** 30 Discipline / 21 Holy / 0 Shadow (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Twin Disciplines | Discipline | 5/5 | required | +5% to self Renew and shield |
| Silent Resolve | Discipline | 3/3 | required | -15% stun, fear and silence duration |
| Martyrdom | Discipline | 2/2 | required | crits taken: 6 sec no pushback, +20% interrupt resistance |
| Improved Power Word: Shield | Discipline | 3/3 | required | +20% absorb; Soul Warding prerequisite |
| Meditation | Discipline | 3/3 | supporting | regen while casting on long carries |
| Inner Focus | Discipline | 1/1 | supporting | free crit Flash Heal on yourself in a pinch |
| Mental Agility | Discipline | 3/3 | required | -10% on every instant you cast while running |
| Soul Warding | Discipline | 1/1 | required | shield has no cooldown; Weakened Soul is the only limit |
| Improved Inner Fire | Discipline | 3/3 | required | +45% Inner Fire armor and +12 charges |
| Renewed Hope | Discipline | 5/5 | required | self heals cut your own Weakened Soul by 5 sec and gain +10% crit |
| Penance | Discipline | 1/1 | supporting | instant-start heal on the move-stop; Renewed Hope trigger |
| Twilight Focus | Holy | 3/3 | required | 70% chance not to lose cast time when hit |
| Improved Renew | Holy | 3/3 | supporting | +15% Renew while running |
| Spell Warding | Holy | 5/5 | required | -10% spell damage taken |
| Blessed Recovery | Holy | 3/3 | required | heals back 25% of big hits over 6 sec |
| Holy Nova | Holy | 1/1 | supporting | reveals and damages stealthed chasers; party top-up |
| Improved Healing | Holy | 3/3 | supporting | -15% on Penance and Heal |
| Holy Binding | Holy | 1/1 | required | bodyguard mode: Flash Heal the carrier, heal yourself 50% |
| Holy Reach | Holy | 2/2 | filler | row 4 completion; wider Nova radius |

**Optional substitutions:** Holy Reach 2 -> Inspiration 2 at row 3 for self armor on crit heals (keep Holy 15 before row 4).; Meditation 3 -> Improved Mana Burn 2 + 1 elsewhere for carrier duels against healers.

**Leveling milestones:**

- Level 20: Fear Ward baseline; Martyrdom and Silent Resolve
- Level 24: Soul Warding: cooldown-free self shield
- Level 30: Improved Inner Fire, Penance
- Level 39: Renewed Hope 5/5: self shield cadence engine on
- Level 60: Holy 21: Spell Warding, Blessed Recovery, Holy Binding

#### Defining mechanical engine

- **Loop:** Before contact: Inner Fire, Fear Ward, shield, Renew. Carrying: keep moving (Quickness), re-shield yourself whenever Weakened Soul ends; on a stop, Flash Heal or Penance yourself to cut Weakened Soul by 5 sec each and re-shield sooner. When melee catches you: Elune's Grace (misses do not eat Inner Fire charges), Psychic Scream, Levitate over drops. Crits taken give Martyrdom and Blessed Recovery automatically. Bodyguard mode: stay with the carrier, shield and Renew them, Flash Heal them (Holy Binding heals you), Holy Nova on stealthed chasers.
- **Resource engine:** Mana is spent on instants (Mental Agility, Soul Warding) while moving; incoming hits produce free value (Martyrdom, Blessed Recovery). Inner Fire charges are a visible durability clock.
- **How the pieces reinforce each other:** Elune's Grace's misses protect Inner Fire charges; Inner Fire armor reduces what hits; shields stop cast interruption so self heals land; Renewed Hope turns those self heals into faster shields. Silent Resolve and Fear Ward cover crowd control that would otherwise end the carry.
- **What interrupts it:** Battleground stealth or Shadowmeld likely drops a carried flag ([Community] classic behavior), so Shadowmeld is for bodyguard mode only. Damage output is low. Elune's Grace has a 5 min cooldown. Focused burst from several players still wins.

#### Potential advantage

[Interpretation] More self-sustaining under melee pressure than a conventional healer carrier, because shields recur and hits generate healing and pushback immunity. Better bodyguard than a pure healer because Holy Binding heals two people per Flash Heal.

#### Trade-offs

Little offense; slow solo leveling. Niche outside objective PvP. Interesting and fun for battleground-focused play, limited elsewhere.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Limited potential | low damage talents; relies on Smite, wand and Starshards |
| solo elites | Moderate potential | very hard to kill, slow to kill |
| sustained grinding | Limited potential | slow kills |
| dungeons | Moderate potential | competent off-healer; self-sufficient |
| healing | Moderate potential | shields and Holy Binding; no throughput talents |
| tanking | Not applicable | not a tank |
| world pvp | Moderate potential | hard to kill; can escort but not chase |
| battlegrounds | Strong potential | flag carrying and carrier bodyguarding are the design target |
| exploration | Moderate potential | survives hostile zones; Levitate and Quickness |
| resource efficiency | Strong potential | instants with stacked discounts; hits create free healing |
| survivability | Exceptional potential | cooldown-free self shield with compressed Weakened Soul, Inner Fire, Elune's Grace, Spell Warding, Blessed Recovery |
| equipment accessibility | Strong potential | Stamina and Intellect cloth; battleground rewards |

**Confidence:** documented mechanics: high: Elune's Grace, Inner Fire charges, PW:S text, Martyrdom, Blessed Recovery, Renewed Hope from client text; structural feasibility: high: allocation passes talent_check; speculative interactions: medium: real carry durability against coordinated teams is untested.

#### Professions

- **Leatherworking** (`crafting_convenience`): Speed saddles (mount speed for node rotation) and temporary bracer armor kits (Stamina); whether they are crafter-only is [Unknown].
- **Skinning** (`economic`): Feeds Leatherworking.

#### Equipment

- **Weapons:** Staff (Stamina) or mace and off-hand; wand.
- **Stats:** Stamina, armor, Intellect.
- **Essential:** Stamina cloth.
- **Consumables:** Healing potions (Alchemy not required).
- **Affordable path:** Battleground reward and quest gear.
- **Aspirational:** PvP Stamina sets.

#### Community blind spot

- **Conventional priority:** Druids and warriors carry flags; priests heal from behind.
- **This build prioritizes:** The priest carries or bodyguards, using a self shield loop and hit-triggered talents.
- **Where it may win:** Flag battlegrounds, objective escorts.
- **Where the conventional build stays better:** Anything needing speed bursts (no Sprint or Travel Form) or damage.
- **Similar ideas known:** Priest flag carrying is an occasional community curiosity; no Forever build was checked. Community: no search performed.
- **Why it may be overlooked:** Elune's Grace and Renewed Hope's self-use are not obvious carrier tools.

#### Novelty assessment

Phase A Mooncourier depended on an invented talent (Unbreakable Will); this legal version merges it with Phase C Flinch Ledger (crit-triggered Martyrdom plus Blessed Recovery bodyguard). It shares Renewed Hope and Soul Warding with C1-PRI-001, but there the shield target is a tank; here it is the priest, and the rest of the package (Martyrdom, Improved Inner Fire, Blessed Recovery, Spell Warding, Elune's Grace) is about absorbing hits rather than producing crit absorbs.

#### Personal recommendation

A battleground side spec for Howl Cipher rather than a main. Worth playing if battlegrounds become the main activity at 60.

#### Open questions

- Does Renewed Hope count heals the priest casts on itself?
- Does Elune's Grace's miss chance stack with Quickness dodge, and do dodges count toward its 3 misses?
- Does Shadowmeld or Levitate drop a carried flag in Forever?

### C1-PRI-006: Ossuary Ledger

**Night Elf Priest** · hit-tuned Holy damage priest with Shackle Undead lockdown · Novelty: `meaningful_variant` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A blind + Phase C directed) + Claude Opus 5.5 synthesis agent

- **Environments:** solo questing, solo elites, five-player dungeons, exploration
- **Primary objective:** Make Shackle Undead reliable enough to be the center of undead fights (Holy Precision hit, Inner Focus re-shackles) and kill the other target with Holy Fire and Smite from extended range.
- **Related historical builds:** H2P-PRI-001, H1-PRI-002, CA-PRI-DISC-SMITE, CA-PRI-MIND-CONTROL — The Smite/Holy Fire offense converges with the historical Power in Light families, but the Shackle Undead control layer (Holy school, so Holy Precision applies) is new.

#### Why Claude chose it

Shackle Undead is Holy school (client), 1.5 sec cast, up to 50 sec, broken by any damage, one target at a time. Holy Precision (+18% Holy hit at 3/3 per the sheet) raises the chance a shackle lands on a higher-level elite. The same talent raises Smite and Holy Fire hit, which also gets Divine Fury cast reduction, Searing Light and Power in Light damage, Holy Specialization crit and Holy Reach range. Undead-heavy Forever content (Plaguelands, Scholomance, Stratholme, Duskwood) is where this matters. Night Elf Starshards is Arcane, so it is the burst that undead with Holy resistance do not resist. The Holy 31 side still includes Spiritual Healing and Spirit of Redemption, so the build can back up a dungeon healer.

#### Talent architecture

- **Split:** 20 Discipline / 31 Holy / 0 Shadow (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Power in Light | Discipline | 5/5 | required | Smite +10% on targets with Holy Fire or SW:P |
| Holy Precision | Discipline | 3/3 | required | Holy hit for Shackle Undead, Smite and Holy Fire |
| Silent Resolve | Discipline | 3/3 | supporting | -30% threat; shorter stuns and fears from elites |
| Martyrdom | Discipline | 2/2 | supporting | crits taken: no pushback on re-shackle casts |
| Mental Strength | Discipline | 3/5 | filler | +6% Intellect |
| Mental Agility | Discipline | 3/3 | required | -10% Smite, Holy Fire and instants |
| Inner Focus | Discipline | 1/1 | required | free re-shackle or free crit Holy Fire |
| Twilight Focus | Holy | 3/3 | required | cast time protection for Shackle and Smite |
| Holy Specialization | Holy | 5/5 | required | +5% Holy crit |
| Divine Fury | Holy | 5/5 | required | Smite 2.0 sec, Holy Fire 3.0 sec |
| Spell Warding | Holy | 2/5 | filler | -4% spell damage taken; row gate |
| Blessed Recovery | Holy | 3/3 | supporting | solo elite survival |
| Searing Light | Holy | 2/2 | required | +5% Holy damage |
| Holy Reach | Holy | 2/2 | required | +20% Smite and Holy Fire range |
| Spiritual Guidance | Holy | 5/5 | supporting | Spirit to healing and some spell damage |
| Spirit of Redemption | Holy | 1/1 | supporting | dungeon insurance |
| Spiritual Healing | Holy | 3/3 | supporting | +10% healing for backup healing |

**Optional substitutions:** Mental Strength 3 -> Wand Specialization 2 + Twin Disciplines 1 for more solo uptime.; Spell Warding 2 -> Holy Nova 1 + Inspiration 1, accepting that Nova breaks shackles (use only when no shackle is up).

**Leveling milestones:**

- Level 14: Shackle Undead learned earlier; Power in Light and Holy Precision taken first
- Level 20: Mental Agility and Inner Focus (Discipline 10)
- Level 30: Holy: Divine Fury, Holy Specialization
- Level 40: Searing Light and Holy Reach: ranged Holy damage loop complete
- Level 60: Spiritual Guidance, Spirit of Redemption, Spiritual Healing

#### Defining mechanical engine

- **Loop:** Pair of undead: Shackle the more dangerous one (Inner Focus if mana is short) -> Holy Fire the other from Holy Reach range -> Smite (Power in Light) -> Starshards -> SW:P and wand at low health; never AoE while a shackle is up. When the shackle breaks or resists, re-shackle under Martyrdom/Twilight Focus protection. Non-undead: the same Holy Fire -> Smite -> Starshards loop. Dungeon: assigned Shackle on undead pulls, backup heals with Spiritual Healing.
- **Resource engine:** Hit chance is treated as mana: each resisted Shackle is 150 mana and a dangerous add loose, so Holy Precision is spent on reliability. Mental Agility discounts Smite and Holy Fire.
- **How the pieces reinforce each other:** Holy Precision, Holy Specialization, Searing Light, Divine Fury and Holy Reach all apply to the same Holy spells, so the control talent also powers the damage. Starshards fills the 30 sec burst slot independent of Holy resistance.
- **What interrupts it:** Only one shackle at a time; any damage breaks it, including group AoE. Undead focus makes it situational; outside undead content it is a familiar Smite priest. Forsaken players are probably not valid targets ([Interpretation]).

#### Potential advantage

[Interpretation] Turns undead elite pairs and undead dungeon pulls into one-at-a-time fights for a solo priest, with damage talents that double as control reliability.

#### Trade-offs

Situational by design; the Smite loop itself converges with existing builds. Not a strong main healer (no Improved Healing, PoM or Divine Aegis). Interesting but limited outside undead content.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Strong potential | Holy Fire -> Smite with full Power in Light, Divine Fury and Starshards |
| solo elites | Situational potential | strong against undead elite pairs via Shackle; ordinary otherwise |
| sustained grinding | Moderate potential | no Spirit Tap or AoE |
| dungeons | Situational potential | valued crowd control in undead dungeons; backup healer elsewhere |
| healing | Moderate potential | Spiritual Healing and Guidance, but no efficiency or group-heal talents |
| tanking | Not applicable | not a tank |
| world pvp | Limited potential | Shackle does not affect Alliance-side enemies; only Holy damage remains |
| battlegrounds | Limited potential | control layer unused against players |
| exploration | Situational potential | useful in undead-infested zones |
| resource efficiency | Moderate potential | discounted Smite and Holy Fire; fewer wasted Shackle casts |
| survivability | Moderate potential | Blessed Recovery, Martyrdom, Spirit of Redemption |
| equipment accessibility | Strong potential | spell damage and hit cloth |

**Confidence:** documented mechanics: high: Shackle Undead is Holy school, 50 sec, one target, broken by damage (client); Holy Precision affects Holy spells; structural feasibility: high: allocation passes talent_check; speculative interactions: medium: the share of Forever content that is undead is not measured.

#### Professions

- **Blacksmithing** (`profession_exclusive`): Portable Repair All on long undead dungeon and Plaguelands trips, and belt socket buckles; per the grounding these are Blacksmithing utilities. Whether others can use a portable repair is [Unknown].
- **Mining** (`economic`): Supplies Blacksmithing; Plaguelands nodes.

#### Equipment

- **Weapons:** One-hand mace and off-hand, wand.
- **Stats:** Spell damage, spell hit, Intellect.
- **Essential:** Nothing rare.
- **Consumables:** Standard.
- **Affordable path:** Quest cloth with spell damage.
- **Aspirational:** Dungeon spell damage cloth.

#### Community blind spot

- **Conventional priority:** Shackle Undead is a dungeon assignment button.
- **This build prioritizes:** Hit talents are bought to make Shackle the center of solo undead play.
- **Where it may win:** Plaguelands, Scholomance, Stratholme, undead elite quests.
- **Where the conventional build stays better:** Every non-undead situation.
- **Similar ideas known:** Shackle use in dungeons is standard; as a solo build focus it was not found. Community: no search performed.
- **Why it may be overlooked:** Hit is not usually considered a Holy priest stat.

#### Novelty assessment

H2P-PRI-001 and H1-PRI-002 use Power in Light offense with Penance and Litany; this one has no Penance, no Litany, adds Holy Precision for Shackle reliability and Holy Reach range kiting. Merges Phase C Ossuary Ledger and Quarantine Chaplain. Classified as a variant, not a new discovery, because the damage loop is familiar.

#### Personal recommendation

A situational spec for undead-heavy leveling (late 50s Plaguelands) and Scholomance/Stratholme runs. Interesting but limited; Mending Detonator is the better general choice.

#### Open questions

- Does Holy Precision affect Shackle Undead's chance to land?
- Does Shackle Undead work on Forsaken player characters in Forever?

### C1-SHA-001: Reel-Line Kiln

**Dwarf Shaman** · totem-reel pack controller with remote Fire Nova detonation · Novelty: `substantial_evolution` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A blind + Phase C directed) + Claude Opus 5.5 synthesis agent

- **Environments:** solo questing, sustained grinding, five-player dungeons, world PvP
- **Primary objective:** Use the Fire totem as a remote bomb you detonate with Fire Nova from up to 36 yd, and Totemic Call as the reel that pulls the whole kit (bomb, Earthbind, Stoneclaw, Healing Stream) back to your feet every 30 sec.
- **Related historical builds:** H1-SHA-005, H1-SHA-003, CA-SHA-TOTEM-RELOCATION, CA-SHA-FIRE-TOTEM-SOLO, CA-SHA-GADGET-LOCKDOWN — Phase D cross-model synthesis: Hydrogen's Totemic Trap-Lure Quartermaster (H1-SHA-005, totems projected onto snared targets) reversed into a legal engine where the target is brought to the totems, combined with Claude's Reel-Line Shepherd and Kiln Circle.

#### Why Claude chose it

Several Phase A ideas died with Totemic Projection. Reading the client notes again, Fire Nova is no longer a totem: it is an instant spell, 30 yd range, 10 sec cooldown, that explodes around wherever your Fire totem stands. That makes any Searing or Magma Totem a mine you can set off from range. Totemic Call then reverses the old Projection: it cannot send totems out, but it brings them all back to you. Put together, the shaman sets a kill spot, pulls or lures a pack into it, detonates from range, then reels the whole kit to a new spot in one cast. Elemental Reach adds 6 yd to Fire Nova, Trial by Fire takes 4 sec off its cooldown and extends Magma by 20 sec, Call of Flame adds 15% to fire totems and Fire Nova, Earthbound turns each fresh Earthbind into a 5 sec root, and Earth's Grasp makes Stoneclaw sturdier and Earthbind wider. Totemic Focus discounts both summoning and moving totems. The assumption challenged is that losing Projection killed totem terrain control; it only reversed its direction.

#### Talent architecture

- **Split:** 22 Elemental / 9 Enhancement / 20 Restoration (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Convection | Elemental | 5/5 | required | cheaper Flame/Frost/Earth Shock while the totems do the work |
| Concussion | Elemental | 1/5 | filler | gate point toward row 3 |
| Call of Flame | Elemental | 3/3 | required | +15% Fire totem and Fire Nova damage, +9 sec Flame Shock |
| Reverberation | Elemental | 2/5 | supporting | shorter shock cooldowns for Frost Shock on leakers |
| Elemental Focus | Elemental | 1/1 | supporting | clearcasting on Fire/Frost/Nature damage spells, Fire Nova included |
| Elemental Warding | Elemental | 3/3 | supporting | -10% Fire/Frost/Nature damage taken from caster packs |
| Trial by Fire | Elemental | 2/2 | required | Fire Nova -4 sec cooldown and +20%; Magma +20 sec |
| Earthbound | Elemental | 1/1 | required | fresh Earthbind cast roots everything nearby for 5 sec |
| Eye of the Storm | Elemental | 2/3 | filler | gate points to row 5; some bolt pushback protection |
| Elemental Reach | Elemental | 2/2 | required | +6 yd on Fire Nova: detonate the mine from further out |
| Earth's Grasp | Enhancement | 2/2 | required | +50% Stoneclaw health, +20% Earthbind radius |
| Ancestral Knowledge | Enhancement | 5/5 | supporting | +10% Intellect for a longer kiting fight |
| Guardian Totems | Enhancement | 2/2 | supporting | stronger Stoneskin; shorter Grounding cooldown in world PvP |
| Tidal Focus | Restoration | 5/5 | supporting | cheaper self heals between reels |
| Totemic Focus | Restoration | 5/5 | required | -25% cost on totems and spells that summon or move them (Totemic Call) |
| Natural Grace | Restoration | 3/3 | required | -15% spell threat so Fire Nova does not pull the pack off Stoneclaw |
| Mindfulness | Restoration | 2/3 | supporting | regen continues while casting |
| Healing Focus | Restoration | 2/3 | supporting | self Healing Wave survives hits |
| Restorative Totems | Restoration | 3/5 | supporting | Healing Stream +30% travels with the kit |

**Optional substitutions:** Swap Eye of the Storm for Elemental Alacrity 2 if you bolt more than you heal.; Drop Natural Grace for Healing Focus 3 if Stoneclaw turns out not to draw attacks in Forever.

**Leveling milestones:**

- Level 20: Call of the Elements and Totemic Recall; Totemic Focus being filled
- Level 22: Totemic Call learned: the reel turns on
- Level 30: Earthbound once 15 Elemental points are spent: every fresh Earthbind at the arrival point roots for 5 sec
- Level 32: Fire Nova rank 3 and Trial by Fire: detonation every 6 sec
- Level 40: Elemental Reach 2/2: detonate from about 36 yd

#### Defining mechanical engine

- **Loop:** Set a kill spot: Searing or Magma, Healing Stream, Earthbind not yet cast. Walk out, drop Stoneclaw at the pack edge (if it still draws attacks) or pull with Flame Shock. Run back past the kill spot; Fire Nova from range as they cross the Fire totem (blast within 10 yd of it). If the fight drifts, cast Totemic Call: the whole kit lands at your feet, then cast a fresh Earthbind so Earthbound roots everything for 5 sec, and Fire Nova again (6 sec cooldown). Frost Shock leakers. End with Totemic Recall for the 25% refund.
- **Resource engine:** Totem mana discounted 25% by Totemic Focus, including Totemic Call. Pace is set by Totemic Call (30 sec), Fire Nova (6 sec) and the short totem timers (Magma 40 sec with Trial by Fire, Stoneclaw 15, Earthbind 45), not by mana.
- **How the pieces reinforce each other:** Elemental Reach lets you detonate from outside melee; Natural Grace keeps your fire threat under Stoneclaw's; Earth's Grasp widens Earthbind so the root catches the whole pack; Stoneform covers the moment a pack reaches you; Elemental Warding shaves caster mobs' spells.
- **What interrupts it:** [Unknown] whether Stoneclaw draws attacks in Forever and whether mobs fighting a totem follow it after Totemic Call or reset. [Unknown] Earthbind's cooldown. Totemic Call moves all totems, so you cannot leave one behind and reel another. Fire Nova needs a living Fire totem in place. Indoor dungeon pulls leave little room to set a separate kill spot.

#### Potential advantage

[Interpretation] Turns totems into terrain again without Projection: the kill zone moves with you every 30 sec at a discount, and Fire Nova lets you damage a pack that never reaches you. Compared with conventional Elemental, damage is AoE and position-driven, and the shaman spends GCDs on control instead of Lightning Bolt.

#### Trade-offs

No Lightning Overload, Elemental Fury or Call of Thunder, so single-target damage on an elite is weak. Fire totems have short timers, so the kit must be re-dropped often. If Stoneclaw no longer taunts, the lure half collapses into a plain Fire Nova and Earthbind kiting build; that version is still playable but limited.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Strong potential | pack pulls into a prepared spot; mana discounts on totems |
| solo elites | Limited potential | weak single-target damage; only Flame Shock and Fire Nova |
| sustained grinding | Strong potential | reusable kill spot, Totemic Recall refund, cheap Totemic Call |
| dungeons | Moderate potential | trash pack root and AoE; healer must accept AoE threat risk |
| healing | Limited potential | self Healing Wave and Healing Stream only |
| tanking | Not applicable | no tank talents |
| world pvp | Moderate potential | Earthbound root plus remote Fire Nova on a chasing ganker; Grounding shortened |
| battlegrounds | Situational potential | node defense where you choose the ground |
| exploration | Limited potential | nothing specific |
| resource efficiency | Strong potential | Totemic Focus covers summon and move; Elemental Focus; Recall refund |
| survivability | Moderate potential | root and Stoneform buy time, low armor |
| equipment accessibility | Strong potential | any Intellect/spell gear works |

**Confidence:** documented mechanics: high: Fire Nova range and totem-centred blast, Totemic Call 30 sec teleport, totem timers and all talents come from the export; structural feasibility: high: talent_check passes; speculative interactions: medium: Stoneclaw threat and mob following after Totemic Call are unverified.

#### Professions

- **Engineering** (`profession_exclusive`): Engineer-only nets and grenades are a second root/stun when Earthbind is on cooldown; which devices exist in Forever is [Unknown].
- **Mining** (`economic`): Feeds Engineering; Find Treasure is unrelated.

#### Equipment

- **Weapons:** Staff or one-hand plus shield; Flametongue as the imbue.
- **Stats:** Intellect, spell damage, Stamina.
- **Essential:** Nothing rare.
- **Consumables:** Normal mana potions.
- **Affordable path:** Quest caster mail or cloth.
- **Aspirational:** Spell damage dungeon blues.

#### Community blind spot

- **Conventional priority:** Elemental Lightning Bolt caster or 2H Enhancement.
- **This build prioritizes:** Damage and control are delivered through where the totems stand; Totemic Call repositions the whole kit to you.
- **Where it may win:** Open terrain with packs; world PvP chases; pulls you can set up in advance.
- **Where the conventional build stays better:** Single elites, tight indoor pulls, burst fights.
- **Similar ideas known:** H1-SHA-005 used Projection for the same goal in the other direction. No Forever guide checked.
- **Why it may be overlooked:** Fire Nova changed from a totem to a totem-centred spell and Projection was renamed and reversed in the 2 Nov notes; older plans assume the old rules.

#### Novelty assessment

H1-SHA-005 and H1-SHA-003 need Totemic Projection to fling totems outward, which no longer exists. This build uses two Forever-specific facts the catalog never touched: Fire Nova is now a spell that blasts everything within 10 yd of your Fire totem at 30 yd range (a remote detonator, not a totem), and Totemic Call teleports every active totem to you on a 30 sec cooldown. No Engineering decoys; the trap is the totem set itself, and Earthbound's root fires on a fresh Earthbind cast at the arrival point.

#### Personal recommendation

Turns on at 22 with Totemic Call and becomes distinct at 24 with Earthbound. Worth playing if a test at level 22 shows mobs follow a called Stoneclaw or at least that Earthbind roots on each new cast.

#### Open questions

- Does Stoneclaw Totem still draw attacks, and do those mobs follow it after Totemic Call?
- Does Totemic Call keep remaining totem duration?
- What is Earthbind's cooldown in Forever?
- Does Fire Nova's 30 yd range check against the target, the totem or you?

### C1-SHA-002: Ember Shepherd

**Dwarf Shaman** · fire-totem attrition self-healer for solo elites · Novelty: `genuine_new_discovery` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A blind + Phase C directed) + Claude Opus 5.5 synthesis agent

- **Environments:** solo elites, solo questing, sustained grinding
- **Primary objective:** Let fire totems, Flame Shock and Fire Nova around a totem at your feet carry the damage while almost every cast goes into Riptide and Healing Wave, outlasting elites instead of out-damaging them.
- **Related historical builds:** CA-SHA-FIRE-TOTEM-SOLO, CA-SHA-RESTO-RIPTIDE, H1-SHA-004 — Offensive healing by delegation: the healer spec's damage comes from totems and a long DoT, not from weaving Lightning Bolt.

#### Why Claude chose it

Phase A's Ember Shepherd was rated genuinely new: an elite fight is won by staying alive longer, and a shaman's fire totems do damage without the shaman casting. Forever adds two pieces: Fire Nova blasts around your Fire totem, so a totem at your feet turns into a 6 sec cooldown AoE around you (Trial by Fire), and Call of Flame adds 9 sec to Flame Shock. Restoration supplies Riptide (445 over 15 sec, instant), Healing Way and Restorative Totems (+50% Healing Stream). Totemic Call means the damage and healing totems come with you if the elite knocks you around or you step out of a patrol. The challenged assumption is that a healer spec needs to cast damage to solo.

#### Talent architecture

- **Split:** 20 Elemental / 0 Enhancement / 31 Restoration (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Improved Healing Wave | Restoration | 5/5 | required | Healing Wave cast time -0.5 sec |
| Tidal Focus | Restoration | 5/5 | required | -5% heal cost |
| Totemic Focus | Restoration | 5/5 | required | cheap re-drops of short fire totems and Totemic Call |
| Mindfulness | Restoration | 2/3 | supporting | regen continues while casting long heals |
| Healing Focus | Restoration | 3/3 | required | heals keep casting while the elite hits you |
| Restorative Totems | Restoration | 5/5 | required | Healing Stream +50%, Mana Spring +25% |
| Healing Way | Restoration | 3/3 | required | +25% Healing Wave; Riptide prerequisite |
| Nature's Swiftness | Restoration | 1/1 | supporting | instant Healing Wave when a crit spike lands |
| Purification | Restoration | 1/5 | filler | gate point to row 7 |
| Riptide | Restoration | 1/1 | required | instant HoT, 12 sec cooldown |
| Convection | Elemental | 5/5 | supporting | cheaper Flame Shock |
| Concussion | Elemental | 1/5 | filler | gate point |
| Call of Flame | Elemental | 3/3 | required | +15% fire totems and Fire Nova, +9 sec Flame Shock |
| Reverberation | Elemental | 2/5 | supporting | Flame Shock back sooner |
| Elemental Focus | Elemental | 1/1 | supporting | free damage spells |
| Elemental Warding | Elemental | 3/3 | supporting | -10% Fire/Frost/Nature from caster elites |
| Trial by Fire | Elemental | 2/2 | required | Fire Nova every 6 sec, Magma +20 sec |
| Earthbound | Elemental | 1/1 | supporting | 5 sec root when a fight must reset |
| Eye of the Storm | Elemental | 2/3 | filler | gate points |

**Optional substitutions:** Eye of the Storm 2 and Earthbound can go to Elemental Alacrity 3 if you prefer finishing with Lightning Bolt.

**Leveling milestones:**

- Level 22: Totemic Call: Searing and Healing Stream follow you
- Level 30: Restorative Totems 5/5 and Call of Flame 3/3
- Level 40: Riptide (31 Restoration) completes the self-heal kit

#### Defining mechanical engine

- **Loop:** Searing (or Magma on packs) + Healing Stream + Stoneskin at your feet -> Flame Shock -> Fire Nova every 6 sec since the Fire totem is beside you and the elite -> Riptide -> Healing Wave as needed; Totemic Call if the elite moves you away from the kit.
- **Resource engine:** Mana goes mostly to heals; Totemic Focus and Restorative Totems' Mana Spring keep totem upkeep low.
- **How the pieces reinforce each other:** Healing Focus keeps heals casting under melee; Elemental Warding against caster elites; Stoneform for physical burst and poisons.
- **What interrupts it:** Damage is low and depends on short fire totem timers; very hard-hitting elites can outpace heals. [Unknown] whether elites target the totem first.

#### Potential advantage

[Interpretation] Sustain on long elite fights where conventional Enhancement must stop and drink: nearly every GCD is a heal, while damage comes from totems, a long Flame Shock and Fire Nova around the totem at your feet.

#### Trade-offs

Slow kills. Weak in groups except as a healer with unusual AoE. Interesting but likely limited to elites and grinding.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Moderate potential | safe but slow |
| solo elites | Strong potential | outlasts rather than outdamages |
| sustained grinding | Moderate potential | low downtime, slow kills |
| dungeons | Moderate potential | can heal; Fire Nova adds trash AoE |
| healing | Strong potential | 31 Restoration with Riptide |
| tanking | Not applicable | none |
| world pvp | Limited potential | low pressure |
| battlegrounds | Limited potential | healer without group tools beyond Riptide |
| exploration | Moderate potential | survives hostile areas |
| resource efficiency | Strong potential | cheap totems and heals |
| survivability | Strong potential | self-healing and Stoneform |
| equipment accessibility | Strong potential | healing gear is common |

**Confidence:** documented mechanics: high: talent text and Fire Nova notes; structural feasibility: high: talent_check passes; speculative interactions: medium: real elite damage versus totem output is untested.

#### Professions

- **Alchemy** (`profession_exclusive`): Philosopher's Stone and Mixology for long elite sessions; exclusivity in Forever is [Unknown].
- **Herbalism** (`economic`): Feeds Alchemy.

#### Equipment

- **Weapons:** One-hand plus shield (armor while you tank the elite yourself).
- **Stats:** Intellect, healing, Stamina, armor.
- **Essential:** A shield.
- **Consumables:** Normal mana potions.
- **Affordable path:** Quest mail and shields.
- **Aspirational:** Healing dungeon blues.

#### Community blind spot

- **Conventional priority:** Enhancement or Elemental to kill elites fast.
- **This build prioritizes:** Totems do the damage and the shaman heals.
- **Where it may win:** Long elite fights, group quests done alone.
- **Where the conventional build stays better:** Anything time-limited.
- **Similar ideas known:** Not in catalog; no search.
- **Why it may be overlooked:** Fire totems are seen as filler, not a main damage source.

#### Novelty assessment

Conventional Resto (CA-SHA-RESTO-RIPTIDE) weaves Lightning Bolt in lulls; H1-SHA-004 is a frontline group healer built on Earth Shield and Projection. Here damage is delegated to Searing/Magma (Call of Flame), a 21+ sec Flame Shock and Fire Nova at your own feet, and Totemic Call keeps the damage and Healing Stream on top of you when the elite drags the fight.

#### Personal recommendation

Worth trying at 40 once Riptide arrives; before that it is a slow Resto leveler.

#### Open questions

- Do Searing/Magma totem attacks scale with spell damage?
- Do elites attack totems at your feet first?

### C1-SHA-003: Parry-Current Auditor

**Dwarf Shaman** · battleground healer-hunter whose Stormstrike is reset by the bodyguards · Novelty: `genuine_new_discovery` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A blind + Phase C directed) + Claude Opus 5.5 synthesis agent

- **Environments:** battlegrounds, world PvP
- **Primary objective:** Dive enemy healers and turn their bodyguards' melee swings into Stormstrike resets, each one arming an amplified Earth Shock, while Purge and Grounding deny the healer's tools.
- **Related historical builds:** CA-SHA-PURGE-DENIAL, CA-SHA-ENH-2H-STORMSTRIKE, H1-ROG-017 — Improved Stormstrike resets Stormstrike's 8 sec cooldown on every dodge or parry at 2/2; the enemy peel becomes your shock supply.

#### Why Claude chose it

Improved Stormstrike 2/2 is unusual: 100% chance to reset Stormstrike on each dodge or parry, and Stormstrike (8 sec cooldown) boosts the next Earth Shock by 20%. Anticipation adds 6% dodge and Spirit Weapons gives a parry chance, so a shaman sitting on a healer while warriors and rogues peel has more Stormstrikes, not fewer. Reverberation and Convection keep shocks cheap and frequent, Earthbound roots a fleeing healer, Guardian Totems shortens Grounding. The assumption challenged is that peel protects a healer: here it fuels the attacker.

#### Talent architecture

- **Split:** 20 Elemental / 25 Enhancement / 6 Restoration (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Thundering Strikes | Enhancement | 5/5 | required | +5% crit with spells and attacks |
| Mental Dexterity | Enhancement | 3/3 | supporting | Attack Power from Intellect: one gear set |
| Guardian Totems | Enhancement | 2/2 | required | Grounding cooldown -2 sec |
| Anticipation | Enhancement | 3/3 | required | +6% dodge: more resets |
| Shamanistic Focus | Enhancement | 1/1 | required | -45% shock cost |
| Elemental Weapons | Enhancement | 3/3 | supporting | imbue damage |
| Stormstrike | Enhancement | 1/1 | required | 8 sec cooldown strike; next Earth Shock +20% |
| Toughness | Enhancement | 4/5 | supporting | Stamina while focused |
| Spirit Weapons | Enhancement | 1/1 | required | parry chance: more resets |
| Improved Stormstrike | Enhancement | 2/2 | required | 100% reset on dodge or parry; casting regen window |
| Convection | Elemental | 5/5 | required | cheaper shocks |
| Concussion | Elemental | 5/5 | supporting | +5% Earth Shock |
| Reverberation | Elemental | 5/5 | required | shock cooldown -1 sec |
| Elemental Warding | Elemental | 3/3 | supporting | -10% from caster peel |
| Elemental Focus | Elemental | 1/1 | supporting | free shock |
| Earthbound | Elemental | 1/1 | required | root the healer as they run |
| Tidal Focus | Restoration | 5/5 | supporting | +5% hit claimed by text (scope [Unknown]); cheaper heals |
| Totemic Focus | Restoration | 1/5 | filler | last point |

**Optional substitutions:** Toughness 4 can become Improved Ghost Wolf 2 + Toughness 2 for faster catch-up between targets.

**Leveling milestones:**

- Level 24: Stormstrike (15 Enhancement points)
- Level 29: Improved Stormstrike 2/2 and Spirit Weapons: resets turn on
- Level 45: Reverberation 5/5 and Earthbound complete the denial kit

#### Defining mechanical engine

- **Loop:** Grounding down -> close on the enemy healer (Frost Shock if they run) -> Purge their shield or HoT -> Stormstrike -> Earth Shock their cast (20% boosted) -> each dodge or parry against the peelers resets Stormstrike -> repeat; fresh Earthbind for a 5 sec root if they break away.
- **Resource engine:** The scarce resource is Stormstrike availability, refilled by enemy melee. Mana: Shamanistic Focus and Convection cut shock cost, Improved Stormstrike gives 50% casting regen for 15 sec after each Stormstrike.
- **How the pieces reinforce each other:** Stoneform answers rogue poisons and bleeds while you stay on target; Artisan's Precision helps strikes and shocks land.
- **What interrupts it:** Against an unguarded healer it is just a normal Stormstrike rotation. [Unknown] whether Earth Shock interrupts in Forever, and whether Spirit Weapons parry works with a two-hander. Ranged peel does not reset anything.

#### Potential advantage

[Interpretation] More shock pressure exactly when the enemy commits more melee to stopping you; conventional Enhancement gets weaker under peel.

#### Trade-offs

Little solo PvE identity beyond a standard melee shaman. Healing is emergency only. Earth Shock interrupt is an assumption.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Moderate potential | standard Stormstrike melee |
| solo elites | Moderate potential | resets on dodge help in long melee fights |
| sustained grinding | Moderate potential | casting regen window |
| dungeons | Situational potential | interrupts and Purge on casters |
| healing | Limited potential | emergency only |
| tanking | Not applicable | none |
| world pvp | Strong potential | beats melee-guarded casters |
| battlegrounds | Strong potential | healer denial is valuable in objectives |
| exploration | Limited potential | nothing specific |
| resource efficiency | Moderate potential | cheap shocks, regen window |
| survivability | Moderate potential | dodge, parry, Stoneform |
| equipment accessibility | Strong potential | Intellect converts to Attack Power |

**Confidence:** documented mechanics: high: Improved Stormstrike, Stormstrike cooldown and talents from client text; structural feasibility: high: talent_check passes; speculative interactions: medium: interrupt behavior and real dodge/parry frequency untested.

#### Professions

- **Engineering** (`profession_exclusive`): Engineer-only nets to keep a healer from escaping; Forever devices are [Unknown].
- **Mining** (`economic`): Feeds Engineering.

#### Equipment

- **Weapons:** Two-hander with Windfury or Rockbiter (Rockbiter raises threat, irrelevant in PvP).
- **Stats:** Intellect, Stamina, hit, Agility for dodge.
- **Essential:** A two-hander.
- **Consumables:** Normal.
- **Affordable path:** Quest two-handers.
- **Aspirational:** Dungeon two-handers.

#### Community blind spot

- **Conventional priority:** Maelstrom bolt Enhancement.
- **This build prioritizes:** The engine is the opponent's melee.
- **Where it may win:** Guarded healers in battlegrounds.
- **Where the conventional build stays better:** PvE and unguarded targets.
- **Similar ideas known:** No search.
- **Why it may be overlooked:** The reset is a Forever-specific talent change.

#### Novelty assessment

Merges Phase A Silencer's Bulwark and Hex Auditor (buff and cast denial) with Phase C Parry-Reset Healer Hunter. CA-SHA-ENH-2H-STORMSTRIKE uses Stormstrike for damage plus Maelstrom; nothing in the catalog uses the Forever-specific dodge/parry reset as a denial engine. H1-ROG-017 is a rogue interrupt idea only.

#### Personal recommendation

Turns on at 29; worth playing if Earth Shock interrupts. Test in the first battleground at 30.

#### Open questions

- Does Earth Shock interrupt in Forever?
- Does Spirit Weapons parry with a two-hander?
- Is there a hidden internal cooldown on the reset?

### C1-SHA-004: Unflinching Thunderwell

**Dwarf Shaman** · stationary caster who stands in melee with Lightning Shield · Novelty: `substantial_evolution` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A blind + Phase C directed) + Claude Opus 5.5 synthesis agent

- **Environments:** solo elites, solo questing, world PvP
- **Primary objective:** Hard-cast Lightning Bolt and Healing Wave inside an elite's melee range, with pushback protection on both and Lightning Shield orbs punishing every hit.
- **Related historical builds:** H1-SHA-002, H2P-SHA-001, CA-SHA-SHIELD-STRUCK-MANA — Being hit is converted into damage by Lightning Shield, not into mana by Water Shield, and the shaman is a caster, not a Rockbiter tank.

#### Why Claude chose it

Every caster guide says kite. Forever gives a shaman two separate 70% pushback guards: Eye of the Storm 3/3 for Lightning Bolt and Chain Lightning, and Healing Focus 3/3 for heals. Add Shamanistic Focus (-45% Lightning Shield cost), Improved Lightning Shield (+15% orb damage), a shield for armor, Stoneskin with Guardian Totems, and Stoneform's 10% physical reduction, and a caster can stand inside an elite's swing range and keep casting at full length. Elemental Alacrity shortens Lightning Bolt to 2 sec. Mindfulness keeps regen running through continuous casting. The assumption challenged is that a caster must kite or be peeled; this is the user's melee/caster interaction from the caster side, useful in caves, ships and indoor quest spots where kiting is impossible.

#### Talent architecture

- **Split:** 21 Elemental / 15 Enhancement / 15 Restoration (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Convection | Elemental | 5/5 | required | cheaper bolts |
| Concussion | Elemental | 5/5 | required | +5% bolt damage |
| Elemental Alacrity | Elemental | 3/3 | required | -0.5 sec bolt cast |
| Elemental Warding | Elemental | 3/3 | supporting | -10% elemental damage |
| Elemental Focus | Elemental | 1/1 | supporting | free casts |
| Eye of the Storm | Elemental | 3/3 | required | 70% no pushback on bolts |
| Call of Thunder | Elemental | 1/1 | supporting | +5% bolt crit |
| Thundering Strikes | Enhancement | 5/5 | supporting | +5% crit |
| Ancestral Knowledge | Enhancement | 1/5 | filler | gate point |
| Improved Lightning Shield | Enhancement | 3/3 | required | +15% orb damage |
| Guardian Totems | Enhancement | 2/2 | supporting | stronger Stoneskin |
| Shamanistic Focus | Enhancement | 1/1 | required | -45% Lightning Shield cost |
| Anticipation | Enhancement | 3/3 | supporting | dodge |
| Tidal Focus | Restoration | 5/5 | supporting | cheaper heals |
| Improved Healing Wave | Restoration | 4/5 | supporting | faster Healing Wave |
| Mindfulness | Restoration | 3/3 | required | regen while casting continuously |
| Healing Focus | Restoration | 3/3 | required | 70% no pushback on heals |

**Optional substitutions:** Lightning Overload is not reachable at 21 Elemental with this layout; a 26/10/15 version can add it at the cost of Lightning Shield talents.

**Leveling milestones:**

- Level 20: Eye of the Storm in reach (15 Elemental)
- Level 30: Healing Focus and Shamanistic Focus

#### Defining mechanical engine

- **Loop:** Lightning Shield, Stoneskin and Searing down before the pull -> Flame Shock to pull -> let the elite reach you -> hard-cast Lightning Bolt (2 sec) back to back while orbs discharge on its hits -> Healing Wave at about half health -> refresh Lightning Shield when orbs run out -> Stoneform on the elite's burst or a poison/bleed.
- **Resource engine:** Mana from Mindfulness (50% regen while casting) plus Convection on bolts and Shamanistic Focus on shield refreshes; Elemental Focus clearcasts. No Water Shield battery: that is the price of the orbs.
- **How the pieces reinforce each other:** Two independent pushback guards cover both halves of the rotation; Anticipation and the shield reduce how often orbs are spent; Elemental Warding cuts damage from caster elites; Artisan's Precision and Tidal Focus's hit text help bolts land.
- **What interrupts it:** [Unknown] Lightning Shield orb count, damage and whether orbs fire on blocked hits. Mana runs out faster than in a Water Shield build. Very hard-hitting elites still win a straight trade; Stoneform is a 3 min cooldown. Interesting but likely limited to mid-difficulty elites and cramped spaces.

#### Potential advantage

[Interpretation] In cramped spaces (caves, ships, indoor quest rooms) where a kiting caster has nowhere to go, it keeps full-length casts and adds passive orb damage. It also beats melee gankers who expect a caster to panic.

#### Trade-offs

Lower sustained mana than the Water Shield battery builds; lower damage than 31+ Elemental (no Lightning Overload or Elemental Fury). No group role. Interesting but likely limited.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Moderate potential | steady caster |
| solo elites | Moderate potential | stand-and-cast with pushback guards; limited by mana |
| sustained grinding | Moderate potential | no battery |
| dungeons | Limited potential | not a tank, not a full healer |
| healing | Limited potential | self only |
| tanking | Not applicable | none |
| world pvp | Moderate potential | survives melee gankers |
| battlegrounds | Limited potential | no group tool |
| exploration | Moderate potential | survives in caves |
| resource efficiency | Moderate potential | Mindfulness |
| survivability | Moderate potential | shield, Stoneform |
| equipment accessibility | Strong potential | caster mail |

**Confidence:** documented mechanics: high: talents and Water Shield exclusivity text; structural feasibility: high: talent_check passes; speculative interactions: medium: orb behavior unverified.

#### Professions

- **Blacksmithing** (`crafting_convenience`): Crafted mail and shields at your level; any portable repair or belt-buckle socket in Forever is [Unknown].
- **Mining** (`economic`): Feeds Blacksmithing and sells well.

#### Equipment

- **Weapons:** One-hand mace with Flametongue plus shield.
- **Stats:** Intellect, spell damage, Stamina; armor from the shield.
- **Essential:** Any shield.
- **Consumables:** Normal mana potions.
- **Affordable path:** Quest mail and shields.
- **Aspirational:** Spell damage dungeon blues.

#### Community blind spot

- **Conventional priority:** Kiting Elemental with Frost Shock and range.
- **This build prioritizes:** Chooses melee range and relies on pushback immunity plus reactive orbs.
- **Where it may win:** Caves, indoor quests, ganks by melee classes.
- **Where the conventional build stays better:** Open ground and mana-heavy long sessions.
- **Similar ideas known:** Shield caster ideas exist in the catalog only as Water Shield mana builds. No search performed.
- **Why it may be overlooked:** Eye of the Storm and Healing Focus are seen as filler, not as a role.

#### Novelty assessment

H1-SHA-002 and H2P-SHA-001 turn incoming hits into mana through Water Shield, with Rockbiter or Maelstrom melee as the damage. Water Shield's own text says only one Elemental Shield can be active, so this build gives the battery up on purpose and keeps Lightning Shield: hits become damage, and the shaman is a caster who refuses to kite, not a melee tank. Merges Phase C Unflinching Thunderwell with the orb half of Thornwire Fence and Thunderhide Mentor (their Stormstrike-reset half lives in C1-SHA-003).

#### Personal recommendation

Becomes itself at about 30 once Eye of the Storm, Healing Focus and Shamanistic Focus are all in. Worth playing if Lightning Shield orbs hold up in a test against a melee elite.

#### Open questions

- How many Lightning Shield orbs are there, and do they fire on blocked or dodged hits?
- Does Lightning Shield orb damage scale with spell damage?

### C1-SHA-005: Single-Ledger Field Medic

**Dwarf Shaman** · melee-weaving dungeon healer on one Intellect stat · Novelty: `substantial_evolution` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A blind + Phase C directed) + Claude Opus 5.5 synthesis agent

- **Environments:** five-player dungeons, solo questing, battlegrounds
- **Primary objective:** Heal a five-player dungeon from melee range, with Intellect feeding mana, Attack Power and healing at once, and Stormstrike opening a 15 sec casting-regen window.
- **Related historical builds:** H1-SHA-002, CA-SHA-ENH-2H-STORMSTRIKE, CA-SHA-RESTO-RIPTIDE — Replaces H1-SHA-002's now-invalid Maelstrom heals with Improved Stormstrike's regen window and a single-stat gear ledger.

#### Why Claude chose it

The user wants healing and dungeons but not conventional Enhancement. Mental Dexterity gives Attack Power equal to 100% of Intellect, Mental Quickness gives spell damage and healing up to 30% of Intellect, and Ancestral Knowledge raises Intellect by 10%. So a healer's gear is also a melee set, which matters for accessible equipment. Improved Stormstrike 2/2 grants 50% mana regen while casting for 15 sec on every Stormstrike, on top of Mindfulness. The healer hits the tank's target to open a regen window, then heals inside it. The assumption challenged is that a melee shaman's mana loop must run through Maelstrom or Water Shield.

#### Talent architecture

- **Split:** 0 Elemental / 25 Enhancement / 26 Restoration (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Ancestral Knowledge | Enhancement | 5/5 | required | +10% Intellect |
| Thundering Strikes | Enhancement | 5/5 | supporting | +5% crit: heal crits feed Ancestral Healing [Unknown scope] |
| Mental Dexterity | Enhancement | 3/3 | required | Attack Power = Intellect |
| Guardian Totems | Enhancement | 2/2 | supporting | stronger Stoneskin |
| Elemental Weapons | Enhancement | 2/3 | filler | imbue damage |
| Shamanistic Focus | Enhancement | 1/1 | supporting | cheap shocks |
| Stormstrike | Enhancement | 1/1 | required | opens the regen window |
| Toughness | Enhancement | 2/5 | filler | gate points |
| Mental Quickness | Enhancement | 2/2 | required | healing from Intellect |
| Improved Stormstrike | Enhancement | 2/2 | required | 50% casting regen for 15 sec |
| Improved Healing Wave | Restoration | 5/5 | required | faster Healing Wave |
| Tidal Focus | Restoration | 5/5 | required | cheaper heals |
| Mindfulness | Restoration | 3/3 | required | 50% regen while casting |
| Healing Focus | Restoration | 3/3 | supporting | heal through melee hits |
| Ancestral Healing | Restoration | 3/3 | supporting | +25% armor on crit-healed tank |
| Tidal Mastery | Restoration | 3/5 | supporting | +3% heal crit |
| Healing Way | Restoration | 3/3 | required | +25% Healing Wave |
| Nature's Swiftness | Restoration | 1/1 | required | emergency instant heal |

**Leveling milestones:**

- Level 30: Stormstrike once 15 Enhancement points are spent
- Level 34: Improved Stormstrike and Mental Quickness

#### Defining mechanical engine

- **Loop:** Pull: Stormstrike the tank's target (8 sec cooldown) -> 15 sec window of extra casting regen -> Healing Wave or Chain Heal on the tank; heal crits put +25% armor on the tank (Ancestral Healing) -> step back in and Stormstrike to reopen. Emergencies: Nature's Swiftness Healing Wave. Solo: Stormstrike plus shocks with Healing Wave between fights.
- **Resource engine:** Intellect-sized mana pool; Mindfulness and Improved Stormstrike stack [Unknown] for regen while casting; Tidal Focus on heals.
- **How the pieces reinforce each other:** Artisan's Precision helps Stormstrike land; Stoneform self-cleanses so no heal is spent on yourself; Healing Focus protects heals when adds hit you in melee.
- **What interrupts it:** [Unknown] whether Improved Stormstrike regen stacks with Mindfulness. No Riptide or Purification, so raw healing is lower than deep Restoration. Melee positioning costs reaction time on spikes; hard dungeons may punish it.

#### Potential advantage

[Interpretation] One gear set does both jobs and mana comes from hitting instead of drinking, so it levels well and can heal normal five-player dungeons without a separate set.

#### Trade-offs

Weaker raw healing than a 31+ Restoration healer; weaker damage than full Enhancement. It is a generalist that is good in normal dungeons and on the way to 60, not an endgame specialist.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Strong potential | melee with heals |
| solo elites | Moderate potential | self heals |
| sustained grinding | Strong potential | regen from Stormstrike |
| dungeons | Moderate potential | healer for normal dungeons |
| healing | Moderate potential | no Riptide |
| tanking | Not applicable | none |
| world pvp | Moderate potential | hybrid |
| battlegrounds | Moderate potential | hybrid |
| exploration | Limited potential | nothing specific |
| resource efficiency | Strong potential | regen window |
| survivability | Moderate potential | self heals |
| equipment accessibility | Exceptional potential | Intellect gear is everywhere |

**Confidence:** documented mechanics: high: talent text; structural feasibility: high: talent_check passes; speculative interactions: medium: regen stacking untested.

#### Professions

- **Tailoring** (`crafting_convenience`): Intellect cloth pieces for yourself; embroidery exclusivity is [Unknown].
- **Enchanting** (`profession_exclusive`): Ring enchants on your own rings; enchanter-only in Forever is [Unknown].

#### Equipment

- **Weapons:** Intellect staff or two-handed mace with Rockbiter or Flametongue.
- **Stats:** Intellect first; Stamina; hit.
- **Essential:** Any Intellect two-hander.
- **Consumables:** Normal mana potions.
- **Affordable path:** Quest and vendor caster staves.
- **Aspirational:** Dungeon caster staves.

#### Community blind spot

- **Conventional priority:** Strength/Agility Enhancement or standing-back Restoration.
- **This build prioritizes:** One stat and one gear set; melee is the mana source for heals.
- **Where it may win:** Leveling and normal dungeons, battlegrounds as a hybrid.
- **Where the conventional build stays better:** Hard dungeons that need maximal healing.
- **Similar ideas known:** Forever Enhancement players may already gear Intellect for Mental Dexterity [Unknown]; the melee-healer use is less likely to be common. No search performed.
- **Why it may be overlooked:** Healers rarely think of melee as a mana tap.

#### Novelty assessment

H1-SHA-002's combat medic spent Maelstrom on instant heals, which Forever disallows (Maelstrom Weapon is Lightning Bolt only). Here the melee half pays the healer half in mana through Improved Stormstrike's 15 sec casting-regen window, and one stat (Intellect) feeds pool, Attack Power and healing. Merges Phase C Single-Ledger Farseer, Lodestone Savant and Stormtap Field Medic. Unlike CA-SHA-ENH-2H-STORMSTRIKE it has no Windfury/Maelstrom focus, and unlike CA-SHA-RESTO-RIPTIDE it does not stand back.

#### Personal recommendation

Turns on at about 34 with Improved Stormstrike and Mental Quickness. Worth playing if a normal dungeon run shows the regen window covers the healing cost.

#### Open questions

- Do Mental Dexterity and Mental Quickness both read total Intellect, including Ancestral Knowledge?
- Does Improved Stormstrike's regen stack with Mindfulness?
- Does Thundering Strikes' 'all spells' crit apply to heals?

### C1-SHA-006: Ankh Courier

**Dwarf Shaman** · world PvP escort and objective runner with Reincarnation as a scheduled commitment · Novelty: `genuine_new_discovery` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A blind + Phase C directed) + Claude Opus 5.5 synthesis agent

- **Environments:** world PvP, battlegrounds, exploration
- **Primary objective:** Run objectives and protect lowbies in Ghost Wolf, carry a pocket defense of totems via Totemic Call, and commit harder only when Reincarnation is ready.
- **Related historical builds:** CA-SHA-REINCARNATION, CA-SHA-GHOSTWOLF-CARRIER, H1-HUN-005 — Merges Ankh Gambit, Wolfline Courier and Ridgeline Overwatch.

#### Why Claude chose it

Howl Stray is on a US PvP realm. Improved Reincarnation 2/2 cuts 20 min from Reincarnation's cooldown, adds 4% health and 20% more health and mana on revival, which makes a death a planned event: commit to a defense or a flag run when it is ready, play evasive when it is not. Improved Ghost Wolf 2/2 makes Ghost Wolf instant and usable indoors, so the shaman can intercept or escape inside buildings and caves. Totemic Call gives a pocket defense: Grounding (shorter with Guardian Totems), Earthbind (wider with Earth's Grasp) and Stoneskin dropped where you stood come back to your feet in one cast if they are still alive. 31 Restoration gives Riptide and Nature's Swiftness for others. The assumption challenged is that world PvP value is kills.

#### Talent architecture

- **Split:** 0 Elemental / 20 Enhancement / 31 Restoration (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Improved Healing Wave | Restoration | 5/5 | supporting | faster heals |
| Tidal Focus | Restoration | 5/5 | supporting | cheaper heals |
| Improved Reincarnation | Restoration | 2/2 | required | shorter cooldown, more health |
| Totemic Focus | Restoration | 4/5 | supporting | cheaper totems and Totemic Call |
| Healing Focus | Restoration | 3/3 | supporting | heal while hit |
| Tidal Mastery | Restoration | 3/5 | supporting | heal crit |
| Healing Way | Restoration | 3/3 | required | Riptide prerequisite |
| Nature's Swiftness | Restoration | 1/1 | required | instant heal |
| Purification | Restoration | 4/5 | supporting | heal power |
| Riptide | Restoration | 1/1 | required | instant HoT |
| Earth's Grasp | Enhancement | 2/2 | required | wider Earthbind |
| Thundering Strikes | Enhancement | 5/5 | supporting | crit |
| Ancestral Knowledge | Enhancement | 1/5 | filler | gate point |
| Guardian Totems | Enhancement | 2/2 | required | shorter Grounding cooldown |
| Anticipation | Enhancement | 3/3 | supporting | dodge |
| Shamanistic Focus | Enhancement | 1/1 | supporting | cheap shocks |
| Elemental Weapons | Enhancement | 1/3 | filler | gate point |
| Improved Ghost Wolf | Enhancement | 2/2 | required | instant indoor Ghost Wolf |
| Toughness | Enhancement | 3/5 | supporting | Stamina |

**Leveling milestones:**

- Level 22: Totemic Call
- Level 40: Riptide

#### Defining mechanical engine

- **Loop:** Escort: scout with Far Sight (in the spellbook; whether it reveals players is [Unknown]) -> drop Grounding/Tremor/Earthbind/Stoneskin at the lowbies' work spot -> Riptide the exposed player, Healing Wave between -> on a gank: instant Ghost Wolf to intercept, Totemic Call to bring the defense to the fight, fresh Earthbind, Nature's Swiftness Healing Wave. Flag or node: run in Ghost Wolf, drop Earthbind behind, Totemic Call the set to you at the next choke. Commit fully when Reincarnation is up; otherwise disengage.
- **Resource engine:** Reincarnation's cooldown is the risk budget; Nature's Swiftness (3 min) is the one-shot save; Totemic Focus keeps totem and Call mana low.
- **How the pieces reinforce each other:** Stoneform answers rogue openers and poisons; Improved Reincarnation's 4% health is always on; Riptide is instant and castable while moving.
- **What interrupts it:** [Unknown] Reincarnation's base cooldown in Forever and whether it needs an Ankh reagent. Damage is low; it protects rather than kills. Totemic Call only helps if totems survive.

#### Potential advantage

[Interpretation] Better at keeping third parties alive and objectives moving than a damage spec, and more mobile than a standard healer because Ghost Wolf works indoors and is instant.

#### Trade-offs

Low damage, slow solo leveling. The Reincarnation framing is a habit, not a power gain: its value depends on the player choosing to commit when the timer is ready.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Limited potential | slow |
| solo elites | Limited potential | low damage |
| sustained grinding | Limited potential | slow |
| dungeons | Moderate potential | Resto healer |
| healing | Moderate potential | 31 Resto |
| tanking | Not applicable | none |
| world pvp | Strong potential | escort |
| battlegrounds | Strong potential | flag runner |
| exploration | Strong potential | Ghost Wolf indoors |
| resource efficiency | Moderate potential | cheap heals |
| survivability | Strong potential | Reincarnation and Riptide |
| equipment accessibility | Strong potential | healing gear |

**Confidence:** documented mechanics: high: talents; structural feasibility: high: talent_check passes; speculative interactions: medium.

#### Professions

- **Engineering** (`profession_exclusive`): Engineer-only nets and devices for one more stop on a chaser; Forever devices are [Unknown].
- **Mining** (`economic`): Feeds Engineering; Find Treasure fits exploration.

#### Equipment

- **Weapons:** One-hand mace plus shield.
- **Stats:** Intellect, healing, Stamina.
- **Essential:** Shield.
- **Consumables:** Normal; Stoneform covers poisons.
- **Affordable path:** Quest mail and healing gear.
- **Aspirational:** Healing dungeon blues.

#### Community blind spot

- **Conventional priority:** Restoration healer that stays with the group, or Enhancement ganker.
- **This build prioritizes:** Protection of others through movement and a portable totem defense, with death timing planned.
- **Where it may win:** Contested quest zones, flag runs, node defense.
- **Where the conventional build stays better:** Dungeons and any fight that needs damage.
- **Similar ideas known:** Not in the catalog. No search performed.
- **Why it may be overlooked:** Reincarnation is treated as insurance rather than a schedule, and Totemic Call is new.

#### Novelty assessment

Merges Phase A Ankh Gambit (Reincarnation as a scheduled resource, curator-rated genuinely new) and Wolfline Courier (Ghost Wolf objective runner) with Phase C Ridgeline Overwatch (lowbie escort on a PvP realm). Wolfline's 'project totems backwards' is replaced by the legal opposite: totems dropped along the route are reeled to you with Totemic Call when you are caught. No historical build uses Reincarnation timing, indoor Ghost Wolf or escort play; H1-HUN-005 is a hunter carrier idea.

#### Personal recommendation

Usable from 22 (Totemic Call) as a habit; becomes distinct at 40 with Riptide and Nature's Swiftness. Worth playing if world PvP on the realm is active in leveling zones.

#### Open questions

- What is Reincarnation's base cooldown and reagent in Forever?
- Does Far Sight exist and show players?
- Does Totemic Call move totems that are out of line of sight?

### C1-SHA-007: Totem Caravan Warden

**Dwarf Shaman** · totem-first dungeon healer whose camp follows the party · Novelty: `meaningful_variant` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A blind + Phase C directed) + Claude Opus 5.5 synthesis agent

- **Environments:** five-player dungeons, solo questing
- **Primary objective:** Heal dungeons mostly through 5-minute totems moved pull to pull with Totemic Call, with Mana Tide and Riptide as the active layer.
- **Related historical builds:** CA-SHA-RESTO-RIPTIDE, H1-SHA-004 — A Restoration healer whose main healing is a 5-minute totem camp that moves with the party through Totemic Call, plus crit-to-armor on the tank.

#### Why Claude chose it

The user asked about dungeon healing, emergency group support and Totemic Call. Forever's lasting totems last 5 min, Healing Stream and Mana Spring 1 min [Documented, client notes]; Totemic Call (30 sec cooldown) brings all of them to you. With Totemic Focus discounting 'spells that summon or move' totems, the camp follows the party for one cheap cast per pull. Mana Tide (88 mana every 3 sec for 12 sec to the group) is the emergency for everyone. Ancestral Healing puts +25% armor on a crit-healed tank. Earth's Grasp makes Stoneclaw a sturdier decoy when a lowbie or the healer gets aggro.

#### Talent architecture

- **Split:** 0 Elemental / 16 Enhancement / 35 Restoration (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Improved Healing Wave | Restoration | 5/5 | supporting | faster heals |
| Tidal Focus | Restoration | 5/5 | required | cheaper heals |
| Totemic Focus | Restoration | 5/5 | required | cheaper totems and Call |
| Mindfulness | Restoration | 3/3 | required | regen |
| Healing Focus | Restoration | 2/3 | supporting | heal while hit |
| Ancestral Healing | Restoration | 3/3 | required | armor on crit |
| Restorative Totems | Restoration | 5/5 | required | Healing Stream +50% |
| Mana Tide Totem | Restoration | 1/1 | required | group mana |
| Healing Way | Restoration | 3/3 | required | Riptide prerequisite |
| Purification | Restoration | 1/5 | filler | gate point |
| Riptide | Restoration | 1/1 | required | instant HoT |
| Nature's Swiftness | Restoration | 1/1 | required | emergency |
| Earth's Grasp | Enhancement | 2/2 | supporting | Stoneclaw decoy |
| Ancestral Knowledge | Enhancement | 5/5 | supporting | Intellect |
| Thundering Strikes | Enhancement | 3/5 | supporting | heal crit [Unknown scope] |
| Guardian Totems | Enhancement | 2/2 | required | Stoneskin |
| Anticipation | Enhancement | 3/3 | filler | dodge |
| Shamanistic Focus | Enhancement | 1/1 | filler | cheap shocks |

**Leveling milestones:**

- Level 22: Totemic Call
- Level 40: Riptide

#### Defining mechanical engine

- **Loop:** Before the first pull: Call of the Spirits (four totems in one 3 sec cast). Each pull: Riptide on the tank, Healing Wave/Chain Heal; heal crits add armor. After the pull, move up and cast Totemic Call instead of re-dropping. Re-drop Healing Stream and Mana Spring each minute. Mana Tide on the hardest pull; Stoneclaw as a decoy; Nature's Swiftness for an emergency.
- **Resource engine:** Mana Spring (+25%) and Mana Tide; totem upkeep cut by Totemic Focus and Totemic Call.
- **How the pieces reinforce each other:** Stoneform self-cleanse; Healing Focus when adds hit the healer; Guardian Totems for Stoneskin on melee packs.
- **What interrupts it:** [Unknown] whether Totemic Call keeps remaining duration. Healing Stream and Mana Spring are only 1 min, so the camp still needs recasts. Conventional at heart: its gain is fewer GCDs on upkeep, not a new healing source.

#### Potential advantage

[Interpretation] Fewer GCDs spent on totems in long dungeons, so more on heals; Mana Tide and crit armor add emergency group support.

#### Trade-offs

Little solo power. It is closer to standard Restoration than the other builds; included because the user asked for dungeon healing with Totemic Call.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Limited potential | slow |
| solo elites | Limited potential | slow |
| sustained grinding | Limited potential | slow |
| dungeons | Strong potential | healer |
| healing | Strong potential | Resto |
| tanking | Not applicable | none |
| world pvp | Limited potential | none |
| battlegrounds | Moderate potential | healer |
| exploration | Limited potential | none |
| resource efficiency | Strong potential | Mana Tide |
| survivability | Moderate potential | heals |
| equipment accessibility | Strong potential | healing gear |

**Confidence:** documented mechanics: high; structural feasibility: high: talent_check passes; speculative interactions: medium.

#### Professions

- **Alchemy** (`profession_exclusive`): Philosopher's Stone (alchemist-only by analogy; Forever [Unknown]) and Mixology for longer elixirs.
- **Herbalism** (`economic`): Feeds Alchemy.

#### Equipment

- **Weapons:** One-hand mace plus shield.
- **Stats:** Intellect, healing, Stamina.
- **Essential:** Nothing rare.
- **Consumables:** Normal mana potions.
- **Affordable path:** Quest and dungeon healing gear.
- **Aspirational:** Healing dungeon blues.

#### Community blind spot

- **Conventional priority:** Standard Restoration that re-drops totems every pull.
- **This build prioritizes:** Camp is moved, not rebuilt.
- **Where it may win:** Long linear dungeons and escorts of lowbies.
- **Where the conventional build stays better:** Short fights where totems are rarely needed.
- **Similar ideas known:** Not in the catalog. No search performed.
- **Why it may be overlooked:** Totemic Call is a renamed and reversed spell from 2 Nov.

#### Novelty assessment

Conventional Resto (CA-SHA-RESTO-RIPTIDE) re-drops totems each pull and leans on Chain Heal. H1-SHA-004 projected defensive totems onto allies, now impossible. Here Healing Stream (+50% with Restorative Totems) and Mana Spring stay up 5 min and Totemic Call teleports the camp to the healer after each move, so totem upkeep becomes one discounted cast instead of four. Merges Phase C Totem-Caravan Shepherd (escort camp) and Ironclad Second (heal crits as armor uptime). Honest label: a meaningful variant of Restoration, not a new engine.

#### Personal recommendation

Starts at 22 with Totemic Call; full at 40 with Riptide and Mana Tide. Worth playing as Howl Stray's dungeon healer.

#### Open questions

- Does Totemic Call keep remaining duration?
- Does Mana Tide restore the caster's own mana?
- Does Thundering Strikes' crit apply to heals?

### C1-ROG-001: Ghoststep Counter-Ambusher

**Dwarf Rogue** · open-ground ambush duelist with counterattack combo points · Novelty: `substantial_evolution` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A/C) + Claude Opus synthesis agent

- **Environments:** solo elites, world PvP, battlegrounds, five-player dungeons, solo questing
- **Primary objective:** Turn Ghostly Strike into a repeatable in-combat stealth opener (Ambush or frontal Garrote without Stealth) while its dodge window and parries convert incoming melee into combo points and disarms.
- **Related historical builds:** H1-ROG-003, H1-ROG-009, H2P-ROG-001, H1-ROG-015 — Cross-model synthesis: Claude Phase C's Gouge-pivot positional loop fused with Hydrogen's Setup/Riposte counter-duelist (H1-ROG-003) through Ghostly Strike's Forever-only stealthless Ambush/Garrote unlock.

#### Why Claude chose it

The Forever Ghostly Strike tooltip quietly makes a stealth opener available in the middle of a fight. Stealth openers are where Subtlety's best talents (Improved Ambush, Initiative, Opportunity) sit, so the usual 'one big hit per fight' becomes 'one per Ghostly Strike cooldown'. The same button raises dodge by 15% for 7s, which is exactly the window Setup (H1-ROG-003's engine) wants. Dwarf was chosen over Gnome on purpose: Artisan's Precision protects the two hits the loop cannot afford to miss (Gouge and Ambush), and Stoneform answers the bleed/poison mirror rogue this build fights in world PvP. Assumption challenged: that Subtlety's opener talents are spent once per engagement.

#### Talent architecture

- **Split:** 13 Assassination / 17 Combat / 21 Subtlety (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Setup | Subtlety | 3/3 | required | dodges during Ghostly Strike's +15% dodge window roll a 45% bonus combo point |
| Opportunity | Subtlety | 5/5 | required | +20% Ambush, Garrote and Backstab damage |
| Improved Ambush | Subtlety | 3/3 | required | +45% crit chance on the stealthless Ambush |
| Dirty Deeds | Subtlety | 2/2 | required | Garrote no longer needs the rear arc and costs 20 less, so a Ghostly Strike-unlocked Garrote works face to face |
| Initiative | Subtlety | 3/3 | required | +1 combo point on Ambush or Garrote |
| Premeditation | Subtlety | 1/1 | supporting | 2 free combo points; also the 20th Subtlety point for Preparation |
| Ghostly Strike | Subtlety | 1/1 | required | engine: +15% dodge for 7s and unlocks one Ambush or Garrote without Stealth |
| Elusiveness | Subtlety | 2/2 | supporting | Vanish and Blind cooldowns -90s: the escape layer |
| Preparation | Subtlety | 1/1 | required | resets Ghostly Strike, Gouge, Vanish, Evasion for a second unlock cycle |
| Lightning Reflexes | Combat | 5/5 | required | +5% dodge feeds Setup outside the Ghostly window |
| Deflection | Combat | 3/3 | required | +6% parry; prerequisite for Riposte |
| Puncturing Wounds | Combat | 3/3 | supporting | Backstab +30% crit and 45% bonus combo point when the rear arc is available (dungeons, post-Gouge) |
| Precision | Combat | 3/3 | supporting | +3% hit; Ambush and Gouge misses break the loop |
| Endurance | Combat | 2/2 | supporting | Sprint and Evasion cooldowns -60% |
| Riposte | Combat | 1/1 | required | parry -> 150% weapon damage and 6s disarm: the second counter trigger |
| Improved Gouge | Assassination | 3/3 | required | +1.5s Gouge: the window to step behind for the unlocked Ambush |
| Malice | Assassination | 5/5 | supporting | +5% crit with attacks and poisons; prerequisite for Lethality |
| Lethality | Assassination | 2/2 | supporting | +20% crit bonus on Gouge, Backstab, Ghostly Strike |
| Remorseless Attacks | Assassination | 2/2 | supporting | after a kill, +40% crit on the next Ghostly Strike/Ambush/Backstab: chain-pull opener |
| Ruthlessness | Assassination | 1/3 | filler | finishers have a chance to add a combo point |

**Optional substitutions:** Ruthlessness 1 -> Improved Slice and Dice 1 if finishers are mostly Slice and Dice.; Puncturing Wounds 3 -> Improved Sprint 2 + Ruthlessness 1 for pure world PvP where the rear arc is rare.; Remorseless Attacks 2 -> Improved Slice and Dice for long dungeon fights where kills are rare.

**Leveling milestones:**

- Level 19: Opportunity, Improved Ambush, Dirty Deeds, Initiative in place; stealth openers are strong but still once per fight.
- Level 24: Ghostly Strike (Subtlety row 4, 15 Subtlety points if Subtlety is filled first): the stealthless Ambush/Garrote unlock turns on and the engine starts.
- Level 30: Preparation (21st Subtlety point): two unlock cycles per hard fight. Combat side (Deflection, Riposte) fills in afterward.
- Level 60: Riposte and Lethality complete the counter layer; Remorseless Attacks makes chain pulls open with a primed crit.

#### Defining mechanical engine

- **Loop:** Ghostly Strike (front, 1 CP, +15% dodge 7s) -> either (a) frontal Garrote via Dirty Deeds (+1 CP Initiative, bleed running) or (b) Gouge (lengthened) -> step behind -> Ambush (+45% crit, +1 CP Initiative, +20% Opportunity) -> finisher. Dodges inside the Ghostly window roll Setup combo points; parries light Riposte (disarm 6s), during which the next Gouge/Ambush cycle is safer. Preparation resets Ghostly Strike and Gouge for a second cycle.
- **Resource engine:** Energy plus combo points that come from three sources other than builders: Initiative on the unlocked opener, Setup on dodges, Premeditation. [Interpretation] This means fewer Sinister Strike-style builders per finisher.
- **How the pieces reinforce each other:** Ghostly Strike is both the defensive window and the opener key, so Setup and the Ambush share one 7s clock. Riposte's disarm covers the Gouge reposition against melee. Artisan's Precision plus Precision lower the miss chance on Gouge and Ambush [Documented: +1% and +3% hit]. Stoneform is the reset against enemy rogues' bleeds and poisons. Remorseless Attacks primes the first Ghostly Strike or Ambush of the next pull after a kill.
- **What interrupts it:** [Unknown] Ghostly Strike's cooldown and Gouge's cooldown in Forever are not in the talent data; the cycle rate depends on them. [Unknown] Whether the unlocked Ambush still requires the rear arc (assumed yes; the frontal Garrote route does not). Gouge-immune or stun-immune elites, targets that turn instantly, and ranged enemies (no parries or dodges to farm) weaken the counter half.

#### Potential advantage

A conventional Subtlety rogue spends its opener talents once per fight and needs Vanish or Shadowmeld to reuse them. This build re-arms the opener every Ghostly Strike, and does it while gaining dodge, so the burst arrives during a defensive window instead of costing one.

#### Trade-offs

No Hemorrhage, Death Mark, Venom or Mutilate; sustained single-target damage between cycles is plain. Combat side gives up Hack and Slash and Adrenaline Rush. The loop is positional and execution-heavy; it is interesting but may be limited against casters and hunters, who give no parries or dodges.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Strong potential | Gouge -> unlocked Ambush ends most single quest mobs early; Remorseless Attacks chains pulls. |
| solo elites | Strong potential | Elites swing at you, feeding Setup and Riposte; Gouge provides the rear arc that solo Backstab rogues lack. |
| sustained grinding | Moderate potential | Energy-efficient openers, but no self-heal; downtime is normal rogue eating. |
| dungeons | Moderate potential | Rear arc is free behind a tank so Puncturing Wounds Backstab works; the counter half rarely triggers when not tanked. |
| healing | Not applicable | No healing. |
| tanking | Limited potential | Avoidance and disarm can hold a loose add briefly; not a tank. |
| world pvp | Strong potential | Melee classes feed Setup and Riposte; a second opener mid-fight surprises players who expect stealth to be spent. Stoneform vs rogue mirrors. |
| battlegrounds | Moderate potential | Good duelist at nodes; casters and hunters starve the counter engine. |
| exploration | Moderate potential | Standard rogue stealth; Find Treasure for chests. |
| resource efficiency | Strong potential | Combo points from Initiative, Setup and Premeditation reduce builder spending [Interpretation]. |
| survivability | Moderate potential | +15% dodge window, Endurance Evasion, Elusiveness Vanish and Stoneform; no self-heal. |
| equipment accessibility | Strong potential | Any dagger main hand for Ambush/Backstab; no weapon-type talent or rare item. |

**Confidence:** documented mechanics: high: every talent effect quoted is in the verified talent text, including Ghostly Strike's stealthless Ambush/Garrote clause.; structural feasibility: high: allocation checked; no conflicting capstones.; speculative interactions: medium: cooldowns of Ghostly Strike and Gouge and the Ambush facing rule are not in the data..

#### Professions

- **Engineering** (`profession_exclusive`): [Interpretation] Engineer-only gadgets (nets, stun devices) as a third control layer when Gouge is on cooldown; Gnome-free, so Dwarf gets no racial skill bonus here.
- **Mining** (`economic`): Feeds Engineering; Mining camp upgrade adds melee AP [Documented in grounding].
- **First Aid** (`crafting_convenience`): Curatives that clear bleeds/poisons extend Stoneform's role between its cooldowns.

#### Equipment

- **Weapons:** Dagger main hand (Ambush, Backstab, Ghostly Strike 180% with a main-hand dagger); any fast off-hand.
- **Stats:** Hit up to the cap first (Precision + Artisan's Precision cover part), then Agility (dodge and crit both feed the engine), then AP.
- **Essential:** ['Main-hand dagger']
- **Consumables:** ['Instant and crippling poisons (vendor)', 'Bandages/curatives']
- **Affordable path:** Quest and dungeon daggers at every bracket.
- **Aspirational:** A fast high-damage dungeon dagger; nothing proc-dependent.

#### Community blind spot

- **Conventional priority:** Subtlety openers are a once-per-fight stealth burst; Combat avoidance is a separate defensive build.
- **This build prioritizes:** Ghostly Strike links the two: the same 7s window is a dodge window for Setup and an armed stealth opener.
- **Where it may win:** Solo elites and melee world PvP, where the enemy keeps swinging and you have no tank to give you the rear arc.
- **Where the conventional build stays better:** Long dungeon boss fights and against ranged classes, where Hemorrhage/Mutilate sustained damage wins.
- **Similar ideas known:** No search performed (rate limit). Catalog: Ghostly Strike appears only as a dodge cooldown.
- **Why it may be overlooked:** The stealthless clause is new in Forever and sits on a talent players already file under 'defensive'.

#### Novelty assessment

H1-ROG-003 and H2P-ROG-001 take Ghostly Strike only for its dodge bonus; H1-ROG-009 regains stealth openers through combat Shadowmeld (Night Elf only). No catalog entry uses the Forever text 'next Ambush or Garrote within 7 sec does not require Stealth', or Dirty Deeds' frontal Garrote as an in-combat bleed opener, or Gouge as a reposition into an unlocked Ambush. The Hydrogen avoidance engine is kept, but its dodge window now also arms a stealth opener.

#### Personal recommendation

Worth trying from level 30, when Ghostly Strike arrives: test one Ghostly Strike -> frontal Garrote cycle on a quest elite. If the Ambush facing rule turns out to be relaxed, the Gouge step becomes optional and the build gets much stronger.

#### Open questions

- Does the Ghostly Strike-unlocked Ambush still require being behind the target?
- Ghostly Strike and Gouge cooldowns in Forever.
- Does Preparation reset Ghostly Strike (it says 'other Rogue abilities', so likely yes)?

### C1-ROG-002: Twin-Sap Pull Architect

**Gnome Rogue** · dungeon pull-shaper and stealth infiltrator · Novelty: `meaningful_variant` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A/C) + Claude Opus synthesis agent

- **Environments:** five-player dungeons, exploration, battlegrounds
- **Primary objective:** Use the rogue's energy and cooldowns as a control budget that removes two pack members by Sap and a third by Blind or gadget before the tank pulls.
- **Related historical builds:** H1-ROG-013, H1-ROG-014, H1-ROG-019, CA-ROG-SAP-CONTROL — Phase A's Quiet Room (shortlisted) made concrete with Quick Getaway's two-target Sap, a talent no catalog build uses.

#### Why Claude chose it

The user wants Gnome Rogue and Engineering in a role that is about playing well rather than parsing. Quick Getaway's 'one more Sap target' is a small tooltip that changes how a five-player pack is handled: two of four mobs removed before anyone is hit. Gnome contributes Engineering Specialization for gadget control and Escape Artist for the exit; Eureka! is deliberately not the engine. Assumption challenged: that a dungeon rogue's value is damage.

#### Talent architecture

- **Split:** 13 Assassination / 15 Combat / 23 Subtlety (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Master of Deception | Subtlety | 3/3 | required | stealth detection resistance for pack-edge scouting |
| Opportunity | Subtlety | 5/5 | supporting | opener damage once the pull is shaped |
| Dirty Tricks | Subtlety | 2/2 | required | Sap and Blind cost -50%; prerequisite for Quick Getaway |
| Camouflage | Subtlety | 3/3 | supporting | faster stealth movement and shorter Stealth cooldown between Saps |
| Serrated Blades | Subtlety | 3/3 | supporting | 9% armor ignore, Rupture +30%; prerequisite for Hemorrhage |
| Quick Getaway | Subtlety | 2/2 | required | engine: two Sapped targets at once, +30% speed for 3s after each Sap |
| Elusiveness | Subtlety | 2/2 | required | Vanish and Blind cooldowns -90s: a third and fourth control slot per pull |
| Ghostly Strike | Subtlety | 1/1 | supporting | dodge window when the leftover add turns on the rogue |
| Preparation | Subtlety | 1/1 | required | resets Blind and Vanish for an emergency second control set |
| Hemorrhage | Subtlety | 1/1 | supporting | builder for the damage phase after control |
| Efficient Strikes | Combat | 2/2 | supporting | Hemorrhage costs 5 less |
| Lightning Reflexes | Combat | 3/5 | supporting | dodge |
| Precision | Combat | 3/3 | supporting | +3% hit |
| Improved Sprint | Combat | 2/2 | supporting | Sprint clears snares: exit after a failed Sap |
| Endurance | Combat | 2/2 | supporting | Sprint and Evasion -60% cooldown |
| Deflection | Combat | 3/3 | filler | parry while peeling |
| Improved Gouge | Assassination | 3/3 | required | longer Gouge: the fifth control tool, usable on a loose add |
| Malice | Assassination | 5/5 | supporting | crit |
| Ruthlessness | Assassination | 3/3 | filler | combo point from finishers |
| Lethality | Assassination | 2/2 | filler | Hemorrhage/Gouge crit damage |

**Optional substitutions:** Lethality 2 -> Remorseless Attacks 2 for solo questing.; Deflection 3 -> Riposte is not affordable without dropping Ghostly Strike; keep Deflection as filler.

**Leveling milestones:**

- Level 20: Dirty Tricks: Sap and Blind at half cost.
- Level 30: Quick Getaway: two Saps at once. The engine turns on.
- Level 40: Preparation: second Blind and Vanish per pull.

#### Defining mechanical engine

- **Loop:** Scout in stealth (Master of Deception, Camouflage) -> Sap target 1, Quick Getaway speed to the far side -> Sap target 2 -> mark a third for Blind or an Engineering gadget -> tank pulls the rest -> Hemorrhage/finisher damage phase; Preparation resets Blind/Vanish if a Sap breaks early.
- **Resource engine:** Energy as control budget (Dirty Tricks halves Sap/Blind cost) and cooldowns (Elusiveness, Preparation).
- **How the pieces reinforce each other:** Expansive Mind +5% energy pays for the control opener and still leaves energy for damage [Interpretation]. Engineering Specialization raises Engineering skill for gadget access [Documented racial]. Escape Artist frees the rogue if a patrol roots it.
- **What interrupts it:** Sap needs humanoid-type targets (vanilla rule, [Unknown] in Forever) and out-of-combat targets; it breaks on damage, so group discipline matters. AoE tanks will break Saps.

#### Potential advantage

Turns pulls that would need a mage's Polymorph or careful line-of-sight into routine pulls; this matters most in groups without a mage.

#### Trade-offs

Personal damage is low (no Mutilate, Adrenaline Rush, Death Mark). Depends on group cooperation; interesting but limited in solo play.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Limited potential | Control tools are wasted on single mobs; damage is mediocre. |
| solo elites | Moderate potential | Two Saps split elite camps into single pulls. |
| sustained grinding | Limited potential | Low damage. |
| dungeons | Strong potential | Removing two or three mobs from a pack before the pull is a direct group safety gain. |
| healing | Not applicable | None. |
| tanking | Not applicable | Not a tank. |
| world pvp | Moderate potential | Two Saps on a pair of gatherers; then Blind and Escape. |
| battlegrounds | Moderate potential | Double-Sap node defenders before allies arrive. |
| exploration | Strong potential | Quick Getaway's speed after each Sap moves through patrols. |
| resource efficiency | Moderate potential | Half-cost Sap/Blind; damage phase is unremarkable. |
| survivability | Moderate potential | Vanish/Blind cooldowns -90s, Preparation, Sprint snare removal, Escape Artist. |
| equipment accessibility | Exceptional potential | No weapon-type dependence. |

**Confidence:** documented mechanics: high: Quick Getaway, Dirty Tricks, Elusiveness, Preparation are in the verified text.; structural feasibility: high: checker OK.; speculative interactions: medium: Sap target-type rules and gadget availability in Forever are unverified..

#### Professions

- **Engineering** (`profession_exclusive`): [Interpretation] Engineer-only control devices as a third control slot; Gnome Engineering Specialization raises skill.
- **Mining** (`economic`): Feeds Engineering.

#### Equipment

- **Weapons:** Any one-hand pair; dagger main hand helps Hemorrhage (145%).
- **Stats:** Hit, then Agility.
- **Essential:** ['None rare']
- **Consumables:** ['Vendor poisons']
- **Affordable path:** Any quest weapons.
- **Aspirational:** None needed.

#### Community blind spot

- **Conventional priority:** Rogue in dungeons = damage dealer who Saps once.
- **This build prioritizes:** Two simultaneous Saps and halved Blind cost make pull control the job.
- **Where it may win:** Groups without a mage or with a fragile healer.
- **Where the conventional build stays better:** Easy AoE pulls and boss fights.
- **Similar ideas known:** No search performed. Catalog has single-Sap control rogues.
- **Why it may be overlooked:** Quick Getaway sits next to damage talents players prefer.

#### Novelty assessment

H1-ROG-013 spends Eureka! on debuff finishers, H1-ROG-014 pre-Saps one healer, H1-ROG-019 uses cheap Sap for farming. Here the second simultaneous Sap plus Elusiveness Blind and Preparation make a whole-pack control plan; Gnome Engineering adds a further gadget slot. Same family as historical control rogues, so it is a variant, not a new engine.

#### Personal recommendation

Worth trying at 30 in a dungeon-focused group; not a solo leveling spec.

#### Open questions

- Does Sap still only work on humanoids in Forever?
- Which Forever Engineering gadgets require the profession to use?

### C1-MAG-001: Spell-Sink Warden

**Gnome Mage** · anti-caster attrition mage · Novelty: `substantial_evolution` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A/C) + Claude Opus synthesis agent

- **Environments:** battlegrounds, world PvP, five-player dungeons
- **Primary objective:** Make enemy spellcasting fund the mage: resisted spells refund mana, landed damage drains a cheaper Mana Shield, and Counterspell shuts the rest.
- **Related historical builds:** H1-MAG-003, H1-MAG-005 — Cross-model synthesis: Claude Phase C's Ward-Wall Spellbreaker (Magic Absorption resist-to-mana) closed into a loop with Hydrogen H1-MAG-003's mana-as-health Mana Shield.

#### Why Claude chose it

Arcane Shielding has two halves; Hydrogen used only the Mana Shield half. The Mage Armor half (+50% resistances) pairs with Magic Absorption's resist refund, so one talent now feeds both the mana-health pool and its refill. Intellect becomes armor (Arcane Resilience), shield capacity (mana) and resist income (2% of a larger pool). Gnome adds Expansive Mind +5% mana and Escape Artist against the roots casters use to hold a mage. Assumption challenged: that a mage beats casters only by out-ranging them.

#### Talent architecture

- **Split:** 31 Arcane / 0 Fire / 20 Frost (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Arcane Resilience | Arcane | 3/3 | required | armor = 75% of Intellect: melee mitigation also reads Intellect |
| Wand Specialization | Arcane | 2/2 | supporting | +25% wand damage for mana-free finishing during five-second-rule gaps |
| Magic Absorption | Arcane | 2/2 | required | engine: +10 all resistances; fully resisted spells restore 2% of total mana (max 1/s) |
| Arcane Concentration | Arcane | 5/5 | required | clearcasts; prerequisite for Arcane Meditation |
| Arcane Subtlety | Arcane | 1/2 | filler | -resistance on own spells |
| Arcane Geometry | Arcane | 2/2 | supporting | +6 yd Arcane range for Counterspell [Assumption: Counterspell is Arcane] |
| Arcane Shielding | Arcane | 2/2 | required | Mana Shield drains 33% less mana per damage; Mage Armor resistances +50% |
| Improved Counterspell | Arcane | 2/2 | required | Counterspell silences 4s |
| Arcane Meditation | Arcane | 3/3 | required | 50% regen while casting |
| Presence of Mind | Arcane | 1/1 | supporting | instant Polymorph or emergency cast |
| Arcane Mind | Arcane | 5/5 | required | +10% Intellect: bigger pool for Mana Shield and Magic Absorption's 2% |
| Arcane Instability | Arcane | 3/3 | supporting | +3% damage and crit |
| Frost Warding | Frost | 2/2 | required | Frost Ward 20% chance to negate the warded spell; Ice Barrier/Frost Ward absorb +20% |
| Precision | Frost | 3/3 | supporting | +6% spell hit |
| Frostbite | Frost | 3/3 | supporting | chill -> freeze for peel |
| Improved Frost Nova | Frost | 2/2 | supporting | Nova cooldown -4s |
| Permafrost | Frost | 3/3 | supporting | longer chills |
| Ice Shards | Frost | 1/5 | filler | frost crit damage |
| Frost Channeling | Frost | 3/3 | supporting | Frost spells -15% mana |
| Ice Block | Frost | 1/1 | supporting | last resort |
| Arctic Reach | Frost | 2/2 | filler | Frost Nova radius |

**Optional substitutions:** Arcane Geometry 2 -> Improved Channeling 2 if Counterspell turns out not to be Arcane-school for range purposes.

**Leveling milestones:**

- Level 20: Magic Absorption and Arcane Concentration.
- Level 25: Arcane Shielding and Improved Counterspell (row 4): the loop turns on.
- Level 40: Arcane Mind and Instability complete; Frost side (Frost Warding, Ice Block) fills 41-60.

#### Defining mechanical engine

- **Loop:** Mage Armor (resistances x1.5) and Frost Ward up -> enemy caster opens; full resists refund 2% max mana each (1/s cap) -> landed hits drain Mana Shield at -33% mana per damage -> Counterspell (4s silence) the healer or main caster -> Polymorph a second -> wand or Frostbolt finish while Arcane Meditation regenerates.
- **Resource engine:** Mana is both health (Mana Shield) and ammunition, and part of its income is the opponent's casting.
- **How the pieces reinforce each other:** Arcane Mind and Expansive Mind enlarge the pool, which enlarges both Mana Shield capacity and each 2% refund. Arcane Resilience makes the same Intellect into armor against melee.
- **What interrupts it:** [Unknown] Full-resist frequency in Forever and whether Frost Ward negation counts as a full resist. Resist rolls only help against spells; physical damage drains the shield at the normal cheaper rate. 1/s cap on refunds.

#### Potential advantage

Against caster-heavy groups the mage should last longer per mana than a burst mage, and denies healers with a 4s silence.

#### Trade-offs

Low burst; poor into rogues and warriors except for Frost peel. The resist refund is probabilistic. Interesting but likely situational.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Moderate potential | Safe Frostbolt/wand leveling; nothing special. |
| solo elites | Situational potential | Strong only against caster elites. |
| sustained grinding | Moderate potential | Arcane Meditation and wand finishes. |
| dungeons | Situational potential | Counterspell duty on caster packs. |
| healing | Not applicable | None. |
| tanking | Limited potential | Can hold a caster mob on itself briefly. |
| world pvp | Strong potential | Caster duels: priests, warlocks, shamans feed the resist refund. |
| battlegrounds | Strong potential | Healer silence plus a long-lasting shield on contested nodes. |
| exploration | Moderate potential | Standard mage mobility. |
| resource efficiency | Strong potential | Opponent-funded refunds plus 50% regen while casting [Interpretation]. |
| survivability | Strong potential | Layered: resist, Mana Shield, Frost Ward, Ice Block, Nova, Escape Artist. |
| equipment accessibility | Exceptional potential | Intellect gear only; no rare items. |

**Confidence:** documented mechanics: high: Magic Absorption, Arcane Shielding, Frost Warding texts verified.; structural feasibility: high: checker OK.; speculative interactions: medium: resist frequency and Frost Ward interaction unknown..

#### Professions

- **Tailoring** (`profession_exclusive`): Cloak Embroidery (Stamina or spell power) on own cloak [Documented in grounding; exclusivity Interpretation].
- **Enchanting** (`profession_exclusive`): Self-only ring enchants (Intellect or Stamina) [Documented in grounding].

#### Equipment

- **Weapons:** Staff or one-hand and off-hand; a wand.
- **Stats:** Intellect, Stamina, resistance gear where available.
- **Essential:** ['Wand']
- **Consumables:** ['Mana potions']
- **Affordable path:** Quest cloth.
- **Aspirational:** None required.

#### Community blind spot

- **Conventional priority:** Mage vs caster = burst first or kite.
- **This build prioritizes:** Absorb and refund the enemy's spells instead.
- **Where it may win:** Long fights against casters and healers.
- **Where the conventional build stays better:** Against melee and in fast burst games.
- **Similar ideas known:** No search performed.
- **Why it may be overlooked:** Magic Absorption looks like a minor resistance talent.

#### Novelty assessment

H1-MAG-003 converts the gnome mana pool into health but refills it with Fire crit refunds. Here the refill comes from the opponent: every fully resisted spell returns 2% of total mana, and Arcane Shielding raises Mage Armor resistances by 50% while making Mana Shield 33% cheaper. Magic Absorption, Frost Ward negation and Improved Counterspell appear in no catalog build.

#### Personal recommendation

Try at 30 in battlegrounds against caster-heavy teams; measure how often 'Resist' appears before committing.

#### Open questions

- Does Frost Ward's negation trigger Magic Absorption?
- Is Mage Armor baseline in Forever at the same level?

### C1-MAG-002: Rime Detonator

**Gnome Mage** · charge-and-detonate point-blank Frost mage · Novelty: `genuine_new_discovery` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A/C) + Claude Opus synthesis agent

- **Environments:** solo elites, five-player dungeons, world PvP, solo questing
- **Primary objective:** Charge Winter's Chill on a target with Frostbolts at range, then step into point-blank and detonate a Shatter-critting Cone of Cold under Ice Barrier.
- **Related historical builds:** H1-MAG-001, H1-MAG-004 — Winter's Chill (a stored Cone of Cold multiplier) is in no catalog build; historical Frost mages spend Frozen states on Ice Lance or melee imbues.

#### Why Claude chose it

Winter's Chill is a battery: each Frostbolt stores damage for the next Cone. That gives Frost a charge/discharge rhythm. Shatter makes the discharge better when Frost Nova has frozen the pack, so a single Cone is both the stored single-target payoff and a pack-wide crit. Gnome: Eureka! amplifies the non-periodic Cone (+10%) and discounts it; Escape Artist breaks the roots that would stop the step-in. It touches the user's caster/melee-range interest without relying on Coldflame Saber.

#### Talent architecture

- **Split:** 17 Arcane / 0 Fire / 34 Frost (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Improved Frostbolt | Frost | 5/5 | required | faster Frostbolt: the stacking spell |
| Precision | Frost | 3/3 | supporting | +6% hit |
| Frostbite | Frost | 3/3 | supporting | 15% chill -> 5s freeze |
| Improved Frost Nova | Frost | 2/2 | supporting | Nova cooldown -4s: freeze before detonation |
| Ice Lance | Frost | 1/1 | required | prerequisite for Fingers of Frost; empowered Lance adds Winter's Chill |
| Frost Channeling | Frost | 3/3 | supporting | Frost spells -15% mana |
| Shatter | Frost | 3/3 | required | +50% crit on Frozen targets: Nova -> Cone crits on the whole frozen pack |
| Arctic Reach | Frost | 2/2 | required | Cone of Cold and Frost Nova radius +20% |
| Cold Snap | Frost | 1/1 | required | second Nova + Cone cycle; prerequisite for Ice Barrier |
| Fingers of Frost | Frost | 2/2 | required | chill -> next 2 spells treat target as Frozen |
| Improved Cone of Cold | Frost | 3/3 | required | Cone of Cold +35% damage |
| Winter's Chill | Frost | 5/5 | required | engine: Frostbolt and FoF Ice Lance stack +20% Cone damage taken and +7% spell damage per stack, up to 5 |
| Ice Barrier | Frost | 1/1 | required | absorb, +15/+5% Frost damage, no pushback: lets the mage stand point-blank |
| Arcane Resilience | Arcane | 3/3 | supporting | Intellect -> armor for the point-blank phase |
| Improved Channeling | Arcane | 2/5 | filler | row 1 point toward Arcane row 2 |
| Arcane Concentration | Arcane | 5/5 | required | clearcasts; prerequisite for Arcane Meditation |
| Missile Barrage | Arcane | 2/2 | supporting | Frostbolt 20% -> free fast Arcane Missiles while stacks build |
| Arcane Subtlety | Arcane | 2/2 | filler | row 2 points |
| Magic Absorption | Arcane | 1/2 | filler | resistances |
| Arcane Meditation | Arcane | 2/3 | supporting | regen while casting |

**Optional substitutions:** Improved Channeling 2 -> Wand Specialization 2 for wand finishing.; Magic Absorption 1 -> another Arcane row 1-2 rank; any keeps the row-4 gate.

**Leveling milestones:**

- Level 15: Frostbite, Improved Frost Nova: Nova + Cone leveling.
- Level 25: Shatter, Arctic Reach, Ice Lance.
- Level 30: Fingers of Frost, Improved Cone of Cold, Cold Snap (Frost row 5).
- Level 35: Winter's Chill (Frost row 6, if Frost is filled first): the stored detonation turns on.
- Level 40: Ice Barrier (31st Frost point): stable point-blank phase; Arcane points follow.

#### Defining mechanical engine

- **Loop:** Ice Barrier -> Frostbolt x3-5 as the target approaches (each adds a Winter's Chill stack; Fingers of Frost procs -> Ice Lance also adds stacks) -> Frost Nova when in range (Shatter armed on everything) -> Eureka! -> Cone of Cold detonation -> Cold Snap for a second Nova + Cone if needed.
- **Resource engine:** Stored stacks on the target (up to 5) and mana; Missile Barrage gives free Arcane Missiles on Frostbolt procs.
- **How the pieces reinforce each other:** Fingers of Frost serves two payoffs (Ice Lance damage and an extra stack). Permafrost is not needed because Frostbite + Nova provide the freeze. Ice Barrier's +20% Frost damage while shielded also lifts the Cone.
- **What interrupts it:** [Unknown] Whether Winter's Chill per-stack values are additive. Only the stacked target receives the bonus; other targets get Shatter but not stacks. Requires a target that comes to you or a freeze to walk into.

#### Potential advantage

Front-loads damage into one Cone instead of relying on Ice Lance shatter windows, and that Cone also hits a frozen pack.

#### Trade-offs

Long setup (up to 5 Frostbolts). Engine only from level 35. No Comprehension melee payoff.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Moderate potential | Engine arrives mid-leveling; before 35 it is a normal Nova/Cone frost mage. |
| solo elites | Strong potential | Elites come to you during the Frostbolt charge; one stored Cone ends the fight. |
| sustained grinding | Strong potential | Pack pulls: Nova + Shatter Cone on all, stacked target dies first. |
| dungeons | Moderate potential | Good on packs; threat risk from burst [Interpretation]. |
| healing | Not applicable | None. |
| tanking | Not applicable | None. |
| world pvp | Strong potential | Opponents closing on a mage take a stored detonation; Escape Artist protects the step-in. |
| battlegrounds | Moderate potential | Node defense against melee rushes. |
| exploration | Moderate potential | Standard. |
| resource efficiency | Moderate potential | Frost Channeling, Missile Barrage free missiles, clearcasts. |
| survivability | Strong potential | Ice Barrier with Cold Snap, Ice Block, Nova, Arcane Resilience armor. |
| equipment accessibility | Exceptional potential | Any caster gear. |

**Confidence:** documented mechanics: high: Winter's Chill, Improved Cone of Cold, Ice Barrier texts verified.; structural feasibility: high: checker OK; Fingers of Frost has Ice Lance.; speculative interactions: medium: stack math and Frozen-state interaction with Cone untested..

#### Professions

- **Engineering** (`profession_exclusive`): [Interpretation] Engineer-only gadgets as a non-mana root/stun when Nova and Cold Snap are both down; Gnome skill bonus.
- **Tailoring** (`profession_exclusive`): Cloak Embroidery on own cloak; Cloth Scavenging supplies.

#### Equipment

- **Weapons:** Staff or one-hand + off-hand.
- **Stats:** Spell damage, Intellect, Stamina.
- **Essential:** []
- **Consumables:** ['Mana potions']
- **Affordable path:** Quest cloth.
- **Aspirational:** None required.

#### Community blind spot

- **Conventional priority:** Frost mages kite and spend Frozen on Ice Lance.
- **This build prioritizes:** Store damage for a point-blank Cone.
- **Where it may win:** Approaching melee and packs.
- **Where the conventional build stays better:** Pure kiting against ranged.
- **Similar ideas known:** No search performed.
- **Why it may be overlooked:** Cone of Cold is viewed as a leveling spell.

#### Novelty assessment

H1-MAG-001 uses Shatter/Frozen for Coldflame Saber melee and Ice Lance; H1-MAG-004 fishes procs with Frostfire. Here Fingers of Frost is spent to add Winter's Chill stacks, the payoff is Cone of Cold (a spell no catalog build centers), and Ice Barrier's no-pushback clause makes the point-blank phase stable.

#### Personal recommendation

Commit at 35 when Winter's Chill arrives; before then level as Nova/Cone frost.

#### Open questions

- Are Winter's Chill stacks consumed by any Cone or only one that hits the stacked target?
- Does Eureka! multiply with Winter's Chill?

### C1-MAG-003: Reservoir Capacitor

**Gnome Mage** · maximum-mana burst caster · Novelty: `genuine_new_discovery` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A/C) + Claude Opus synthesis agent

- **Environments:** solo elites, five-player dungeons, exploration, solo questing
- **Primary objective:** Treat maximum mana and Intellect as damage stats: charge Arcane Blast stacks (Intellect as spell damage) inside Eureka!, then discharge with Arcane Wrath (5% of maximum mana as spell damage) and free Missile Barrage missiles.
- **Related historical builds:** H1-MAG-003, H1-MAG-005, CA-MAG-ARCANE-BLAST-CYCLE — Merges Phase B's shortlisted Capacitor Arcanist (Arcane Blast charged in Eureka!) with Phase C's Arcane Wrath max-mana payoff; the catalog lists Arcane Blast stacking only as a fragment and has no Arcane Wrath.

#### Why Claude chose it

Gnome Expansive Mind (+5% max mana) is normally sustain. Arcane Wrath reads maximum, not current, mana, so a gnome's racial becomes damage, and spending mana does not weaken the payoff. Arcane Blast stacks read Intellect. Eureka! (-10% cost, +10% non-periodic damage) lands on the most expensive part of the cycle, the 3rd and 4th stacked Blasts. Comprehension Familiars (+Intellect companions per grounding) would add to both scalers [Interpretation].

#### Talent architecture

- **Split:** 31 Arcane / 10 Fire / 10 Frost (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Improved Channeling | Arcane | 5/5 | supporting | Arcane Blast and Arcane Wrath 70% pushback protection |
| Arcane Concentration | Arcane | 5/5 | required | clearcast on the most expensive stacked Blast |
| Missile Barrage | Arcane | 2/2 | required | Arcane Blast 40% -> free fast Arcane Missiles |
| Arcane Subtlety | Arcane | 1/2 | filler | spell resistance reduction |
| Arcane Blast | Arcane | 1/1 | required | engine: each cast +12% Intellect as spell damage, cost +100%, 4 stacks, 18s |
| Arcane Impact | Arcane | 3/3 | supporting | +6% Arcane crit |
| Arcane Wrath | Arcane | 1/1 | required | payoff: +5% of maximum mana as spell damage |
| Arcane Meditation | Arcane | 3/3 | supporting | 50% regen while casting |
| Presence of Mind | Arcane | 1/1 | supporting | instant Wrath or Blast; prerequisite for Arcane Power |
| Arcane Mind | Arcane | 5/5 | required | +10% Intellect, +100% Arcane crit bonus |
| Arcane Instability | Arcane | 3/3 | supporting | +3% damage and crit |
| Arcane Power | Arcane | 1/1 | supporting | 15s +30% damage, +30% cost: the short-fight opener |
| Accelerant | Fire | 5/5 | required | Arcane Wrath cast time -0.5s |
| Incineration | Fire | 5/5 | supporting | Arcane Blast +10% crit |
| Precision | Frost | 3/3 | supporting | +6% hit |
| Frost Warding | Frost | 2/2 | filler | Ice Barrier/Frost Ward absorb, armor |
| Improved Frost Nova | Frost | 2/2 | supporting | peel |
| Permafrost | Frost | 3/3 | filler | longer chills |

**Optional substitutions:** Permafrost 3 -> Frostbite 3 for freeze peel.

**Leveling milestones:**

- Level 20: Arcane Blast (Arcane row 3).
- Level 25: Arcane Wrath (row 4): charge/discharge turns on.
- Level 31: Arcane Mind (row 5); Arcane Power at the 31st Arcane point (level 40).

#### Defining mechanical engine

- **Loop:** Eureka! -> Arcane Blast x2-3 (stacks of 12% Int spell damage; Missile Barrage procs) -> Arcane Wrath (Accelerant-shortened; +5% max mana spell damage plus stacked Int bonus [Assumption: stack bonus applies to other spells]) -> free Arcane Missiles -> let stacks expire (18s) before cost spirals -> wand or Frost peel while mana recovers.
- **Resource engine:** Maximum mana (damage) vs current mana (cost) separated; Arcane Blast's +100% per stack is the throttle.
- **How the pieces reinforce each other:** Expansive Mind and Arcane Mind raise both scalers; Arcane Concentration clearcasts are best spent on a 3-4 stack Blast.
- **What interrupts it:** [Unknown] Whether Arcane Blast's spell damage buff applies to Arcane Wrath and Missiles. Stacked Blast cost spirals quickly; long fights are poor.

#### Potential advantage

Short fights (solo elites, PvP burst) get a large stored burst that scales with stats gnome mages already stack.

#### Trade-offs

Weak sustain; deep Arcane leaves only 20 points of utility. Interesting but limited in long dungeon fights.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Moderate potential | Fine burst per pull, mana-hungry. |
| solo elites | Strong potential | Short, decisive fights fit the charge cycle. |
| sustained grinding | Limited potential | Cost spiral. |
| dungeons | Moderate potential | Burst on pulls; threat risk. |
| healing | Not applicable | None. |
| tanking | Not applicable | None. |
| world pvp | Moderate potential | Presence of Mind + Arcane Power opener; pushback protection. |
| battlegrounds | Moderate potential | Burst caster. |
| exploration | Moderate potential | Standard. |
| resource efficiency | Limited potential | Deliberately expensive cycle. |
| survivability | Limited potential | Little defense beyond Nova. |
| equipment accessibility | Exceptional potential | Intellect gear only. |

**Confidence:** documented mechanics: high: Arcane Blast, Arcane Wrath, Missile Barrage verified.; structural feasibility: high: checker OK.; speculative interactions: medium: cross-spell application of the Blast buff unknown..

#### Professions

- **Enchanting** (`profession_exclusive`): Self-only Intellect ring enchants raise both scalers.
- **Tailoring** (`profession_exclusive`): Cloak Embroidery; Cloth Scavenging.

#### Equipment

- **Weapons:** Staff.
- **Stats:** Intellect first (unusual for a damage mage), then spell damage.
- **Essential:** []
- **Consumables:** ['Mana potions', 'Intellect elixirs']
- **Affordable path:** Intellect quest cloth.
- **Aspirational:** None required.

#### Community blind spot

- **Conventional priority:** Intellect is a mana stat.
- **This build prioritizes:** Intellect and max mana are the damage stats.
- **Where it may win:** Short fights.
- **Where the conventional build stays better:** Long fights.
- **Similar ideas known:** No search performed.
- **Why it may be overlooked:** Arcane Blast is assumed to be a raid mana sink.

#### Novelty assessment

H1-MAG-003 uses the larger gnome pool as health; here the same pool is a damage stat (Arcane Wrath) while current mana is the cost. Arcane Blast stacks convert Intellect to spell damage. Neither talent appears in any historical build.

#### Personal recommendation

Testable from 25; worth playing if Arcane Blast's buff carries to Wrath.

#### Open questions

- Does Arcane Blast's Intellect spell damage apply to Arcane Wrath?
- Do Comprehension Familiars' Intellect count for Arcane Wrath?

### C1-DRU-901: Furor Battery Warden

**Night Elf Druid** · caster-time-charges-cat hybrid off-healer · Novelty: `substantial_evolution` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A/C) + Claude Opus synthesis agent

- **Environments:** five-player dungeons, solo elites, world PvP, battlegrounds, solo questing
- **Primary objective:** Make every second spent healing in caster form charge Cat energy (Furor's 10 per second), so the druid alternates full-energy Cat bursts with HoT/Bloom windows and wastes neither.
- **Related historical builds:** H1-DRU-001, H1-DRU-002, CA-DRU-MELD-FORMSWAP — Cross-model synthesis: Claude's shortlisted Moonshadow Switchblade form-swap (combat Shadowmeld as the aggro bridge) with Hydrogen's Bloom pre-HoT escort (H1-DRU-002), powered by Forever Furor's time-outside-form energy, which no catalog build uses.

#### Why Claude chose it

Forever's Furor text is a battery: 'restores 100% of the Energy you had when last in Cat Form, plus 10 Energy per second spent outside Bear Form, up to 100'. Ten seconds of caster healing is a full Cat bar. Bloom and Genesis make the HoTs placed in that window keep working in Cat. Natural Instinct (+25% Intellect as healing) and Natural Shapeshifter (-30% shift cost) make both halves cheap. Night Elf: Shadowmeld in combat drops aggro when shifting out to heal (Moonshadow's idea), Elune's Light lines up with the 100-energy dump.

#### Talent architecture

- **Split:** 5 Balance / 22 Feral Combat / 24 Restoration (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Furor | Feral Combat | 5/5 | required | engine: entering Cat restores last Cat energy +10 energy per second spent outside Bear, up to 100; +10 rage on Bear shift |
| Feral Swiftness | Feral Combat | 2/2 | supporting | Cat speed and dodge |
| Thick Hide | Feral Combat | 3/3 | supporting | form armor |
| Sharpened Claws | Feral Combat | 2/2 | required | +6% form crit; prerequisite for Blood Frenzy |
| Savage Fury | Feral Combat | 2/2 | supporting | +10% Claw/Rake/Shred |
| Shredding Attacks | Feral Combat | 1/3 | filler | cheaper Shred |
| Blood Frenzy | Feral Combat | 2/2 | required | Cat combo-point crits add a combo point: the 100-energy dump converts fast |
| Predatory Strikes | Feral Combat | 3/3 | supporting | form AP |
| Natural Instinct | Feral Combat | 2/2 | required | spell healing +25% of Intellect: the caster half scales |
| Heart of the Wild | Restoration | 5/5 | supporting | +10% Intellect; Cat Strength |
| Natural Shapeshifter | Restoration | 3/3 | required | shapeshift mana -30%: each swap is cheap |
| Reflection | Restoration | 3/3 | supporting | regen while casting |
| Bloom | Restoration | 1/1 | required | expiring Rejuvenation/Regrowth heals 100% Spirit: heals land while in Cat |
| Gift of Nature | Restoration | 5/5 | supporting | +10% healing |
| Improved Rejuvenation | Restoration | 3/3 | supporting | Rejuvenation +15% |
| Swiftmend | Restoration | 1/1 | required | instant consume of a HoT during the caster window |
| Living Spirit | Restoration | 3/3 | supporting | +15% Spirit: bigger Bloom |
| Genesis | Balance | 5/5 | supporting | +10% periodic healing and damage |

**Optional substitutions:** Genesis 5 -> Starlight Wrath for more caster damage while charging.; Living Spirit 3 -> Tranquil Spirit for cheaper Healing Touch.

**Leveling milestones:**

- Level 10: Furor: the battery works from the first talent points.
- Level 20: Cat Form available; caster-to-Cat at full energy.
- Level 30: Bloom and Natural Shapeshifter (Restoration rows 2-3).
- Level 45: Swiftmend and Living Spirit; Feral side (Blood Frenzy) completes by 60.

#### Defining mechanical engine

- **Loop:** Caster: Rejuvenation + Regrowth on self/ally (Bloom primed), Wrath or Moonfire while energy charges (10/s) -> Cat at up to 100 energy -> Rake/Claw/Shred burst with Blood Frenzy extra combo points -> finisher -> when energy is low or someone needs healing: Shadowmeld (drop aggro) or just shift -> Swiftmend/refresh HoTs (Furor recharges) -> repeat. Bear shift gives +10 rage when an add needs holding.
- **Resource engine:** Time out of form converts to energy; mana pays only for spells and discounted shifts.
- **How the pieces reinforce each other:** HoTs and Bloom keep healing during the Cat phase; Furor makes the caster phase recharge Cat; Blood Frenzy spends the 100 energy efficiently; Natural Instinct scales the heals off Intellect gear the Cat half does not need [Interpretation].
- **What interrupts it:** [Unknown] Whether Furor's 'energy per second outside Bear' accrues in combat and during travel form. Shift global cooldowns cost time. Shapeshift mana still matters on long fights.

#### Potential advantage

Unlike a pure Feral, idle healing time is not wasted energy; unlike a Shifting Power weaver, energy costs no mana.

#### Trade-offs

Neither half is top-tier; no Wild Growth, Lacerate, Leader of the Pack. Best as a dungeon off-healer/DPS, not a main healer.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Strong potential | HoT, fight in Cat, Bloom heals mid-fight; low downtime. |
| solo elites | Moderate potential | Alternation plus Shadowmeld resets. |
| sustained grinding | Strong potential | Mana-light cycle with self-HoTs. |
| dungeons | Moderate potential | Off-healer who contributes Cat damage between heals. |
| healing | Moderate potential | HoTs, Bloom, Swiftmend; no deep Resto capstone. |
| tanking | Limited potential | Emergency Bear with Furor rage. |
| world pvp | Moderate potential | Heal-in-caster, burst-in-Cat; Moonkin-free. |
| battlegrounds | Moderate potential | Flexible support. |
| exploration | Moderate potential | Cat stealth, Feral Swiftness. |
| resource efficiency | Strong potential | Energy from time rather than mana. |
| survivability | Moderate potential | Self-HoTs and Shadowmeld. |
| equipment accessibility | Strong potential | Leather with Agility and Intellect; any weapon. |

**Confidence:** documented mechanics: high: Furor, Bloom, Natural Instinct verified.; structural feasibility: high: checker OK.; speculative interactions: medium: Furor accrual details untested..

#### Professions

- **Leatherworking** (`profession_exclusive`): Temporary bracer kits (AP or spell power), swap by role.
- **Skinning** (`economic`): Supply; Skinning camp crit buff.

#### Equipment

- **Weapons:** Staff or two-hand (weapon procs work in form).
- **Stats:** Agility and Intellect, then Spirit for Bloom.
- **Essential:** []
- **Consumables:** ['Mana potions (usable in form)']
- **Affordable path:** Leather quest gear.
- **Aspirational:** None.

#### Community blind spot

- **Conventional priority:** Druids pick a form and stay.
- **This build prioritizes:** Caster time is cat fuel.
- **Where it may win:** Dungeons with light healing needs, solo questing.
- **Where the conventional build stays better:** Hard healing or tanking.
- **Similar ideas known:** No search performed.
- **Why it may be overlooked:** Furor reads like a minor shift bonus.

#### Novelty assessment

H1-DRU-001 weaves without powershifting by spending mana for energy (Shifting Power). Furor instead converts time spent outside Cat (casting, healing) into energy, so the caster phase is itself the cat resource and costs no mana. H1-DRU-002's Bloom keeps healing while the druid is in Cat.

#### Personal recommendation

Try from 20 (Cat Form); stick with it if Furor accrues in combat as written.

#### Open questions

- Does Furor accrue during combat and in Travel/Aquatic form?
- Does entering Cat cancel the restore if shifted from Bear?

### C1-PAL-901: Verdict Lock Arbiter

**Dwarf Paladin** · stun-window double-judgement striker · Novelty: `genuine_new_discovery` · Generated by: Claude Opus 5.5 via native HowlDream (Phase A/C) + Claude Opus synthesis agent

- **Environments:** solo elites, world PvP, battlegrounds, five-player dungeons, solo questing
- **Primary objective:** Fit two empowered Seal of Command judgements (Judgement plus Swift Judgement) into every stun or incapacitate the paladin or the group applies.
- **Related historical builds:** H1-PAL-001, H1-PAL-002, H2P-PAL-001 — The catalog explicitly lists Judgement of Command interactions as unexplored; no build uses Seal of Command's doubled judgement on stunned targets or Swift Judgement's independent cooldown.

#### Why Claude chose it

Phase A's Bulwark Verdict named 'Judgement of Command' but spent it on a Shieldsworn tank. Read literally, Seal of Command's judgement roughly doubles (68-73 -> 137-145) on a stunned or incapacitated target, and Swift Judgement is a second judgement off a separate cooldown that does not consume the Seal. Every stun becomes a two-judgement window. Improved Hammer of Justice and Repentance supply windows; rogues' and warriors' stuns in a group supply more. Dwarf: Artisan's Precision for hit, Stoneform for bleeds/poisons. Assumption challenged: that judgements are a fixed-rotation filler.

#### Talent architecture

- **Split:** 11 Holy / 16 Protection / 24 Retribution (51) · **Status:** `complete_rank_verified`
- **Status note:** talent_check.py: OK

| Talent | Tree | Ranks | Role | Notes |
| --- | --- | --- | --- | --- |
| Divine Strength | Holy | 5/5 | supporting | +10% Strength |
| Improved Seals | Holy | 5/5 | required | +15% seal and judgement damage |
| Holy Conduit | Holy | 1/2 | filler | cheaper Consecration/Exorcism/Hammer of Wrath |
| Divine Intellect | Protection | 5/5 | filler | mana pool for double judgements |
| Precision | Protection | 3/3 | supporting | +3% hit |
| Sacred Duty | Protection | 2/2 | supporting | Templar's Bulwark and Divine Shield cooldowns -60s |
| Templar's Bulwark | Protection | 1/1 | required | absorb = 100% max health; prerequisite for Swift Judgement |
| Improved Hammer of Justice | Protection | 3/3 | required | HoJ cooldown -15s: more stun windows |
| Toughness | Protection | 1/5 | filler | armor |
| Swift Judgement | Protection | 1/1 | required | engine: a second Judgement that does not consume the Seal and does not share Judgement's cooldown |
| Benediction | Retribution | 5/5 | supporting | instant spells -10% mana |
| Improved Judgement | Retribution | 2/2 | supporting | Judgement cooldown -2s |
| Sanctified Judgement | Retribution | 3/3 | required | Judgement returns 60% of the seal's mana |
| Conviction | Retribution | 3/3 | supporting | +6% crit feeds Vengeance |
| Seal of Command | Retribution | 1/1 | required | engine: judgement deals 137-145 instead of 68-73 to stunned or incapacitated targets |
| Pursuit of Justice | Retribution | 1/2 | filler | speed |
| Sacred Arbiter | Retribution | 1/1 | supporting | Holy Strike +20% and refreshes Judgement effects |
| Two-Handed Weapon Specialization | Retribution | 3/3 | supporting | +6% Physical and Holy damage with 2H |
| Eye for an Eye | Retribution | 1/2 | filler | crit reflection |
| Repentance | Retribution | 1/1 | required | second incapacitate window (humanoids) |
| Vengeance | Retribution | 3/3 | supporting | +3% per crit stack, up to 5 |

**Optional substitutions:** Divine Intellect 5 -> Redoubt 5 is pointless with a 2H; keep or swap for Spiritual Focus (Holy row 1) for Flash of Light pushback.; Eye for an Eye 1 -> Vindication 1.

**Leveling milestones:**

- Level 20: Seal of Command (Retribution row 3, 11th point).
- Level 30: Repentance and Vengeance (Retribution row 5).
- Level 46: Templar's Bulwark -> Swift Judgement (16 Protection points after 24 Retribution): double judgement windows begin. Taking Protection earlier delays Repentance.

#### Defining mechanical engine

- **Loop:** Seal of Command up -> Hammer of Justice (stun) -> Judgement + Swift Judgement both on the stunned target (empowered values) -> Holy Strike (Sacred Arbiter) -> Repentance on a humanoid when HoJ is down -> Judgement (the damage wakes it; first hit lands on an incapacitated target [Interpretation]) -> Vengeance crit stacks carry the damage. Sanctified Judgement returns 60% of the seal cost each judgement.
- **Resource engine:** Stun windows (HoJ, Repentance, allies' stuns) and two independent judgement cooldowns; mana is mostly refunded.
- **How the pieces reinforce each other:** Conviction crits build Vengeance; Improved Seals boosts both judgements and seal procs; Templar's Bulwark (needed for Swift Judgement) doubles as a defensive cooldown, shortened by Sacred Duty.
- **What interrupts it:** [Unknown] Seal of Command's baseline judgement cooldown and HoJ/Repentance cooldowns in Forever. Stun-immune targets (many bosses) remove the bonus. Repentance only works on humanoids and breaks on damage, so only the first judgement benefits.

#### Potential advantage

In groups with stuns (rogues, warriors, Impact mages) the paladin gets frequent double-value judgements without its own cooldowns.

#### Trade-offs

No Holy Shock, no Champion of the Light, no Unsealed Wrath; limited healing. Damage depends on stun availability.

#### Speculative effectiveness

| Area | Rating | Reasoning |
| --- | --- | --- |
| solo leveling | Strong potential | HoJ + double judgement opener ends many quest mobs. |
| solo elites | Strong potential | Elites are usually stunnable; two windows per minute plus Templar's Bulwark. |
| sustained grinding | Moderate potential | Sanctified Judgement keeps mana manageable. |
| dungeons | Moderate potential | Trash stuns from the group; bosses often immune. |
| healing | Limited potential | Baseline Flash of Light only. |
| tanking | Limited potential | Templar's Bulwark helps, not a tank build. |
| world pvp | Strong potential | Stun into two empowered judgements is a burst that players do not expect from a Retribution paladin. |
| battlegrounds | Strong potential | Pairs with teammates' stuns; Repentance on humanoid healers. |
| exploration | Moderate potential | Pursuit of Justice speed. |
| resource efficiency | Strong potential | 60% seal mana refund per judgement. |
| survivability | Strong potential | Plate, Templar's Bulwark with shorter cooldown, Divine Shield, Stoneform. |
| equipment accessibility | Strong potential | Any 2H weapon; Seal of Command scales with weapon damage. |

**Confidence:** documented mechanics: high: Seal of Command and Swift Judgement texts verified.; structural feasibility: high: checker OK.; speculative interactions: medium: cooldown values and Repentance/judgement timing unverified..

#### Professions

- **Blacksmithing** (`profession_exclusive`): Belt socket buckles; portable Repair All for long solo routes [Documented in grounding].
- **Mining** (`economic`): Feeds Blacksmithing.

#### Equipment

- **Weapons:** Slow two-handed weapon (Seal of Command scales on weapon damage).
- **Stats:** Strength, crit, hit.
- **Essential:** ['Two-handed weapon']
- **Consumables:** ['Vendor sharpening stones']
- **Affordable path:** Quest two-handers.
- **Aspirational:** Slow dungeon two-hander.

#### Community blind spot

- **Conventional priority:** Retribution judges on cooldown in a fixed rotation.
- **This build prioritizes:** Judgements are saved for stun windows, and there are two of them.
- **Where it may win:** Group play with stuns; PvP.
- **Where the conventional build stays better:** Stun-immune bosses.
- **Similar ideas known:** No search performed.
- **Why it may be overlooked:** Swift Judgement sits in the Protection tree and reads like a tank tool.

#### Novelty assessment

H1-PAL-001 is Shieldsworn spell-block, H1-PAL-002 Intellect-to-spell-power Holy Shock, H2P-PAL-001 Reckoning swings. This build takes a Protection-tree talent (Swift Judgement) purely as a second offensive judgement and times both inside Hammer of Justice and Repentance windows.

#### Personal recommendation

Starts at 20 with Seal of Command; fully online around 46 with Swift Judgement. Worth playing if Forever's Seal of Command judgement cooldown is short.

#### Open questions

- Seal of Command judgement and Swift Judgement cooldowns.
- Does a Repentance-incapacitated target still count as incapacitated for the judgement that breaks it?
