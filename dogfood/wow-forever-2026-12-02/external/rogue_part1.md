# WoW Forever Rogue Cycles 2 & 4 — Part 1/3: Cycle 1A Drift Audit & Four Dwarf Rogue Builds

*(Target: US PvP, Alliance only, Level 60 cap, 51 talent points, 16-pt talent milestones, max 2 primary professions, all 3 secondary skills, Dual Spec lvl 40. Skyborne strictly excluded. No combat simulations, DPS benchmarks, or invented stats.)*

---

## Cycle 1A Drift Audit & Grounded Corrections
Review of `/run/host/run/media/system/tallgeese/dev/howldream/dogfood/wow-forever-2026-12-02/runs/hd-20261202-211220-17b3b5f9ccf2/candidates.jsonl` revealed four systemic drifts from `WOW_FOREVER_MECHANICS_GROUNDING.md`:
1. **Removed Dwarf Gun Racial Hallucinated:** Candidate `0/1` cited "a Gun for Dwarf-boosted ranged pulls." **[Documented]** WoW Forever removed weapon-skill and resistance racials; Dwarves have **Artisan's Precision** (+1% flat hit to all attacks/spells), **Big Game Hunter** (+5% damage to Beasts), **Stoneform** (-10% physical damage taken for 8s + Bleed/Poison/Disease cleanse & immunity), and **Find Treasure**.
2. **Removed Night Elf Nature Resistance Hallucinated:** Candidate `0/1` gave Night Elf Rogue "Nature Resistance." **[Documented]** Resistance racials were removed across all races; Night Elves have **Elune's Light** (+10% crit for 15s, 3-min CD), **Shadowmeld** (usable in combat to drop aggro/break target, 2-min CD), **Quickness** (+1% Dodge, +2% movement speed, harder to detect in stealth), and **Wisp Spirit** (+75% dead movement speed).
3. **"Shinobi Poison-Saboteur" Repetition & Engineering Monoculture:** All three Cycle 1A outputs repeated a near-identical "Shinobi Poison-Saboteur" Dwarf concept and over-relied on Engineering.
4. **Under-explored WoW Forever Core Hooks:** Cycle 1A barely leveraged **Shank** (lvl 24 baseline), **Venom**, **Boot Knife**, **Flash of Steel**, **Efficient Strikes**, **Blood Splatter**, **Death Mark**, **Setup**, **Ghostly Strike**, **Hack and Slash** (consolidated weapon spec), **Sharpening/Weightstone stacking with Poisons**, **First Aid curatives**, **Collaborative Camping**, **270+ Leatherworking / ~200 Blacksmithing recipes**, or **Azeroth Commerce Authority Waylaid Crates**.

---

## Dwarf Rogue Build 1 (a): Non-Haste-Racial Venom/Shank Poison & Bleed Specialist

### 1. Character Identity
- **Name:** Kragor Grimvein
- **Race / Class:** Dwarf Rogue
- **Archetype:** *Blight-Stone Mutilator* (Poison, Bleed & Stone-Edge Attrition Assassin)
- **Philosophy:** Dwarves lack a haste racial like *Elune's Light* or *Eureka!*. Kragor treats speed as secondary to *inevitability*: every strike cannot miss (*Artisan's Precision*), every off-hand *Shank* empowers AP-scaling, critting poisons (*Venom*), and every stone-honed blade carries both mineral edge and venom simultaneously.
- **Experience:** You play like an iron vise—opening cleanly from stealth, wrapping targets in *Blood Splatter*-extended bleeds and *Venom*-juiced poisons, trading into physical attackers with *Stoneform* up so their bleeds and poisons shatter against stone while yours keep ticking.

### 2. Talent Architecture
- **Level-60 Split (51 pts):** **36 Assassination / 3 Combat / 12 Subtlety** `[Creative Interpretation]`
- **Core Talents:**
  - **Assassination (36):** *Malice*, *Ruthlessness*, *Improved Poisons*, *Vile Poisons*, *Lethality*, *Blood Splatter* (1 pt: +6s Rupture, +9s Garrote) `[Documented]`, *Relentless Strikes*, *Cold Blood*, *Venom* (20-pt/Tier 5: *Shank* boosts Poison damage +30% and application chance +20% for 6s) `[Documented]`, *Vigor* (+10 max Energy per rank) `[Documented]`, *Seal Fate*, *Mutilate* (31-pt capstone: dual-dagger strike, +20% dmg vs poisoned targets) `[Documented]`.
- **Supporting & Cross-Spec Talents:**
  - **Combat (3):** *Deflection* (3/3: +6% Parry) `[Documented]` OR *Efficient Strikes* (if favoring cheaper open-world SS/Hemo before full dagger commitment).
  - **Subtlety (12):** *Master of Deception*, *Opportunity* (Backstab/Garrote/Ambush/Mutilate-opener synergy `[Creative Interpretation]`), *Dirty Tricks* (cheaper Sap/Blind) `[Documented]`.
