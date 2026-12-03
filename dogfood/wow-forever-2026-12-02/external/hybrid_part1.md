# WoW Forever — Cycles 2 & 4 Hybrid Specialists (Part 1 of 2)

> **Scope & Guardrails:** US PvP Realm, Alliance only (Human, Dwarf, Gnome, Night Elf), Level 60 cap, 51 talent points (11 / 16 / 21 / 31 milestones), Level 40 Dual Spec, max 2 primary professions, all 3 secondary skills available. **Skyborne is strictly excluded.** No combat simulations, invented numeric DPS/stat claims, or meta benchmarking.
> **Epistemic Tag Legend:** `[Documented]` (confirmed in `WOW_FOREVER_MECHANICS_GROUNDING.md` or verified WoW Forever notes) | `[Creative Interpretation]` (design synthesis of documented mechanics) | `[Speculative Synergy]` (untested cross-system interaction) | `[Unknown]` (exact rank caps, coefficients, or tree-tier coordinates unverified).

---

## 0. Cycle 1C & 1D Grounding Audit and Drift Corrections

Inspecting `hd-20261202-212544-274ef1f6c0a0/candidates.jsonl` (Cycle 1C) and `hd-20261202-212803-d64edae40c8e/candidates.jsonl` (Cycle 1D) against `WOW_FOREVER_MECHANICS_GROUNDING.md` reveals two factual drifts in Cycle 1C plus several helpful verification notes:

1. **Cycle 1C Drift — Gnome Arcane Resistance (`candidates/0/0`, Gnome Priest):**
   - *Cycle 1C Claim:* Cited `"Arcane Resistance"` as a Gnome racial advantage.
   - *WoW Forever Correction:* `[Documented]` All racial resistances (+10 Nature/Frost/Shadow/Arcane) were **removed** across all races in WoW Forever. Gnome's actual 2-active + 2-passive racial kit is: **Escape Artist**, **Eureka!** (8s window: non-periodic dmg/healing abilities cost 10% less resource and deal/heal 10% more), **Expansive Mind** (+5% maximum Mana, Rage, or Energy), and **Engineering Specialization**.
2. **Cycle 1C Drift — Human Weapon Skill (`candidates/0/1`, Human Paladin):**
   - *Cycle 1C Claim:* Cited `"exploits Human Sword/Mace weapon skill"`.
   - *WoW Forever Correction:* `[Documented]` Human Sword Specialization, Mace Specialization, and Diplomacy were **removed**. Humans instead have **Ruthless** (+1% crit chance with all spells and attacks), **The Human Spirit** (+10% Spirit), **Will to Survive** (removes all stun effects, 3-min CD), and **Perception** (20s stealth detection).
3. **Cycle 1D Alignment Check (`hd-20261202-212803-d64edae40c8e/candidates.jsonl`):**
   - Cycle 1D properly eliminated weapon-skill and resistance racials while integrating Collaborative Camping, First Aid curatives (`Woolen Tourniquet` for bleeds, `Simple Poultice` for diseases, `Anti-Venom` for poisons, plus camp `First Aid Kit` / `Toxin Study`), and Azeroth Commerce Authority Waylaid Crates (`Merchant's Favor`).
   - *Subtle Caveat:* Cycle 1D speculated that Enchanting weapon oils remain active inside Druid forms. While `[Documented]` notes confirm permanent weapon enchants/procs (*Crusader*, *Windfury Totem*) and weapon DPS scale in Druid forms, whether temporary weapon **oils** persist or apply in Bear/Cat Form remains `[Unknown]`.
4. **Shaman Tree Placement & Secondary Research Notes:**
   - `[Documented]` *Lava Burst* is confirmed **absent** at launch (removed in favor of lightning scaling like *Call of Thunder* and *Lightning Overload*).
   - `[Unknown]` Secondary WoW Forever sources disagree on whether *Elemental Devastation* sits in Row 2 Elemental or Row 2 Enhancement, and whether *Maelstrom Weapon* is compressed to 2 points at Tier 5 or remains 5 points, as well as whether *Elemental Devastation* grants melee crit chance or melee attack speed (grounding doc notes melee attack speed). All Shaman builds below acknowledge this uncertainty transparently.

---

## 1. Dwarf Shaman Concepts (4 Materially Distinct Builds)

