# World of Warcraft: Forever — Grounded Mechanics Reference

**Retrieved:** 2026-12-02 via live web research (`search_web`)
**Scope:** US PvP Realm, Alliance Faction, Level Cap 60, Solo PvE / Questing / Exploration / Dungeons / Battlegrounds / World PvP.
**Explicit Exclusion:** **Skyborne** is excluded completely per mission constraints (requires separate purchase; no Skyborne class, race, or Windshaper interactions included).

> [!NOTE]
> Every mechanic below distinguishes between **Documented WoW Forever mechanics** (from 2026 WoW Forever talent calculators, changelogs, and guides), **Classic Baseline carried forward**, and **Uncertain / Unverified granular values** (marked explicitly where exact numbers/talent ranks were not confirmed in retrieved sources).

---

## 1. Systemic Differences: WoW Forever vs. Vanilla / Classic Era / Season of Discovery

| System | Vanilla / Classic Era | Season of Discovery | WoW Forever (Documented 2026) |
| --- | --- | --- | --- |
| Talent Cap & Milestones | 51 points (lvl 10–60); 11/21/31-pt milestones | Same + Runes (gear slots) | **51 points (lvl 10–60)**; adds a **16-point milestone** alongside 11/21/31-pt milestones |
| Dual Specialization | Not present | Added mid-phase | **Dual Specialization unlocks at level 40** |
| Race-Class Matrix (Alliance) | No Human Hunter, no Gnome Priest, no Dwarf Shaman | Same as Vanilla | **Human Hunter**, **Gnome Priest**, and **Dwarf Shaman** added natively |
| Weapon Skill Racials | +5 Swords/Maces/Axes racials | Weapon skill gear/books | **Removed**; replaced with flat combat stats (e.g. Human *Ruthless* +1% crit; Dwarf *Artisan's Precision* +1% hit) |
| Resistance Racials | +10 Nature/Frost/Shadow resist | Same as Vanilla | **Removed** across all races in favor of active/passive combat utility (standard 2 active + 2 passive layout) |
| Priest Racial Monopoly | Dwarf-only Fear Ward; Undead-only Devouring Plague | Tweaked racials | **Fear Ward** and **Devouring Plague** made **baseline for all Priests at level 20** |
| Mage Class Skill | None | Mage Healing runes | **Mage Comprehension** secondary tradeskill (lvl 6: *Comprehend Scroll*, *Imbue Blade*, world scrolls) |
| Rogue Baseline & Poisons | No Shank/Venom; poisons static | Mutilate/Envenom runes | **Shank** baseline at lvl 24 (off-hand 5 Energy strike that refunds Energy); **Venom** talent; AP-scaling & critting Poisons |
| Warlock DoT Slots | Curses share 1 slot (Agony blocks CoE) | Same + Meta/runes | **Banes vs. Curses split**: *Bane of Agony*/*Bane of Doom* no longer overwrite utility *Curses* |
| Shaman Totems & Imbues | 2-min totems, 5-min imbues, Horde-only | Shaman Tank rune (Way of Earth) | **Dwarf Shaman** on Alliance; **5-min totems** (1s GCD, *Call of Elements*, *Totemic Projection*, *Totemic Recall*); **60-min imbues** stacking with oils/stones |
| Druid Forms | Cannot drink potions/use racials in form | Runes | **Potions, consumables, racials, NPC/door interactions work without shifting out**; weapon DPS scales forms; immune to Disarm |
| Camping & Professions | Basic campfire (Spirit); standard recipes | Waylaid Supplies | **Collaborative Camping system** with profession camp upgrades; **900+ new/reworked recipes**; **Azeroth Commerce Authority** (Waylaid Crates -> Merchant's Favor) |

---

## 2. Eligible Alliance Races & Documented Racials

### Human
- **Legal Classes:** Warrior, Paladin, Hunter *(New)*, Rogue, Priest, Mage, Warlock (7 classes).
- **Actives:**
  - *Will to Survive*: Instantly removes all stun effects (3-min CD).
  - *Perception*: Dramatically increases stealth detection for 20s (3-min CD).
- **Passives:**
  - *Ruthless*: Grants **+1% critical strike chance** with all spells and attacks (replaces Sword/Mace skill).
  - *The Human Spirit*: Increases Spirit by **10%** (up from Classic 5%).
- **Removed:** Diplomacy, Sword Specialization, Mace Specialization.

### Dwarf
- **Legal Classes:** Warrior, Paladin, Hunter, Rogue, Priest, Shaman *(New)* (6 classes).
- **Actives:**
  - *Stoneform*: Removes and grants immunity to Bleeds, Poisons, and Diseases; reduces **physical damage taken by 10% for 8s**.
  - *Find Treasure*: Tracks nearby treasure chests.
- **Passives:**
  - *Artisan's Precision*: Grants **+1% hit chance** with all spells and attacks (replaces Mace/Gun skill & Frost Resist; note one secondary guide also mentions weapon-crit/mace interactions — marked uncertain pending in-game tooltip check).
  - *Big Game Hunter*: Increases damage dealt to Beasts by **5%**.

### Gnome
- **Legal Classes:** Warrior, Rogue, Priest *(New)*, Mage, Warlock (5 classes).
- **Actives:**
  - *Escape Artist*: Escapes / grants brief immunity to root and snare effects.
  - *Eureka!*: 8-second window where non-periodic damaging or healing abilities **cost 10% less resource** (Mana, Rage, or Energy) and deal **10% increased damage or healing**.
- **Passives:**
  - *Expansive Mind*: Increases maximum **Mana, Rage, or Energy pool by 5%**.
  - *Engineering Specialization*: Bonus Engineering skill.

### Night Elf
- **Legal Classes:** Warrior, Hunter, Rogue, Priest, Druid (5 classes).
- **Actives:**
  - *Elune's Light*: Increases critical strike chance with all spells and attacks by **10% for 15s** (3-min CD).
  - *Shadowmeld*: Stealth while stationary; usable in combat to drop aggro / break target (2-min CD in combat).
- **Passives:**
  - *Quickness*: **+1% Dodge chance**, **+2% passive movement speed** (stacks with mounts/travel buffs), and harder to detect while stealthed.
  - *Wisp Spirit*: +75% movement speed when dead.
- **Note for Night Elf Druids:** Racials (Shadowmeld, Elune's Light) and consumables/potions work inside shapeshift forms without shifting out.

---

## 3. Alliance Class Mechanics Summary (All 9 Non-Skyborne Classes)

### Rogue (Human, Dwarf, Gnome, Night Elf)
- **Shank (Baseline lvl 24):** Instant 5 Energy cost, 10s CD off-hand strike dealing 50% weapon damage that cannot miss and **generates Energy** (15 Energy Rank 1 / 25 Energy Rank 2).
- **Poisons:** Scale with Attack Power and can critically strike.
- **Assassination:** *Venom* (20-pt tier: using Shank increases Poison damage by 30% and poison application chance by 20% for 6s); *Blood Splatter* (extends Rupture & Garrote durations); *Vigor* (raises max Energy pool); *Seal Fate*; *Mutilate* (31-pt capstone: dual-weapon strike +20% vs poisoned targets).
- **Combat:** *Efficient Strikes* (reduces Sinister Strike & Hemorrhage Energy cost by 3–5); *Deflection* (3-pt talent giving 2/4/6% Parry -> *Riposte*: 150% weapon damage + disarm on parry); *Lightning Reflexes* (5-pt passive Dodge); *Endurance* (reduces Sprint & Evasion CDs up to 60%); *Hack and Slash* (consolidated weapon spec); *Composure*, *Flawless Execution*, *Flash of Steel* (boosts Shank Energy generation & lowers Shank CD); *Blade Flurry* -> *Adrenaline Rush* (40-pt/capstone flow, doubles Energy regen for 15s).
- **Subtlety:** *Setup* (3/3: 45% chance to gain extra Combo Point on dodge or full resist); *Dirty Tricks* (reduces Sap/Blind Energy cost); *Ghostly Strike* (Tier 4: dodge boost + attack); *Boot Knife* (20% chance at 5/5 for Shank to add 2 extra Combo Points); *Hemorrhage*, *Preparation* (resets Sprint/Vanish/Evasion/Cold Blood), *Death Mark* (stores dealt damage including Garrote/Rupture bleeds, detonates after 6s).

### Mage (Human, Gnome)
- **Comprehension (Mage-only secondary skill, lvl 6):** Does not occupy a primary profession slot. Decipher random world-drop/AH `Scroll: ...` items (1–300 skill). Failing triggers 8s sheep (*Comprehension Failure*) without destroying the scroll. Yields:
  - Temporary 1-hour **weapon imbues** (*Scroll of Imbue Striking* — damaging spells occasionally fire an Arcane Missile; *Scroll of Imbue Frost* / *Chillknife*; *Scroll of Imbue Lesser/Greater Flame*; *Scroll of Imbue Quickening*).
  - **Weapon transformations** via *Imbue Blade* (e.g., lvl 21 **Coldflame Saber** from SFK *Blade of Silverlaine* + BoP *Scroll of the Saber* at Comprehension 15+: +32 spell damage/healing, melee attacks deal **+98 Fire damage against Frozen targets**; higher-level transforms for *Hypnotic Blade*, *Witchblade*, *Narpas Sword*, *Wit's Edge*).
  - **Familiars** (+Intellect companions), instant mana refills, AoE frost bombs, *Study* (Light Feathers + library/scroll bundles -> buffs/consumables), cosmetic polymorphs.
- **Arcane / Fire / Frost Trees & Baseline:**
  - *Frostfire Bolt* baseline at lvl 40 (counts as both Frost and Fire; triggers *Critical Mass*, *Ignite*, *Fingers of Frost*, *Ice Shards*, *Shatter*).
  - *Wand Specialization* in Arcane; *Arcane Concentration* (Clearcasting); *Master of Elements*.
  - *Heating Up* in Fire (crits set up fast/instant *Pyroblast*).
  - *Fingers of Frost*, *Ice Lance*, *Frostbite*, *Shatter* (compressed/adjusted) in Frost.

### Warlock (Human, Gnome)
- **Banes vs. Curses Split:** *Bane of Agony* (reduced mana, back-loaded ramp) and *Bane of Doom* occupy a **Bane** slot (1 per Warlock) separate from **Curses** (*Curse of Elements*, *Recklessness*, *Weakness*, *Exhaustion*), allowing simultaneous Bane + Curse stacking.
- **Resource Loop:** *Life Tap* scales more fluidly with **Spirit**; *Drain Life* + *Soul Siphon* + *Dark Pact* (sacrifices pet mana).
- **Affliction:** *Suppression*, *Nightfall*, *Soul Siphon*, capstone **Wrack** (channeled burst-periodic damage + self-healing).
- **Demonology:** Pet stat inheritance from Warlock; *Fel Domination* (16-pt milestone) & *Master Summoner*; *Unholy Power*, *Demonic Brand*; *Soul Link* (damage split with demon); *Decimation* (rapid free *Soul Fire* below 35% HP); capstone **Demonic Pact** (~30% Shadow/Fire amplification synergy with active demon).
- **Destruction:** *Bane* (cast-time reduction), *Immolate* foundation, *Conflagrate* + *Shadowburn*, *Bane of Havoc*, capstone **Incinerate** / *Shadow and Flame*.

### Shaman (Dwarf only on Alliance)
- **Totems:** **5-minute duration**, 1s GCD; *Call of the Elements / Ancestors / Spirits* (lvl 20/30/40, drop 4 saved totems at once); *Totemic Projection* (relocate totems 30 yds); *Totemic Recall* (refund mana); buff totems (*Strength of Earth*, *Grace of Air*, *Windfury*, *Flametongue*, resistances) are **raid-wide**.
- **Weapon Imbues:** *Rockbiter*, *Flametongue*, *Frostbrand*, *Windfury* last **60 minutes** and **stack with sharpening stones, weightstones, and wizard oils**; personal *Windfury Weapon* stacks concurrently with group *Windfury Totem*.
- **Shields:** *Water Shield* (mana regen on hit / crits), *Earth Shield*, *Improved Lightning Shield*.
- **Enhancement:** Two-Handed focus (lvl 30 quest weapon *Rage of the Storm*); *Thundering Strikes*, *Stormstrike*, *Toughness* (armor), *Spirit Weapons*, *Rage of the Farseer*, **Maelstrom Weapon** (melee hits stack instant zero-mana casts like Lightning Bolt / Chain Heal). Supports **viable 5-man / leveling off-tanking** via *Rockbiter Weapon* threat + *Earth Shock* + mail + shield + *Toughness*.
- **Elemental:** Lightning focus (*Call of Thunder*, *Lightning Overload*, *Lightning Mastery*; Lava Burst absent); **Elemental Devastation** (spell crits boost melee attack speed, enabling trispec/hybrid loops).
- **Restoration:** *Tidal Focus*, *Chain Heal*, *Earth Shield*, reactive dungeon healing (Dual Spec at lvl 40).

### Warrior (Human, Dwarf, Gnome, Night Elf)
- **Baseline:** Normalized Rage by weapon speed; crits generate +100% Rage; enemy armor does not reduce Rage from taking hits; **Tactical Mastery** and **Victory Rush** are baseline.
- **Arms:** Condensed *Weaponmaster* (replaces separate Sword/Mace/Axe specs); *Two-Handed Weapon Specialization* (2/4/6%); *Improved Tactical Mastery* (3 pts); *Bloodthrill* (*Rend*-to-*Overpower* synergy); *Spearing Strike*.
- **Fury:** *Flurry* unlocked without *Death Wish*; *Slam* CD 15s; *Boundless Rage*, *Lingering Rage*, *Furious Precision*, *Gore Drinker*, *Raging Blows*.
- **Protection:** Defensive Stance threat increased from 30% to **80%**; *Defiance* 7/13/20%; defensive utility moved higher in tree; *Thunder Clap* fluid in Defensive Stance.

### Paladin (Human, Dwarf)
- **Baseline:** *Holy Strike* (lvl 6, instant weapon + Holy damage); *Seal of Fury* (lvl 10, Holy on-hit + small absorb shield; Judging it acts as a **10-yard taunt**); **Judgement does NOT consume Seals**; *Consecration* (lvl 20, baseline, full dmg to first 4 targets); *Blessing of Kings* baseline; *Blessing of Salvation* separated from Blessing slot limit; *Lay on Hands* 20-min CD.
- **Holy:** *Holy Shock* moved to **21-pt tier** (10s CD, down from 30s); *Infusion of Light*, *Light's Vigil*, *Illumination*.
- **Protection:** **Spell Power** tanking scaling; **Shieldsworn** (allows **blocking spells**, restoring mana and triggering *Reckoning* off spell blocks); *Righteous Fury* (+33% flat threat, +90% Holy threat).
- **Retribution:** *Champion of the Light* (Row 6, scales spell damage with Intellect); *Repentance* at 21-pt milestone; *Vengeance* stacks to 5; *Two-Handed Weapon Specialization* boosts all Holy damage while wielding 2H; *Unsealed Wrath* (seal rotation/stacking).

### Hunter (Human *(New)*, Dwarf, Night Elf)
- **Baseline:** *Aimed Shot* baseline at lvl 20; 5–8 yd deadzone still exists; pets inherit 100% Hunter Crit, 10% AP, 30% Armor, 1 Stam -> 2 Pet HP + built-in Avoidance.
- **Beast Mastery:** *Summon Hawk* (16-pt milestone; summons hawk alongside primary pet, scales to multiple hawks); *Focused Fire*.
- **Marksmanship:** *Lone Wolf* (+20% damage without an active pet); *Sniper Shot*.
- **Survival:** Complete **Melee & Trap** rework (*Mongoose Bite* + Bleed loop, *Strider Kick*, *Expose Prey*, *Lacerating Strikes* capstone, tight trap weaving).

### Priest (Human, Dwarf, Gnome *(New)*, Night Elf)
- **Baseline:** *Fear Ward* & *Devouring Plague* baseline at lvl 20; *Divine Spirit* baseline at lvl 30; *Shadow Word: Death* baseline at lvl 32; buffed *Fade*; dynamic *Prayer of Healing* (hits party + pets). Night Elves retain refactored *Starshards* and *Elune's Grace*.
- **Discipline:** *Penance* (channeled hybrid dmg/heal), *Power in Light* (Holy Fire -> Smite/Penance dmg), *Twin Disciplines* (instant dmg/heal).
- **Holy:** *Prayer of Mending*, *Binding Heal*, *Holy Binding*, *Litany of Light*, *Searing Light* (*Holy Nova* synergy).
- **Shadow:** *Shadow Weaving*, reworked *Shadowform* (efficiency & mana return), *Improved Mind Flay*, *Early Demise*, *Devouring Contagion*.

### Druid (Night Elf only on Alliance)
- **Baseline & Forms:** Potions, Thistle Tea, racials (*Shadowmeld*, *Elune's Light*), NPC/door interactions usable **without shifting out**; auto-attack scales with weapon DPS; weapon enchants/procs (*Crusader*, *Windfury Totem*) work while shifted; forms immune to Disarm; *Nature's Grasp*, *Omen of Clarity*, and *Revive* (lvl 12) baseline.
- **Balance:** *Eclipse* (alternating Arcane/Nature spells); *Starlight Wrath*, *Moon and Stars*; *Moonkin Form* (+10% Arcane/Nature dmg, raid-wide spell crit aura); *Insect Swarm* (16-pt milestone); *Dreamstate*.
- **Feral:** Power-shifting eliminated; *Shifting Power* (mana -> energy without shifting out); *Primal Bite* (Bear capstone); *Lacerate*; raid-wide *Leader of the Pack*.
- **Restoration:** *Swiftmend*, *Wild Growth* (group HoT capstone), *Bloom* (burst heal on HoT expiry), retuned *Heart of the Wild*.

---

## 4. Professions, Camping, & Economic Systems

- **Primary Profession Limit:** Max **2 primary professions** per character (Alchemy, Blacksmithing, Enchanting, Engineering, Herbalism, Leatherworking, Mining, Skinning, Tailoring). All **3 secondary skills** (Cooking, Fishing, First Aid) learnable simultaneously.
- **900+ New/Reworked Recipes**; many acquired via **Azeroth Commerce Authority** (*Waylaid Crates* -> *Merchant's Favor* currency + rep).
- **Collaborative Camping System:** Cooking builds the campfire (food grants stats + small EXP bonus); other professions add upgrades (mutually exclusive with standard class buffs):
  - First Aid -> Stamina; Fishing -> Fish Bowl; Herbalism -> Intellect candle; Mining -> Melee AP; Skinning -> Crit Strike; Crafting professions -> Mana Regen, Strength, Spirit, Rested XP, Repair Bots, mini-forges.
- **Profession-Specific Mechanics:**
  - **Alchemy:** *Mixology* (longer/stronger elixirs & flasks); upgradeable **Philosopher's Stone** trinket (transmutations + bonus potion healing); AP flasks; **reputation-gain elixirs**. (Low-level healing potions shifted to First Aid.)
  - **First Aid:** Expanded beyond bandages to basic healing potions and **curatives clearing bleeds, poisons, and diseases**.
  - **Blacksmithing:** *Repair All* camp/portable utility, **belt socket buckles**, dungeon resistance patterns.
  - **Enchanting:** **Ring enchants**, shard/nexus transmutations, weapon/armor formulas (procs work in Druid forms; oils stack with Shaman imbues).
  - **Engineering:** Custom **tinkers**, explosives, deployable campsite components, gadgets (stacks with Gnome +Engineering racial).
  - **Leatherworking:** **270+ new recipes** (absorbed mail recipes from BS); **temporary bracer armor kits** (SP, AP, or Stamina); **speed saddles** (mount speed); LW bags.
  - **Tailoring:** *Cloth Scavenging* passive (extra humanoid cloth); **Cloak Embroidery** (SP, AP, or Stamina); reworked caster cloth.

---

## 5. Sources Referenced (Retrieved 2026-12-02)

- `wowforevertalents.com`, `wowforevertalent.com`, `talentsforever.com`, `wowforever.be`, `foreverwow.com`, `foreverchanges.pro`, `classicwowforever.com`, `theforeverera.com`
- `method.gg`, `mobalytics.gg`, `conquestcapped.com`, `icy-veins.com`, `warcrafttavern.com`, `zockify.com`, `mmopixel.com`, `mmonerds.com`, `wowhandbook.com`, `teamoverpowered.com`, `metabot.gg`
- *(All retrieved via `search_web` summaries on 2026-12-02; granular rank-by-rank numeric tooltips for unreleased/unindexed sub-nodes should be explicitly tagged as uncertain/conceptual where exact point values were not observed.)*