- **Alternatives:**
  - **36 Assassination / 15 Combat / 0 Subtlety:** Drops stealth/Sap utility for *Hack and Slash* (Dagger Crit bonus `[Documented]`) + *Lightning Reflexes* / *Endurance*.
  - **31 Assassination / 0 Combat / 20 Subtlety:** Stops at *Mutilate* to grab *Ghostly Strike* (Tier 4) and *Serrated Blades* (`[Creative Interpretation]`).
- **Leveling Milestones & Dual Spec:**
  - **Lvl 10–25:** Early Assassination through *Blood Splatter* (16-pt milestone pivot) + lvl 24 baseline *Shank* (`[Documented]`).
  - **Lvl 26–40:** Reach *Venom* (20 pts) + *Mutilate* (31 pts); unlock **Dual Spec at lvl 40** `[Documented]` to keep a Combat *Efficient Strikes* solo-grind spec alongside Assassination PvP/Dungeon spec.
- **Uncertainty Notes `[Unknown]`:** Exact talent row placement/rank caps for *Vigor* (1 vs 2 ranks), *Opportunity* interaction with *Mutilate*, and whether *Master of Deception* / *Dirty Tricks* fit cleanly in 12 Subtlety points under exact Forever tier layout require in-game calculator verification.

### 3. Combat Architecture
- **Combat Loop:** Open with *Garrote* (*Blood Splatter* +9s) or *Cheap Shot* -> weave *Shank* (5 Energy, cannot miss, refunds 15/25 Energy `[Documented]`) to trigger 6s *Venom* window -> dump *Mutilate* / *Envenom-style* or *Rupture* (*Blood Splatter* +6s) + *Eviscerate* while stacking AP-scaling critting Poisons `[Documented]`.
- **Offense:** Dual-layer DoT pressure (Armor-ignoring bleeds + AP-scaling, critting *Deadly/Instant/Wound Poison* `[Documented]`) + *Cold Blood* *Mutilate* bursts.
- **Defense:** *Stoneform* (-10% physical DR for 8s + cleanses/immunes Bleed, Poison, Disease `[Documented]`) completely reverses mirror Rogue/Warrior/Hunter bleed/poison matchups; *Vanish* + *Evasion* for resets.
- **Resources:** *Shank* acts as an anti-dryout Energy battery (5 cost -> 15/25 return) `[Documented]` alongside *Relentless Strikes* and *Vigor* headroom.
- **Weapons:** Slow high-damage MH Dagger + ultra-fast OH Dagger (plus Crossbow/Thrown for pulls). *Artisan's Precision* (+1% hit `[Documented]`) eases Dual-Wield/special hit thresholds.
- **Equipment & Consumables:** AP/Crit/Hit leather; **Dense/Elemental Sharpening Stones stacked simultaneously with Deadly & Instant/Wound Poison** `[Documented]`; *First Aid* curatives + basic healing potions `[Documented]`; AP/Strength camp buffs.
- **Dreamed Synergy `[Speculative Synergy]`:** Because WoW Forever allows **Sharpening Stones to stack concurrently with Poisons** `[Documented]`, double-stone-coated daggers feeding *Venom*-amplified, AP-scaling critting poisons while *Mutilate* deals +20% vs poisoned targets and *Blood Splatter* keeps *Garrote/Rupture* rolling turns non-haste-racial sustained damage into constant multi-vector pressure.

### 4. Adventure Architecture
- **Solo Questing:** *Blood Splatter* bleeds + *First Aid* curatives allow relentless mob chaining with minimal downtime; *Big Game Hunter* (+5% vs Beasts `[Documented]`) speeds up STV/Un'Goro/Winterspring beast quests.
- **Exploration & Class-Exclusive:** *Find Treasure* + *Pick Pocket* + *Lockpicking* turns every cave or ruin into chest/lockbox farming without swapping characters.
- **Dungeons:** High sustained single-target bleed/poison + *Kick* interrupts + *Sap* pulls (*Dirty Tricks*) without needing burst haste racials.
- **World PvP & Battlegrounds:** *Stoneform* shatters enemy Rogue openers (*Garrote/Rupture/Crippling/Wound* wiped!) and Hunter Viper/Serpent stings; *Wound/Mind-Numbing Poison* suffocates healers while *Blood Splatter* *Garrote* silences and bleeds casters.
- **Economy & Long-Term Progression:** Self-forged stones, **Belt Socket Buckles**, and **Waylaid Crate** fills fuel steady *Merchant's Favor* (`[Documented]`) toward dungeon resistance gear and endgame Blacksmithing patterns.

### 5. Profession Architecture
- **Primary Professions:** **Blacksmithing + Mining** `[Creative Interpretation]` *(No Engineering!)*
  - *Alternative:* **Blacksmithing + Herbalism** (buying ore/bars while self-harvesting Swiftthistle/Fadeleaf).