### Shaman Concept A: "The Voltaic Gearwright" (Elemental-Enhancement Systems Engineer)

1. **Character Identity**
   - **Name:** Kragren Coppercoil
   - **Race / Class:** Dwarf Shaman (`[Documented]` Alliance Dwarf-only Shaman class)
   - **Archetype:** Totem-Projected Spell-Melee Systems Engineer
   - **Philosophy:** Treat totems, imbues, oils, and charges as a synchronized mechanical circuit—where a spell crit accelerates melee tempo and melee swings discharge instant lightning.
   - **Experience:** Fast, rhythmic, highly tactical; you constantly bounce between 30-yard lightning openings, aggressive totem projection, and close-range weapon-weaving.

2. **Talent Architecture (Level 60, 51 Points)**
   - **Proposed Split:** `21 Elemental / 30 Enhancement / 0 Restoration` `[Creative Interpretation]` *(Alternative `26/25/0` if Elemental Devastation sits in Row 2 Enhancement rather than Elemental)*
   - **Core & Supporting Talents:**
     - *Elemental (21 pts):* Lightning cast-cost/damage foundations (`Convection`/`Concussion` `[Unknown]` exact rank layout), **Call of Thunder** (`[Documented]` boosted Lightning Bolt / Chain Lightning crit), **Elemental Devastation** (`[Documented]` spell crits empower melee tempo/crit), plus the **16-point milestone** utility and 21-point Elemental efficiency/crit bridge.
     - *Enhancement (30 pts):* **Thundering Strikes**, **Stormstrike** (`[Documented]` core strike amplifying Nature), **Spirit Weapons** / **Toughness** as pathing, **Maelstrom Weapon** (`[Documented]` melee hits stack instant zero-mana casts such as *Lightning Bolt* / *Chain Heal*), and **Improved Lightning Shield** (`[Documented]`).
   - **Alternatives:** Dropping deep Enhancement for `31 Elemental / 20 Enhancement` to reach **Lightning Overload** / **Lightning Mastery** if *Maelstrom Weapon* sits reachable by 20 points (`[Unknown]`).
   - **Early Leveling Milestones:** Lvl 10–25 focuses on Enhancement weapon fundamentals and lvl 20 **Call of the Elements**; lvl 26–40 unlocks Dual Spec (lvl 40) with a pure dungeon Restoration backup while grabbing the **16-point milestone**; lvl 41–60 welds *Elemental Devastation* and *Maelstrom Weapon* into a true dual-school engine.
   - **Uncertainty Notes:** `[Unknown]` Exact tier and point cap of *Maelstrom Weapon* (2-pt vs 5-pt) and *Elemental Devastation* row placement (Row 2 Ele vs Row 2 Enh). If both reside efficiently, exact filler points shift between *Thundering Strikes* and *Improved Lightning Shield*.

3. **Combat Architecture**
   - **Loop:** Drop 4 saved **5-minute raid-wide totems** in one cast via *Call of the Elements* `[Documented]` -> open at range with *Lightning Bolt* / *Chain Lightning* (`Call of Thunder`) to fish for a spell crit triggering *Elemental Devastation* `[Creative Interpretation]` -> close distance and weave *Stormstrike* + fast melee swings to stack *Maelstrom Weapon* -> discharge instant zero-mana *Lightning Bolt* (or emergency *Chain Heal*) while using **Totemic Projection** (30-yd relocation) to yank *Earthbind*, *Grounding*, or *Tremor Totem* onto fleeing targets `[Documented]` -> **Totemic Recall** to bank mana before mounting `[Documented]`.
   - **Offense & Defense:** Dual Nature/Physical pressure makes pure armor or pure Nature resistance incomplete answers. *Stoneform* clears Bleeds/Poisons/Diseases and reduces physical damage taken by 10% for 8s `[Documented]`. *Artisan's Precision* (+1% hit to all spells and attacks) tightens both Lightning and Stormstrike reliability `[Documented]`.
   - **Resources:** *Water Shield* (mana regen on hit/crit) `[Documented]`, *Totemic Recall* refunds `[Documented]`, and zero-mana *Maelstrom Weapon* discharges keep mana resilient in extended skirmishes.
   - **Weapons & Equipment:** Dual fast 1H spell-hybrid axes/maces (`[Creative Interpretation]` for rapid *Maelstrom Weapon* stacking) or a fast 1H + caster/shield swap, prioritizing Intellect, Spell/Melee Crit, Stamina, and Attack Power. Dual 60-minute imbues (**Flametongue** + **Windfury** or **Rockbiter**) stacked concurrently with **Wizard Oils** or **Sharpening Stones** `[Documented]`, plus group **Windfury Totem** stacking with personal *Windfury Weapon* `[Documented]`.
   - **Consumables & Dreamed Synergies:**
     - `[Speculative Synergy]` Dual-wielding two fast weapons each carrying a 60-minute Shaman imbue **plus** a Wizard Oil or Sharpening Stone while personal *Windfury Weapon* overlaps with *Windfury Totem* and *Elemental Devastation* could generate extraordinarily dense *Maelstrom Weapon* stack cadence.
     - `[Unknown]` Whether off-hand Wizard Oil triggers spell-crit effects or *Elemental Devastation*, and exact dual-imbue stacking caps with temporary stones/oils.