- **Secondary Skills:** **First Aid** (basic healing pots + bleed/poison/disease curatives `[Documented]`), **Cooking** (Collaborative Campfire + stat food `[Documented]`), **Fishing** (Fish Bowl camp buff `[Documented]` + Savory Deviate/stat fish).
- **Class Skills:** *Poisons*, *Shank* (lvl 24), *Lockpicking*, *Pick Pocket*, *Disarm Trap*.
- **Materials, Sustainability & Synergy:** *Find Treasure* chest spawns naturally overlap outdoor **Mining** veins; Mining supplies Blacksmithing with **Sharpening Stones** (which stack on poisoned daggers `[Documented]`), **Belt Socket Buckles** `[Documented]`, **Repair-All camp/portable anvil utility** `[Documented]`, Strength camp upgrades `[Documented]`, and **Craftsman's Writs / Waylaid Crates** for **Azeroth Commerce Authority** recipes `[Documented]`.

### 6. Creative Rationale
- **Difference & Challenged Assumptions:** Challenges the assumption that Assassination Rogues need a haste racial or Engineering to feel fluid. Uses *Shank* + *Venom* + *Vigor* + **Poison-Stone stacking** (`[Documented]`) so Dwarven *Artisan's Precision* (+1% hit) and *Stoneform* become offensive poison-uptime advantages.
- **Inspiration & Joy:** The quintessential Ironforge dungeon-assassin—sharp steel, glowing venom, portable forge, zero wasted swings.
- **Unexplored Interactions `[Unknown]`:** Whether *Elemental Sharpening Stone* crit interacts directly with *Mutilate* off-hand crits and critting poisons inside *Venom* windows.

---

## Dwarf Rogue Build 2 (b): Shinobi-Inspired Infiltration & Lockpicking/Find Treasure/Sabotage Specialist

### 1. Character Identity
- **Name:** Bramlin Deepdelver
- **Race / Class:** Dwarf Rogue
- **Archetype:** *Vault-Tunnel Shinobi Saboteur* (Stealth Infiltration, Lockpicking, Chest-Route & Demolition Specialist)
- **Philosophy:** Why fight through the gate guard when the floorboards, vents, and locked iron doors belong to you? Bramlin pairs subterranean Dwarven tunnel-craft with shinobi misdirection—slipping past patrols, rigging choke points, deleting isolated sentries inside *Death Mark*, and vanishing before reinforcements react.
- **Experience:** You treat Azeroth's dungeons, keeps, and contested passes like three-dimensional obstacle courses: tracking hidden chests via *Find Treasure*, popping locks mid-stealth, cutting out backline targets with *Boot Knife* combo dumps, and rigging exits with explosives.

### 2. Talent Architecture
- **Level-60 Split (51 pts):** **11 Assassination / 5 Combat / 35 Subtlety** `[Creative Interpretation]`
- **Core Talents:**
  - **Subtlety (35):** *Master of Deception*, *Camouflage*, *Dirty Tricks* (reduced Sap/Blind Energy cost `[Documented]`), *Elusiveness*, *Serrated Blades*, *Ghostly Strike* (Tier 4: dodge boost + strike `[Documented]`), *Hemorrhage*, *Boot Knife* (Shank adds extra Combo Points `[Documented]`), *Preparation* (resets Sprint/Vanish/Evasion/Cold Blood `[Documented]`), *Premeditation*, *Death Mark* (stores dealt damage including Garrote/Rupture bleeds, detonates after 6s `[Documented]`).
- **Supporting & Cross-Spec Talents:**
  - **Assassination (11):** *Malice*, *Ruthlessness*, *Blood Splatter* (+6s Rupture, +9s Garrote `[Documented]`).
  - **Combat (5):** *Efficient Strikes* (reduces SS & Hemorrhage Energy cost by 3–5 `[Documented]`).
- **Alternatives:**
  - **16 Assassination / 0 Combat / 35 Subtlety:** Grabs 16-pt Assassination crit/poison sustain (*Improved Poisons* / *Lethality*) instead of *Efficient Strikes*.
  - **0 Assassination / 16 Combat / 35 Subtlety:** Swaps *Blood Splatter* for *Deflection/Riposte* + *Endurance* (faster *Sprint/Evasion* resets).
- **Leveling Milestones & Dual Spec:**
  - **Lvl 10–25:** Subtlety stealth/bleed start (*Master of Deception* -> *Dirty Tricks* -> *Ghostly Strike* at 16-pt milestone) + lvl 24 *Shank*.
  - **Lvl 26–40:** Push *Boot Knife* + *Preparation* + *Death Mark*; lvl 40 **Dual Spec** keeps a pure dungeon-CC/sabotage spec and an open-world *Hemorrhage* grinding spec.
- **Uncertainty Notes `[Unknown]`:**
  - **`[CONFLICT / Unknown]` on *Boot Knife*:** Grounding doc states *Boot Knife* gives a "20% chance at 5/5 for Shank to add 2 extra Combo Points," whereas secondary guide summaries describe Shank guaranteeing/granting 2 CPs with 5/5 Boot Knife. Exact proc vs guaranteed rate and *Death Mark* tier requirement (31 vs 40) require in-game tooltip confirmation.

### 3. Combat Architecture
- **Combat Loop:** *Premeditation* / *Garrote* (*Blood Splatter*) from stealth -> *Death Mark* -> *Shank* (triggers *Boot Knife* bonus CPs `[Documented]`, refunds Energy) + discounted *Hemorrhage* (*Efficient Strikes*) -> dump 5-CP *Rupture* or *Eviscerate* before the 6s *Death Mark* detonation `[Documented]` -> *Vanish* or *Stoneform* + *Blind* (*Dirty Tricks*) to reset!
- **Offense:** Compressed 6-second *Death Mark* bleed-and-burst windows boosted by *Garrote/Rupture* double-contribution (`[Documented]`) + Sapper/Grenade finishers.
- **Defense:** Double *Vanish/Sprint/Evasion* via *Preparation*; *Stoneform* clears Bleeds/Poisons/Diseases so dots never break *Vanish* stealth `[Creative Interpretation]`.
- **Resources:** *Efficient Strikes* lowers *Hemorrhage* cost, *Shank* refunds 15/25 Energy, *Dirty Tricks* keeps *Sap/Blind* cheap for multi-target control `[Documented]`.
- **Weapons:** Slow 1H Sword or Fist Weapon MH (strong *Hemorrhage* & *Ghostly Strike* hits; *Ghostly Strike* also works smoothly with Daggers `[Documented]`) + Fast Dagger OH (for *Crippling/Mind-Numbing Poison* & *Shank*). Crossbow/Gun for pulls (zero Gun racial implied!).
- **Equipment & Consumables:** Subtlety/Stamina/AP leather; **Weightstones/Sharpening Stones stacked with Poisons** `[Documented]`; Iron Grenades, Goblin Sapper Charges, Arcane Bombs, custom Engineering Tinkers, *First Aid* curatives.
- **Dreamed Synergy `[Speculative Synergy]`:** Applying *Death Mark* right after *Garrote* (*Blood Splatter* extended), adding *Rupture* via *Boot Knife* + *Shank*, then tossing a Goblin Sapper Charge / Iron Grenade inside the 6-second *Death Mark* storage window `[Unknown if item/explosive damage counts toward Death Mark storage]`, followed immediately by *Stoneform* + *Vanish* -> *Preparation* reset!

### 4. Adventure Architecture
- **Solo Questing:** Stealth past trash straight to quest bosses, *Lockpick* mission chests, *Pick Pocket* humanoids for lockboxes/consumables.
- **Exploration & Class-Exclusive:** *Find Treasure* + *Lockpicking* + *Disarm Trap* + Engineering parachute/water-breathing/goggles makes Bramlin the premier vault-breaker and Blackrock/Scarlet Monastery/Scholomance shortcut opener.
- **Dungeons:** *Dirty Tricks* cheap *Sap* -> *Distract* pulls -> *Lockpicking* mandatory doors (BRD, Scholomance, Strat) -> *Death Mark* boss/priority-add deletion.
- **World PvP & Battlegrounds:** WSG tunnel/AB Blacksmith/AV tower ambush infiltrator—*Sap* flag defenders, *Disarm Trap* on Hunter traps, drop mines/grenades at bottlenecks, *Stoneform* to escape DoT revealers.
- **Economy & Long-Term Progression:** Chest drops from *Find Treasure* + mined ores + lockbox picking fund Engineering explosives and **Waylaid Crates** without external gold farming.

### 5. Profession Architecture
- **Primary Professions:** **Engineering + Mining** *(The ONLY Dwarf Engineering build in this set)*
  - *Alternative:* **Engineering + Herbalism** (if sourcing bars via AH/alts to self-gather Vanish/Blind reagents).
- **Secondary Skills:** **First Aid** (curatives + bandages), **Cooking** (stat campfires), **Fishing**.
- **Class Skills:** *Lockpicking*, *Disarm Trap*, *Pick Pocket*, *Poisons*, *Shank*.
- **Materials, Sustainability & Synergy:** *Find Treasure* chest loops naturally align with **Mining** routes; Mining supplies **Engineering** custom Tinkers, deployable campsite components, bombs, and reflectors `[Documented]`, while Mining's Melee AP camp upgrade `[Documented]` boosts *Death Mark* setup hits.