4. **Adventure Architecture**
   - **Solo Questing & Exploration:** *Find Treasure* (`[Documented]`) turns world exploration into chest runs; 5-minute totems and *Totemic Recall* remove the 2-minute stop-and-drop cadence; *Big Game Hunter* (+5% vs Beasts) accelerates Un'Goro, Winterspring, and Stranglethorn beast grinds `[Documented]`.
   - **Class-Exclusive Activities:** Dwarf Shaman elemental totem pilgrimages (Earth/Fire/Water/Air) and lvl 20/30/40 *Call of the Elements / Ancestors / Spirits* progression `[Documented]`.
   - **Dungeon Contribution:** Provides **raid-wide** 5-minute buff totems (*Strength of Earth*, *Grace of Air*, *Windfury*, *Flametongue*) `[Documented]`, interrupts (*Earth Shock*), purge/cleansing, and instant off-healing via *Maelstrom Weapon* *Chain Heal* `[Documented]`.
   - **World PvP & Battlegrounds:** *Totemic Projection* lets you hide *Tremor* or *Grounding Totem* behind terrain, then sling it 30 yards onto an ally or enemy priest/mage mid-cast `[Creative Interpretation]`. *Stoneform* breaks Rogue blind/bleeds and Warrior bleeds on command.
   - **Economy & Long-Term Progression:** Funds upgrades via Alchemy transmutations/elixirs and Engineering Waylaid Crates (`Merchant's Favor`), with Dual Spec allowing seamless dungeon-heal queue flexibility.

5. **Profession Architecture**
   - **Primary Professions:** **Alchemy + Engineering** `[Documented]` (explicitly suited to the Systems Engineer concept; **Alternatives:** *Blacksmithing + Enchanting* for self-made Sharpening/Weightstones, belt buckles, and Wizard Oils/ring enchants).
   - **Secondary Skills:** **Cooking** (Collaborative Camping campfire + stat food), **Fishing**, **First Aid** (*Woolen Tourniquet* / *Simple Poultice* / *Anti-Venom* curatives + field healing potions + camp *First Aid Kit*).
   - **Consumables & Synergy:** Alchemy **Mixology** lengthens/strengthens flasks and elixirs `[Documented]`, while the upgradeable **Philosopher's Stone** boosts potion healing and handles transmutations. Engineering tinkers and deployable camp gadgets pair with Collaborative Camping upgrades; Alchemy reputation elixirs speed Waylaid Crate / faction grinds `[Documented]`.
   - **Materials & Sustainability:** Sources herbs/ores via dungeon splits, AH arbitrage, and Waylaid Crate payouts rather than gathering slots.

6. **Creative Rationale**
   - **What Makes It Different:** Rejects both the passive 2H *Windfury* slot machine and stationary caster turret in favor of a kinetic, totem-slinging spell-blade engineer.
   - **Challenged Assumptions:** Challenges the Vanilla dogma that Elemental and Enhancement are mutually exclusive at 60, and that totems are immobile liabilities.
   - **Inspiration & Joy:** Playing a Dwarf artificer who literally throws totemic pylons across the battlefield while running dual-layered imbues and oils.

---

### Shaman Concept B: "The Iron-Vein Warder" (Rockbiter/Shield 5-Man Off-Tank, Bruiser & Defensive Support)