### 6. Creative Rationale
- **Difference & Challenged Assumptions:** Replaces Cycle 1A's repetitive "Dagger-Venom Shinobi" with a true *Boot Knife + Death Mark + Find Treasure + Lockpicking + Preparation* sabotage infiltrator that uses Engineering purposefully rather than by default.
- **Inspiration & Joy:** Classic Dwarven tunnel-sapper meets shinobi infiltrator—breaking locks, rigging bridges, disappearing cleanly in stone-armored smoke.
- **Unexplored Interactions `[Unknown]`:** Whether Engineering explosive damage (Goblin Sapper / Dynamite) is captured by *Death Mark*'s damage-storage mechanic during the 6-second window.

---

## Dwarf Rogue Build 3 (c): Defensive Counterattacking Parry/Riposte/Dodge/Stoneform Attrition Specialist

### 1. Character Identity
- **Name:** Thrain Ironparry
- **Race / Class:** Dwarf Rogue
- **Archetype:** *Iron-Wall Riposte Duelist* (Parry, Dodge, Disarm & Bleed Attrition Counter-Striker)
- **Philosophy:** Most Rogues panic the moment stealth breaks and they're forced to trade toe-to-toe. Thrain *invites* the melee brawl: every swung blade meets a parry into *Riposte* disarm, every dodged swing manufactures a *Setup* combo point, and *Stoneform* turns physical trades heavily in his favor while leatherworking-reinforced armor absorbs the remainder.
- **Experience:** You fight like a bearded duelist holding narrow ground—baiting Warriors, Hunters' pets, and enemy Rogues into hitting your *Deflection/Ghostly Strike/Evasion* wall while feeding counter-combo points straight into armor-piercing *Ruptures* and *Eviscerates*.

### 2. Talent Architecture
- **Level-60 Split (51 pts):** **0 Assassination / 35 Combat / 16 Subtlety** `[Creative Interpretation]`
- **Core Talents:**
  - **Combat (35):** *Deflection* (3/3: +6% Parry) -> *Riposte* (150% weapon damage + 6s Disarm on parry) `[Documented]`; *Lightning Reflexes* (5-pt passive Dodge) `[Documented]`; *Endurance* (Sprint & Evasion CDs reduced up to 60%) `[Documented]`; *Efficient Strikes* (-3 to -5 SS/Hemo cost) `[Documented]`; *Hack and Slash* (Mace ArPen or Sword/Axe extra swings) `[Documented]`; *Flash of Steel* (Tier 6: extra Shank Energy + lower Shank CD) `[Documented]`; *Blade Flurry* `[Documented]`.
  - **Subtlety (16):** *Master of Deception*, *Dirty Tricks*, *Setup* (3/3: 45% chance for extra Combo Point on dodge or full resist) `[Documented]`, *Ghostly Strike* (Tier 4 16-pt milestone: Dodge buff + strike) `[Documented]`.
- **Supporting & Cross-Spec Talents:**
  - **Alternatives:**
    - **5 Assassination / 30 Combat / 16 Subtlety:** Adds *Malice* (+crit) if *Flash of Steel* / *Blade Flurry* fit under 30 pts or dropping *Blade Flurry* for deeper Assassination *Blood Splatter*.
    - **0 Combat-Lite -> 11 Assassination / 24 Combat / 16 Subtlety:** Sacrifices *Flash of Steel* to add *Blood Splatter* (+6s Rupture / +9s Garrote) for bleed-counter attrition.
- **Leveling Milestones & Dual Spec:**
  - **Lvl 10–25:** Combat *Deflection* -> *Riposte* + *Lightning Reflexes* + *Endurance* (16-pt Combat survivability spike).
  - **Lvl 26–40:** Push *Flash of Steel* + *Blade Flurry*, then pivot into Subtlety for *Setup* + *Ghostly Strike* (16-pt Subtlety milestone); lvl 40 **Dual Spec** keeps this PvP/Solo-Elite attrition build alongside a pure dungeon cleave spec.
- **Uncertainty Notes `[Unknown]`:** Exact tier point requirement of *Ghostly Strike* (if Tier 4 = 15 points spent to unlock row 4, 16 points places 1/1 in Ghostly Strike cleanly—verify exact row!), and exact *Flash of Steel* Energy/CD math per rank.

### 3. Combat Architecture
- **Combat Loop:** Open or counter-engage -> trigger *Ghostly Strike* (Dodge boost + strike + CP) -> weave *Shank* (*Flash of Steel* accelerated Energy battery) + *Sinister Strike* (*Efficient Strikes*) -> whenever parrying, fire *Riposte* (150% weapon dmg + 6s disarm) `[Documented]` -> every dodge/resist fuels *Setup* CPs (`[Documented]`) -> cash out into *Rupture* / *Kidney Shot* / *Slice and Dice* -> pop *Evasion* (60% reduced CD via *Endurance* `[Documented]`) + *Stoneform* (-10% physical DR + bleed/poison/disease cleanse `[Documented]`) to win physical brawls without flinching!
- **Offense:** Counter-punishing *Riposte* + *Hack and Slash* Mace armor penetration (or Fist crit / Sword extra attacks) + *Blade Flurry* cleave into double-melee trainers.
- **Defense:** Stacked passive Dodge (*Lightning Reflexes* + Agility) + active Dodge (*Ghostly Strike* + high-uptime *Evasion*) + 6% Parry (*Deflection*) + *Stoneform* (-10% physical DR & cleanse) + *Riposte* 6s Disarm!
- **Resources:** *Efficient Strikes* + *Flash of Steel* *Shank* Energy engine + free *Setup* combo points generated passively from enemy attacks!
- **Weapons:** Slow **1H Mace** MH + Fast **1H Mace or Fist Weapon** OH (leveraging *Hack and Slash* Mace Armor Penetration `[Documented]` without any removed Dwarf Mace racial!).
- **Equipment & Consumables:** High-Stamina / Agility / Dodge / Defense-hybrid leather; **Leatherworking Temporary Bracer Armor Kits (Stamina or AP)** `[Documented]`; **Weightstones stacked with Crippling/Mind-Numbing/Deadly Poisons** `[Documented]`; *First Aid* curatives + bandages.
- **Dreamed Synergy `[Speculative Synergy]`:** Popping *Evasion* (shortened up to 60% by *Endurance*) + *Ghostly Strike* against two melee enemies during *Blade Flurry* floods *Setup* (45% CP per dodge) and triggers *Riposte* disarms while *Stoneform* strips their bleeds/poisons and trims physical hits by 10%, letting Thrain out-attrition Warriors and Rogues simultaneously.

### 4. Adventure Architecture
- **Solo Questing:** Can facetank elite outdoor melee mobs and multi-mob camps safely via *Riposte* disarm + *Evasion* + *First Aid* curatives; *Big Game Hunter* (+5% vs Beasts `[Documented]`) speeds up leather-bearing beast packs.
- **Exploration & Class-Exclusive:** Comfortable soloing tough chest guards spotted by *Find Treasure* and *Pick Pocketing* melee patrols where squishy Rogues get shredded.
- **Dungeons:** Elite **off-peeler & melee-controller** (`[Creative Interpretation]`—not claiming formal raid tank!): intercepts loose melee adds off healers, disarms dangerous weapon-wielding dungeon mobs via *Riposte*, drops *Blade Flurry* cleave, and buys healers breathing room via *Evasion/Ghostly Strike/Kidney Shot*.
- **World PvP & Battlegrounds:** Flag-carrier escort / node defender who ruins Warrior/Rogue/Enhancement Shaman trains via *Riposte* disarms + *Stoneform* cleanses + *Kidney Shot* peels.
- **Economy & Long-Term Progression:** High self-sufficiency via **Leatherworking** (270+ new recipes, armor kits, speed saddles, LW bags `[Documented]`) and **Skinning**, feeding **Waylaid Crates** with leathers/kits for **Merchant's Favor**.

### 5. Profession Architecture
- **Primary Professions:** **Leatherworking + Skinning** `[Creative Interpretation]` *(No Engineering!)*
  - *Alternative:* **Leatherworking + Blacksmithing** (pairing LW Bracer Kits + crafted armor with BS Belt Socket Buckles + Weightstones, sourcing leather/ore via gold/crates).
- **Secondary Skills:** **First Aid** (vital curatives + heavy bandages between melee brawls), **Cooking** (Stamina/Agility campfire food), **Fishing**.
- **Class Skills:** *Poisons*, *Shank*, *Lockpicking*, *Disarm Trap*, *Pick Pocket*.
- **Materials, Sustainability & Synergy:** Dwarf **Big Game Hunter** (+5% beast damage `[Documented]`) directly accelerates **Skinning** beast farms (Devilsaur, Frostsaber, Thick/Rugged Leather); **Skinning** unlocks the **Crit Strike camp buff** `[Documented]`; **Leatherworking** unlocks **270+ new/reworked recipes**, **Temporary Bracer Armor Kits (Stamina/AP)**, **Speed Saddles** (mount speed for world PvP rotation!), **LW Bags**, and **Rested XP camp upgrades** `[Documented]`.

### 6. Creative Rationale
- **Difference & Challenged Assumptions:** Proves a Rogue without Engineering or Stealth-Ambush focus can thrive as a brawling counter-duelist by fusing *Deflection/Riposte*, *Endurance*, *Lightning Reflexes*, *Setup*, *Ghostly Strike*, and *Stoneform*.
- **Inspiration & Joy:** A stubborn Ironforge shield-breaker fighting in leather with twin hammers, smiling every time an opponent swings into a parry-disarm.
- **Unexplored Interactions `[Unknown]`:** Whether *Setup*'s 45% CP trigger has any internal cooldown during *Evasion* vs multi-target melee packs during *Blade Flurry*.