> **Role Boundary Notice:** `[Documented]` Per grounding constraints, this build **does NOT claim an unsupported formal raid-tank role**. It operates as a durable **5-man dungeon off-tank, leveling elite-holder, and PvP frontline peeler/bruiser**.

1. **Character Identity**
   - **Name:** Bramgar Stonebulwark
   - **Race / Class:** Dwarf Shaman
   - **Archetype:** Shield-Bearing Rockbiter Bruiser & Maelstrom Combat Medic
   - **Philosophy:** Stand in the doorway with iron, earth, and stone—holding aggro in five-player delves and bruising melee attackers in PvP while converting blocked trades into instant emergency heals.
   - **Experience:** Unyielding, gritty, reactive; you feel like a walking bastion of Dun Morogh granite who refuses to fall over.

2. **Talent Architecture (Level 60, 51 Points)**
   - **Proposed Split:** `0 Elemental / 32 Enhancement / 19 Restoration` `[Creative Interpretation]`
   - **Core & Supporting Talents:**
     - *Enhancement (32 pts):* **Toughness** (`[Documented]` armor scaling), **Thundering Strikes**, **Spirit Weapons**, **Stormstrike**, **Improved Lightning Shield**, **Maelstrom Weapon** (`[Documented]` instant zero-mana *Chain Heal* / lightning discharge), and defensive Enhancement utility (`[Unknown]` exact shield/parry sub-nodes).
     - *Restoration (19 pts):* **Tidal Focus** (`[Documented]`), **16-point milestone** Restoration survivability/efficiency node, plus cast-time/healing support (`[Unknown]` whether *Earth Shield* sits at 21 or 31 pts in Restoration; if *Earth Shield* is 21-pt, shifting `0/30/21` captures *Earth Shield*!).
   - **Alternatives:** `0/30/21` if *Earth Shield* sits at the 21-point Restoration milestone (`[Unknown]`), or `11/40/0` if deep Enhancement (*Rage of the Farseer* `[Documented]`) scales 1H+Shield bruiser survival better.
   - **Early Leveling Milestones:** Lvl 10–30 leans on **Toughness**, Shield + **Rockbiter Weapon** (`[Documented]`), and *Earth Shock* for solo elites and Stockades/Gnomeregan off-tanking; lvl 40 Dual Spec unlocks a pure Restoration raid-heal page for 20/40-man raids where formal Shaman boss-tanking is unsupported.
   - **Uncertainty Notes:** `[Unknown]` Exact talent row of *Earth Shield* (21 vs 31 Restoration) and whether Enhancement includes dedicated Shield/Block/Defense nodes beyond *Toughness* and *Spirit Weapons*.

3. **Combat Architecture**
   - **Loop:** Maintain **60-minute Rockbiter Weapon** stacked with a Blacksmithing **Sharpening Stone / Weightstone** `[Documented]` and **Water Shield** (mana-on-hit) `[Documented]` (or **Earth Shield** if accessible) -> establish 5-man hold or PvP peel with **Earth Shock** threat (`[Documented]`) + *Stoneform* (-10% physical DR for 8s + bleed/poison/disease cleanse `[Documented]`) -> swing rapidly with a 1H mace/axe + Shield to stack **Maelstrom Weapon** -> spend stacks on instant zero-mana **Chain Heal** (defensive combat healing) or *Lightning Bolt* without dropping Shield armor `[Creative Interpretation]`.
   - **Offense & Defense:** Mail armor + Shield + *Toughness* + *Stoneform* + *Artisan's Precision* (+1% hit reducing missed *Earth Shock* taunts/peels `[Documented]`). *Improved Lightning Shield* punishes melee attackers.
   - **Resources:** *Water Shield* converts incoming melee blows into mana return `[Documented]`, fueling *Earth Shock*, *Purge*, and *Totemic Recall* loops.
   - **Weapons & Equipment:** Fast 1H Mace/Axe (for *Rockbiter* threat & *Maelstrom* procs) + high-armor/block Shield, prioritizing Stamina, Armor, Strength/AP, Intellect, and Spell Hit/Hit.
   - **Consumables & Dreamed Synergies:**
     - `[Speculative Synergy]` Combining *Water Shield* mana-on-hit with *Maelstrom Weapon* instant *Chain Heal* lets a 5-man off-tank sustain emergency group healing mid-pull while wearing Mail + Shield, effectively acting as a self-peeling tank-medic hybrid.
     - `[Unknown]` Exact threat-per-second ceiling of *Rockbiter* + *Earth Shock* at level 60 against raid-geared DPS, and whether *Maelstrom Weapon* reduces cast time on single-target *Healing Wave* as well as *Chain Heal*.