---

## Dwarf Rogue Build 4 (d): Unexpected 4th Angle — Big Game Hunter / Survivalist Track-Raider & Field Apothecary

### 1. Character Identity
- **Name:** Dunric Beastbane
- **Race / Class:** Dwarf Rogue
- **Archetype:** *Wilderness Bounty-Tracker & Field Apothecary* (Dual-Axe Beast-Hunter, Elixir-Sustain & Waylaid-Raider Hybrid)
- **Philosophy:** Azeroth's wilds aren't conquered by tricks alone—they're conquered by preparation, double steel axes, potent elixirs, and knowing every beast's vitals and every hidden chest route. Dunric is a self-contained frontier survivor who turns Dwarf *Big Game Hunter*, *Find Treasure*, *Artisan's Precision*, and *Mixology* into an unending PvE/PvP safari engine.
- **Experience:** You roam contested wild zones like Un'Goro, Stranglethorn, Felwood, and Winterspring—harvesting high-value herbs from stealth, slicing beasts apart with twin 1H Axes (*Hack and Slash* extra attacks!), popping extended *Mixology* elixirs, and surviving ambushes with *Stoneform* + *First Aid* curatives + *Philosopher's Stone* potions.

### 2. Talent Architecture
- **Level-60 Split (51 pts):** **16 Assassination / 35 Combat / 0 Subtlety** `[Creative Interpretation]`
- **Core Talents:**
  - **Combat (35):** *Efficient Strikes* (SS/Hemo cost reduction `[Documented]`), *Improved Sprint* / *Endurance* (Sprint/Evasion CDs down up to 60% `[Documented]`), *Hack and Slash* (Axes gain extra attack chance! `[Documented]`), *Composure*, *Flawless Execution*, *Flash of Steel* (Tier 6: boosts Shank Energy + reduces Shank CD `[Documented]`), *Blade Flurry*.
  - **Assassination (16 — hits 16-pt milestone!):** *Malice*, *Ruthlessness*, *Improved Poisons*, *Blood Splatter* (+6s Rupture, +9s Garrote `[Documented]`).
- **Supporting & Cross-Spec Talents:**
  - **Alternatives:**
    - **11 Assassination / 40 Combat / 0 Subtlety:** Sacrifices the 16-pt Assassination milestone to push Combat all the way to the 40-pt *Adrenaline Rush* capstone flow (`[Documented]`).
    - **16 Assassination / 25 Combat / 10 Subtlety:** Drops *Flash of Steel* / *Blade Flurry* to pick up *Master of Deception* + *Dirty Tricks* for stealthier world-PvP herb contests.
- **Leveling Milestones & Dual Spec:**
  - **Lvl 10–25:** Rush Combat 16-pt milestone (*Efficient Strikes* + *Hack and Slash* + *Endurance*), using lvl 24 *Shank* to smooth dual-Axe tempo.
  - **Lvl 26–40:** Push *Flash of Steel* + *Blade Flurry* and dip into Assassination *Blood Splatter* (16-pt milestone by ~56); **Dual Spec at lvl 40** keeps a pure stealth-PvP herb-contesting Subtlety spec ready!
- **Uncertainty Notes `[Unknown]`:** Exact position and point values of *Composure* and *Flawless Execution* inside Combat, and exact rank threshold where *Adrenaline Rush* sits (31 vs 40) remain `[Unknown]` pending calculator verification.

### 3. Combat Architecture
- **Combat Loop:** Open with *Garrote* (*Blood Splatter* +9s) or *Cheap Shot* -> establish *Slice and Dice* -> weave *Sinister Strike* (*Efficient Strikes*) + *Shank* (*Flash of Steel* lower CD / higher Energy return `[Documented]`) -> let *Hack and Slash* Axe extra-attack procs stack Poisons & trigger Weapon Enchants -> pop *Blade Flurry* on multi-mob pulls or beast+pet pairs -> cash out *Rupture* (*Blood Splatter* +6s) or *Eviscerate*!
- **Offense:** Relentless dual-Axe *Hack and Slash* extra swings + *Big Game Hunter* (+5% damage to Beasts `[Documented]`—multiplicative against Hunter pets, Druid Bear/Cat forms? `[Unknown — needs testing on Druid shapeshifts vs NPC Beasts!]`) + *Mixology* AP elixirs/flasks.
- **Defense:** *Stoneform* (-10% phys DR + cleanses) + *Endurance* (*Sprint/Evasion* up to 60% shorter CD) + *Philosopher's Stone* (bonus potion healing `[Documented]` combined with *First Aid* basic healing potions & curatives `[Unknown if Philosopher's Stone bonus applies to First Aid-crafted basic healing potions vs higher-level Alchemy potions!]`).
- **Resources:** Sustained Energy from *Flash of Steel* *Shank* + *Efficient Strikes* + *Thistle Tea* (easily sustained from self-gathered Swiftthistle!).
- **Weapons:** Dual **1H Axes** (unusual Rogue weapon identity enabled purely by WoW Forever's consolidated *Hack and Slash* giving Swords AND Axes extra-attack procs! `[Documented]`) + Bow for pulling.
- **Equipment & Consumables:** Hit/AP/Stam leather; **Philosopher's Stone** trinket `[Documented]`; **Mixology-extended Elixirs & AP Flasks** `[Documented]`; **Reputation-gain Elixirs** `[Documented]`; **First Aid basic healing potions & curatives** `[Documented]`; **Sharpening Stones stacked with Poisons** `[Documented]`.
- **Dreamed Synergy `[Speculative Synergy]`:** Using **Big Game Hunter** (+5% vs Beasts) + **Hack and Slash** Dual-Axe extra attacks + **Mixology** AP flasks + **Artisan's Precision** (+1% hit) makes Dunric chew through Hunter pets, beast camps, and open-world elites while simultaneously collecting *Herbs*, *Find Treasure* chests, and **Waylaid Crates** boosted by **Alchemy Reputation-Gain Elixirs**!

### 4. Adventure Architecture
- **Solo Questing:** Unstoppable open-world grinder; *Big Game Hunter* + *Mixology* + *First Aid* curatives + *Camping* food/buffs let him out-sustain any outdoor quest chain.
- **Exploration & Class-Exclusive:** Combines *Find Treasure* chest-sense with **Herbalism** node tracking (or quick macro toggles between Track Herbs and Find Treasure `[Creative Interpretation]`) plus *Lockpicking* for remote chests.
- **Dungeons:** Strong multi-target cleave (*Blade Flurry*) and sustained Axe/Poison boss output, bringing **Collaborative Camp upgrades** (Herbalism Intellect candle for group casters + Cooking food + First Aid Stamina `[Documented]`) to dungeon staging rooms!
- **World PvP & Battlegrounds:** Contested-zone guerrilla who farms with *Free Action Potions*, *Swiftness Potions*, *Living Action / Restorative* elixirs, and *Thistle Tea* on tap; thrives in Alterac Valley (beast/NPC objectives + long skirmishes) and Un'Goro/Winterspring herb battles.
- **Economy & Long-Term Progression:** Gold powerhouse: Alchemy transmutations (*Philosopher's Stone* `[Documented]`), **AP Flasks**, **Reputation Elixirs**, **Herbalism** rare herbs, **Fishing** oil-fish, and rapid **Azeroth Commerce Authority** rep via Reputation Elixirs + filled **Waylaid Crates**!

### 5. Profession Architecture
- **Primary Professions:** **Alchemy + Herbalism** `[Creative Interpretation]` *(No Engineering!)*
  - *Alternative:* **Blacksmithing + Herbalism** (swapping Alchemy potions for Blacksmithing Sharpening Stones/Belt Buckles/Repair-All, relying on First Aid curatives for healing).
- **Secondary Skills:** **First Aid** (healing potions + bleed/poison/disease curatives `[Documented]`), **Cooking** (Camping base + stat food `[Documented]`), **Fishing** (Stonescale/Nightfin/Firefin/Fish Bowl camp upgrade `[Documented]`).
- **Class Skills:** *Poisons*, *Shank*, *Lockpicking*, *Pick Pocket*, *Disarm Trap*.
- **Materials, Sustainability & Synergy:** **Herbalism** feeds **Alchemy** (*Mixology*, AP flasks, *Philosopher's Stone*, Reputation Elixirs `[Documented]`), *Rogue Vanish* (Fadeleaf), *Rogue Blind* (Blinding Powder), and *Thistle Tea* (Swiftthistle); **Fishing** supplies Alchemy oil-reagents; **First Aid** covers basic healing pots and bleed/poison curatives while *Stoneform* acts as a free emergency cleanse!

### 6. Creative Rationale
- **Difference & Challenged Assumptions:** Breaks the "Dwarf Rogue = Dagger or Mace Engineering ganker" mold completely by building a **Dual-Axe Alchemist/Herbalist Big-Game Tracker** grounded in WoW Forever's *Hack and Slash*, *Big Game Hunter*, *Mixology*, *Philosopher's Stone*, and *Reputation Elixirs*.
- **Inspiration & Joy:** Pure Dwarven mountaineer-ranger fantasy—twin hand-axes, flasks clinking on the belt, campfires crackling before stalking Devilsaurs and Horde herbalists alike.
- **Unexplored Interactions `[Unknown]`:** (1) Whether *Big Game Hunter* (+5% vs Beasts) applies to Druid Bear/Cat forms in PvP; (2) whether *Philosopher's Stone*'s bonus potion healing interacts with *First Aid*-crafted basic healing potions `[Documented]` or only Alchemy potions.