4. **Adventure Architecture**
   - **Solo Questing & Exploration:** Can solo tough elite quests (Jintha'alor, Tyr's Hand scouts) via Shield + *Rockbiter* + *Stoneform* + instant *Maelstrom* heals; *Find Treasure* sniffs out chest nodes in contested mines.
   - **Class-Exclusive Activities:** Dwarf Shaman shield/totem trials and collecting lvl 30 *Rage of the Storm* (`[Documented]`) as a situational 2H swap when soloing unthreatened mobs.
   - **Dungeon Contribution:** Ideal **5-man dungeon off-tank / emergency tank / healer-peeler** (`[Documented]` explicitly supported for 5-man & leveling off-tanking) — holds loose casters/adds off the healer, brings raid-wide 5-min totems, and pivots immediately into *Chain Heal* backup on boss phases.
   - **World PvP & Battlegrounds:** Flag carrier / node anchor in Arathi Basin and Warsong Gulch; *Totemic Projection* moves *Earthbind* / *Grounding* forward while *Stoneform* + First Aid curatives outlast Rogues and Warriors.
   - **Economy & Long-Term Progression:** Crafts field-demanded Blacksmithing buckles, Sharpening Stones, and Leatherworking armor kits/saddles; swaps to Dual Spec Restoration for 40-man raids.

5. **Profession Architecture**
   - **Primary Professions:** **Blacksmithing + Leatherworking** `[Documented]` (Zero Engineering! **Alternatives:** *Mining + Blacksmithing* or *Leatherworking + Alchemy*).
   - **Secondary Skills:** **Cooking** (Collaborative Camping food), **Fishing** (*Fish Bowl* camp), **First Aid** (bleed/poison/disease curatives + field potions + *First Aid Kit* camp Stamina buff).
   - **Consumables & Synergy:** Blacksmithing provides **belt socket buckles**, **Sharpening Stones / Weightstones** (which stack on 60-min *Rockbiter* `[Documented]`), dungeon resistance patterns, and field **Repair All** camp utility `[Documented]`. Leatherworking (`[Documented]` absorbed mail recipes!) crafts **mail armor**, **temporary bracer armor kits** (Stamina/AP/SP), and **speed saddles** for mounted flag-pursuit and open-world PvP `[Documented]`.
   - **Materials & Sustainability:** Waylaid Crates (`Merchant's Favor`) and dungeon BoE/material shares offset the absence of Mining/Skinning.

6. **Creative Rationale**
   - **What Makes It Different:** Embraces Dwarf Shaman's rugged Mail+Shield 5-man off-tank identity honestly—using *Maelstrom Weapon* defensively rather than just for Lightning DPS—without making unsupported raid-tank promises.
   - **Challenged Assumptions:** Challenges the idea that Shield Enhancement is dead weight or that every Dwarf Warrior is the only Alliance Ironforge bulwark in 5-man content.
   - **Inspiration & Joy:** Being the unkillable dwarven stonewall who catches strays off a priest, cleanses poison with *Stoneform*, and snaps out an instant *Chain Heal* mid-brawl.

---

### Shaman Concept C: "The Crag-Hearth Anchor" (Elemental-Restoration Tempo Kiter & Alchemy-Camping Soloist)

1. **Character Identity**
   - **Name:** Thordis Emberflask
   - **Race / Class:** Dwarf Shaman
   - **Archetype:** Elemental-Restoration Kiter & Alchemical Camp Tactician
   - **Philosophy:** Control the terrain before the first bolt flies—stage a fortified campfire, lace your weapon with oil and flame, and kite enemies into projected totemic kill-zones.
   - **Experience:** Calculated, self-sufficient, serene under pressure; plays like an alpine ranger-mystic who turns every cliffside into a mobile fortress.

2. **Talent Architecture (Level 60, 51 Points)**
   - **Proposed Split:** `31 Elemental / 0 Enhancement / 20 Restoration` `[Creative Interpretation]` *(or `30/0/21` depending on Earth Shield / Lightning Mastery tier)*
   - **Core & Supporting Talents:**
     - *Elemental (31 pts):* **Call of Thunder** (`[Documented]` Lightning crit), **Lightning Overload** (`[Documented]`), **Lightning Mastery** (`[Documented]`), **16-point milestone** control node (`Earthbound` or equivalent `[Unknown]` exact effect), and *Clearcasting* / cast-pushback reduction. *(Note: Lava Burst is absent `[Documented]`.)*
     - *Restoration (20 pts):* **Tidal Focus** (`[Documented]`), healing pushback protection, **16-point milestone** Restoration efficiency/mana support, and **Earth Shield** if accessible at 21 (`[Unknown]`).
   - **Alternatives:** `21 Elemental / 0 Enhancement / 30 Restoration` for deeper *Chain Heal* / *Earth Shield* sustain if leaning into duo/trio PvP anchoring.
   - **Early Leveling Milestones:** Lvl 10–30 establishes *Call of Thunder* + *Totemic Projection* (kite-looping around *Earthbind* + *Searing Totem*); lvl 31–45 picks up **Lightning Overload** and Dual Spec; lvl 46–60 finishes *Tidal Focus* and Restoration durability.
   - **Uncertainty Notes:** `[Unknown]` Exact point requirements for *Lightning Mastery* vs *Lightning Overload* and exact tier of *Earth Shield* in Restoration.

3. **Combat Architecture**
   - **Loop:** Pre-stage **Collaborative Camping** buffs (Cooking food + Herbalism Intellect candle + First Aid Stamina kit `[Documented]`) -> maintain **60-minute Flametongue Weapon** stacked with **Wizard Oil** `[Documented]` and **Water Shield** -> open with *Lightning Bolt* + *Chain Lightning* fishing for *Lightning Overload* procs -> when melee closes, **Totemic Projection** flings *Earthbind* / *Stoneclaw* / *Fire Nova* back behind you as you strafe -> reset gap with *Frost Shock* + *Stoneform* / First Aid curatives -> weave quick *Tidal Focus* heals and **Totemic Recall** when resetting `[Creative Interpretation]`.
   - **Offense & Defense:** Pure Lightning burst + *Frost/Earth Shock* tempo without needing to stand still and trade blows; *Artisan's Precision* (+1% spell hit) protects critical *Frost Shock* and *Earthbind* uptime `[Documented]`.
   - **Resources:** *Tidal Focus*, *Water Shield*, *Totemic Recall*, and Alchemy **Mixology** + **Philosopher's Stone** potions/elixirs `[Documented]`.
   - **Weapons & Equipment:** High-Intellect/Spell-Power/Crit 1H Mace + Spell Shield (for armor while kiting!), favoring Spell Crit, Spell Power, Stamina, and MP5/Intellect.
   - **Consumables & Dreamed Synergies:**
     - `[Speculative Synergy]` Combining Alchemy **Mixology** (stronger/longer elixirs) + upgradeable **Philosopher's Stone** (bonus potion healing) + First Aid curatives (*Woolen Tourniquet* / *Simple Poultice* / *Anti-Venom*) + *Stoneform* gives a kiting Shaman layered cleanse-and-recovery tools without touching mana for poison/disease dispels.
     - `[Unknown]` Exact interaction between Collaborative Camping buffs and flagged open-world PvP combat resets.

4. **Adventure Architecture**
   - **Solo Questing & Exploration:** Excels at soloing contested outdoor elites and herb routes in Winterspring, Eastern Plaguelands, and Felwood; *Find Treasure* + Herbalism tracking makes roaming lucrative.
   - **Class-Exclusive Activities:** Totem trials, *Call of the Spirits* (lvl 40) multi-totem kit optimization for different biomes.
   - **Dungeon Contribution:** Flexible ranged Lightning DPS who brings **raid-wide** 5-min buff totems (*Mana Spring/Tide*, *Windfury*, *Grace of Air*, resistances) `[Documented]` and instant transition to backup healer via *Tidal Focus* and *Chain Heal*.
   - **World PvP & Battlegrounds:** Premier solo skirmisher and flag-room/blacksmith anchor; *Totemic Projection* slings *Grounding* or *Earthbind* around pillars to kite Warriors/Rogues while *Big Game Hunter* (+5% vs Beasts) punishes Hunter pets `[Creative Interpretation]`.
   - **Economy & Long-Term Progression:** Self-sufficient herb-to-elixir economy; sells flasks, **reputation-gain elixirs** (`[Documented]`), and fulfills Herbalism/Alchemy Waylaid Crates (`Merchant's Favor`).

5. **Profession Architecture**
   - **Primary Professions:** **Herbalism + Alchemy** `[Documented]` (**Alternatives:** *Alchemy + Enchanting* for self-crafted Wizard Oils and ring enchants).
   - **Secondary Skills:** **Cooking** (campfire + stat/EXP food), **Fishing** (*Fish Bowl* camp), **First Aid** (curatives + basic healing potions + camp *First Aid Kit* / *Toxin Study* `[Documented]`).
   - **Consumables & Synergy:** Herbalism adds the **Intellect candle** to Collaborative Camping `[Documented]`; Alchemy **Mixology** stretches every Arcane/Nature/Intellect elixir; **Philosopher's Stone** amplifies mana/utility recovery; First Aid handles non-mana poison/bleed/disease emergencies so mana fuels Lightning and *Healing Wave*.
   - **Materials & Sustainability:** 100% self-harvested herbs + passive Waylaid Crate income.

6. **Creative Rationale**
   - **What Makes It Different:** Treats the Dwarf Shaman as a solo wilderness alchemist and terrain-projector rather than a stationary raid totem bot.
   - **Challenged Assumptions:** Challenges the assumption that Shaman kiting is clumsy or mana-starved in Classic frameworks (*Totemic Projection*, 5-min totems, *Water Shield*, and *Mixology* overturn that).
   - **Inspiration & Joy:** Setting down a glowing Dwarven hearth-camp in the snow, buffing allies with Intellect candles and Toxin Studies, and dancing around projected totems.

---

### Shaman Concept D: "The Storm-Relay Quartermaster" (Restoration-Enhancement Offensive Totem & Enchanted-Oil Tactician)

1. **Character Identity**
   - **Name:** Durnin Cragbrew
   - **Race / Class:** Dwarf Shaman
   - **Archetype:** Frontline Restoration Support & Offensive Totem-Relay Skirmisher
   - **Philosophy:** Do not sit 35 yards behind the line—wade into the pocket with a Shield, oil-charged *Flametongue* strikes, and *Totemic Projection* to strip enemy momentum where the fight is thickest.
   - **Experience:** Scrappy, proactive, commander-like; you heal through skirmish pressure while actively throwing totems and enchanted swings into the enemy backline.

2. **Talent Architecture (Level 60, 51 Points)**
   - **Proposed Split:** `11 Elemental / 9 Enhancement / 31 Restoration` `[Creative Interpretation]` *(or `0/20/31` if Elemental Devastation sits in Enhancement `[Unknown]`)*
   - **Core & Supporting Talents:**
     - *Restoration (31 pts):* **Tidal Focus**, **Chain Heal** enhancements, **Earth Shield** (`[Documented]`), **16-point milestone** Restoration efficiency, and deep Restoration mana/healing capstone (`[Unknown]` exact 31-pt node name).
     - *Elemental / Enhancement Split (20 pts):* Shock cooldown/cost reduction, **Thundering Strikes**, **Toughness** (`[Documented]`), and **Elemental Devastation** (`[Documented]`).
   - **Alternatives:** `20 Elemental / 0 Enhancement / 31 Restoration` if prioritizing *Call of Thunder* crits to feed *Chain Heal* / offensive shocks instead of *Toughness*.
   - **Early Leveling Milestones:** Lvl 10–30 levels with Shield + *Flametongue* + *Tidal Focus*; lvl 31–45 unlocks *Earth Shield* and Dual Spec; lvl 46–60 layers *Toughness* / *Elemental Devastation* so the healer is dangerous in melee range.
   - **Uncertainty Notes:** `[Unknown]` Exact placement of *Elemental Devastation* (Elemental Row 2 vs Enhancement Row 2) dictates whether the 20 non-Restoration points sit in `11/9` or `0/20`.

3. **Combat Architecture**
   - **Loop:** Drop **5-minute raid-wide totems** (`Strength of Earth`, `Grace of Air`, `Tremor`, `Mana Spring`) via *Call of the Spirits* `[Documented]` -> keep **Earth Shield** on yourself or primary frontline warrior `[Documented]` -> weave **60-minute Flametongue Weapon** stacked with **Enchanting Wizard Oil** `[Documented]` + *Earth/Flame Shock* on enemy divers -> **Totemic Projection** to toss *Grounding Totem* or *Tremor Totem* directly onto pressured allies 30 yards away `[Documented]` -> cycle *Chain Heal* and *Totemic Recall* to maintain mana neutrality `[Creative Interpretation]`.
   - **Offense & Defense:** Shield + Mail + *Toughness* + *Stoneform* + *Earth Shield* make you stubborn against melee swaps; *Artisan's Precision* (+1% hit) prevents missed *Purge* and *Earth Shock* interrupts `[Documented]`.
   - **Resources:** *Water Shield* (when unpressured) / *Earth Shield* (when focused), *Tidal Focus*, *Totemic Recall*, Enchanting **Mana Oil**.
   - **Weapons & Equipment:** Fast spell-power 1H weapon (maximizing *Flametongue* + Wizard Oil synergy) + Shield, prioritizing Healing/Spell Power, Stamina, Intellect, and MP5.
   - **Consumables & Dreamed Synergies:**
     - `[Speculative Synergy]` Combining Enchanting **ring enchants** + **Wizard/Mana Oil** stacked onto a **60-minute Flametongue Weapon** + *Elemental Devastation* lets a Restoration-deep Dwarf generate real close-range threat against enemy Rogues/Mages trying to lock down heals.
     - `[Unknown]` Exact proc scaling of *Flametongue* with Spell Power in WoW Forever.

4. **Adventure Architecture**
   - **Solo Questing & Exploration:** Slow-to-die solo grinder with *Earth Shield* + *Flametongue* + Shield; *Find Treasure* feeds green/blue chest items directly into Enchanting disenchants.
   - **Class-Exclusive Activities:** *Call of the Spirits* (lvl 40) multi-preset swapping (PvE buff set vs PvP Grounding/Tremor/Earthbind set).
   - **Dungeon Contribution:** Primary healer delivering **raid-wide** 5-minute totems while never wasting mana on short 2-minute recasts; *Earth Shield* stabilizes 5-man pulls.
   - **World PvP & Battlegrounds:** Dynamic battleground support—projects *Tremor* into Priest/Warlock clusters and *Grounding* onto stunned teammates without breaking positioning.
   - **Economy & Long-Term Progression:** Disenchants dungeon drops and *Find Treasure* loot into Enchanting oils, **ring enchants**, and shard transmutations `[Documented]`, while Mining supplies ore Waylaid Crates and camp Melee AP buffs.

5. **Profession Architecture**
   - **Primary Professions:** **Enchanting + Mining** `[Documented]` (**Alternatives:** *Enchanting + Tailoring* for cloth disenchant loops + Cloak Embroidery).
   - **Secondary Skills:** **Cooking**, **Fishing**, **First Aid** (curatives + healing potions + camp *First Aid Kit*).
   - **Consumables & Synergy:** Enchanting provides **ring enchants**, **Wizard/Mana Oils** (stacking on 60-min Shaman imbues `[Documented]`), and shard/nexus transmutations; Mining adds the **Melee AP** Collaborative Camping upgrade `[Documented]` for your physical groupmates.
   - **Materials & Sustainability:** *Find Treasure* + Mining nodes + disenchanting dungeon greens create a self-feeding gold/reagent loop without needing AH seed gold.

6. **Creative Rationale**
   - **What Makes It Different:** Reframes the Shaman healer from a passive backline turret into an armored, oil-imbued frontline totem-relay officer.
   - **Challenged Assumptions:** Challenges the assumption that Restoration Shamans lose agency when melee sit on them or that Enchanting is purely a cloth-caster profession.
   - **Inspiration & Joy:** Turning a Dwarf healer into a mobile command bunker who slings *Grounding Totems* 30 yards across a bridge while smacking rogues with *Flametongue* + Wizard Oil.

---
*(Part 2 follows immediately with Warrior, Paladin, Priest, Night Elf Druid builds, and 5 `IDEA: ...` HowlDream fragments.)*