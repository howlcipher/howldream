#!/usr/bin/env python3
"""Generate the HowlDream WoW Forever historical discovery catalog (read-only over sources)."""
import json
import sys
from collections import Counter
from datetime import datetime, timezone

H1 = "/run/host/run/media/system/tallgeese/dev/howldream-claude/dogfood/wow-forever-2026-12-02"
H1_ORIG = "/run/host/run/media/system/tallgeese/dev/howldream/dogfood/wow-forever-2026-12-02"
M2 = "/run/host/run/media/system/tallgeese/dev/howldream/dogfood/wow-forever-beyond-the-meta-2026-12-02"
OUT = "/run/host/run/media/system/tallgeese/dev/howldream-claude/dogfood/wow-forever-claude-2026-12-02/historical"
M2_SNAPSHOT = sys.argv[1]
GENERATED = sys.argv[2]

COMP = f"{H1}/WOW_FOREVER_HOWLDREAM_BUILDS.md"
FRAG = f"{H1}/WOW_FOREVER_DREAM_FRAGMENTS.md"
POST = f"{H1}/WOW_FOREVER_HOWLDREAM_POST_IMPROVEMENT_DREAMS.md"
EXT = f"{H1}/external"

# Exact provider/model strings as recorded.
PM_SPEC = "google-antigravity/gemini-4-hydrogen"  # external/external_ideas_input.json origin
PM_1A = "agy/gemini-4-hydrogen-xhigh"   # runs/hd-20261202-211220-17b3b5f9ccf2/manifest.json
PM_1BCD = "agy/gemini-4-hydrogen-high"  # runs/212359, 212544, 212803, 213002 manifests
PM_MED = "agy/gemini-4-hydrogen-medium"  # runs/214543, 214656, post_improvement_runs manifests
PM_M2 = "agy/gemini-4-hydrogen-medium (manifest provider.model; participation.origin_model recorded as 'unknown')"

R1A = "hd-20261202-211220-17b3b5f9ccf2"
R1B = "hd-20261202-212359-a4e1a613de05"
R1C = "hd-20261202-212544-274ef1f6c0a0"
R1D = "hd-20261202-212803-d64edae40c8e"
R5 = "hd-20261202-214543-759fd1b3f36a"
R6 = "hd-20261202-214656-055d603f142a"
RP1 = "hd-20261203-022822-67097ca435f7"
RP2 = "hd-20261203-022929-79c2e1a9953b"
M2A = "hd-20261203-033130-40119e4692e1"
M2B = "hd-20261203-033318-b1fe9ec154d6"

V2_NOTE = (f"{M2}/WOW_FOREVER_MECHANICS_GROUNDING_V2.md (Mission II grounding, in progress)")

concepts = []


def src(path, section):
    return {"path": path, "section": section}


def ms(path, section, pm):
    return {"path": path, "section": section, "generating_provider_model": pm}


def C(**kw):
    kw.setdefault("related", [])
    kw.setdefault("merged_sources", [])
    kw.setdefault("duplication_note", None)
    kw.setdefault("concept_tier", "full_build")
    kw.setdefault("source_mission", "hydrogen-mission-i")
    concepts.append(kw)


def fp(tags, resource, role, key, env):
    return {"engine_tags": tags, "resource": resource, "role": role,
            "key_talents": key, "primary_environment": env}


def build_src(n, title, ext_file, ext_lines):
    return src(COMP, f"## BUILD-{n:02d}: {title}"), [ms(f"{EXT}/{ext_file}", ext_lines, "unknown")]


HDR = ("Compendium header and WOW_FOREVER_BUILD_INDEX.md list split {h} and professions {hp}; the body "
       "section and the external source file give split {b} and professions {bp}. Body treated as canonical.")

# ---------------------------------------------------------------- ROGUE
s, m = build_src(1, "Dwarf Rogue — Non-Haste-Racial Venom/Shank Poison & Bleed Specialist", "rogue_part1.md", "## Dwarf Rogue Build 1 (a) (L16-L69)")
C(id="H1-ROG-001", name="Non-Haste-Racial Venom/Shank Poison & Bleed Specialist", race="Dwarf", cls="Rogue",
  talent_split="36/3/12 (Assassination/Combat/Subtlety)",
  essential_talents=["Venom", "Mutilate", "Blood Splatter", "Vigor", "Cold Blood", "Seal Fate", "Vile Poisons", "Improved Poisons", "Dirty Tricks", "Deflection"],
  defining_interaction="Baseline Shank (5 Energy, refunds 15/25) triggers Venom's 6s +30% poison damage / +20% application window while sharpening stones stack concurrently with poisons, so armor-ignoring bleeds and critting AP-scaled poisons layer on one target.",
  combat_loop="Garrote (Blood Splatter extended) or Cheap Shot -> Shank to open Venom window -> Mutilate -> Rupture/Eviscerate while poisons tick; Stoneform, Vanish, Evasion for resets.",
  resource_engine="Shank energy refund + Relentless Strikes + Vigor max-energy headroom.",
  primary_objective="Sustained single-target poison/bleed attrition without a haste racial (dungeons, world PvP mirror matchups).",
  racial_contribution="Artisan's Precision +1% hit eases dual-wield hit; Stoneform cleanses/immunes enemy bleeds and poisons and gives -10% physical damage; Big Game Hunter for beast quests; Find Treasure chest routes.",
  profession_contribution=[{"profession": "Blacksmithing", "role": "Sharpening stones that stack with poisons, belt socket buckles, portable Repair All"}, {"profession": "Mining", "role": "Ore supply, overlaps Find Treasure routes, crate turn-ins"}],
  equipment_dependencies="Slow MH dagger + fast OH dagger; dense/elemental sharpening stones stacked with Deadly/Instant/Wound poison; First Aid curatives.",
  source_file=s, merged_sources=m + [ms(POST, f"## 2 candidates/0/0/idea/3 ({RP1})", PM_MED), ms(POST, f"## 2 candidates/0/1/idea/3 ({RP1})", PM_MED)],
  generating_provider_model="unknown",
  provenance_note="Expansion authored by an AGY Rogue specialist subagent (HOWLDREAM_WOW_FOREVER_DOGFOOD.md); no per-build run manifest. Seeded by Cycle 1A.",
  known_limitations=[HDR.format(h="21/9/21", hp="Alchemy + Herbalism", b="36/3/12", bp="Blacksmithing + Mining"),
                     "Vigor rank cap (1 vs 2) and Opportunity/Mutilate interaction [Unknown]."],
  duplication_note="Post-improvement units 'Stoneform Anti-Attrition Poison-Brewer' and 'Shank/Venom Rapid-Application Poison Assassin' re-propose this engine; merged.",
  related=["H1-ROG-005", "H1-ROG-011"],
  mechanical_fingerprint=fp(["shank-venom-poison-window", "poison-stone-stacking", "bleed-extension", "stoneform-dot-reversal"], "energy", "melee-dps", ["Venom", "Mutilate", "Blood Splatter", "Vigor"], ["dungeons", "world-pvp"]))

s, m = build_src(2, "Dwarf Rogue — Shinobi-Inspired Infiltration & Lockpicking/Find Treasure/Sabotage Specialist", "rogue_part1.md", "## Dwarf Rogue Build 2 (b) (L70-L124)")
C(id="H1-ROG-002", name="Shinobi Infiltration, Lockpicking & Sabotage Specialist", race="Dwarf", cls="Rogue",
  talent_split="11/5/35",
  essential_talents=["Death Mark", "Boot Knife", "Preparation", "Premeditation", "Hemorrhage", "Ghostly Strike", "Dirty Tricks", "Blood Splatter", "Efficient Strikes"],
  defining_interaction="Death Mark stores dealt damage (including Garrote/Rupture bleeds) for 6s; Shank with Boot Knife adds combo points so a 5-CP finisher plus explosives land inside the storage window before detonation.",
  combat_loop="Premeditation/Garrote -> Death Mark -> Shank (Boot Knife CPs) + discounted Hemorrhage -> 5-CP Rupture/Eviscerate (+ grenade/sapper) before detonation -> Vanish or Stoneform + Blind; Preparation resets.",
  resource_engine="Shank refund, Efficient Strikes Hemorrhage discount, Dirty Tricks cheap Sap/Blind.",
  primary_objective="Stealth infiltration, lock/chest/route control and burst deletion of isolated targets.",
  racial_contribution="Find Treasure chest routes; Stoneform clears DoTs before Vanish; Artisan's Precision.",
  profession_contribution=[{"profession": "Engineering", "role": "Grenades, sapper charges, parachute/goggles, tinkers"}, {"profession": "Mining", "role": "Ore for explosives; Melee AP camp upgrade"}],
  equipment_dependencies="Slow 1H sword/fist MH + fast dagger OH; weightstones with poisons; Iron Grenades, Goblin Sapper Charges.",
  source_file=s,
  merged_sources=m + [ms(FRAG, f"### Cycle 1A candidates/0/0/idea/2 ({R1A})", PM_1A), ms(FRAG, f"### Cycle 1A candidates/0/1/idea/1 ({R1A})", PM_1A), ms(FRAG, f"### Cycle 1A candidates/0/2/idea/1 ({R1A})", PM_1A), ms(POST, f"## 2 candidates/0/0/idea/2 ({RP1})", PM_MED)],
  generating_provider_model="unknown",
  provenance_note="Specialist expansion of Cycle 1A candidates/0/0/idea/2; Cycle 1A produced this 'Shinobi Poison-Saboteur' three times (drift audit item 3) and the post-improvement run produced it again.",
  known_limitations=[HDR.format(h="16/14/21", hp="Engineering + Mining", b="11/5/35", bp="Engineering + Mining"),
                     "[CONFLICT] Boot Knife: 20% chance at 5/5 for +2 CP (grounding) vs guaranteed +2 CP (secondary summaries).",
                     "Death Mark tier (31 vs 40) [Unknown]; whether explosive damage is stored by Death Mark [Unknown]."],
  duplication_note="Four native units across Cycle 1A and the post-improvement run collapse to this concept; merged.",
  related=["H1-ROG-008", "H1-ROG-009", "H1-ROG-010", "H1-ROG-012"],
  mechanical_fingerprint=fp(["death-mark-burst-window", "boot-knife-shank-cp", "stealth-infiltration-lockpick", "explosive-finisher"], "energy", "stealth-burst-utility", ["Death Mark", "Boot Knife", "Preparation", "Hemorrhage"], ["world-pvp", "dungeons", "exploration"]))

s, m = build_src(3, "Dwarf Rogue — Defensive Counterattacking Parry/Riposte/Dodge/Stoneform Attrition Specialist", "rogue_part1.md", "## Dwarf Rogue Build 3 (c) (L125-L177)")
C(id="H1-ROG-003", name="Parry/Riposte/Dodge Counter-Duelist", race="Dwarf", cls="Rogue",
  talent_split="0/35/16",
  essential_talents=["Deflection", "Riposte", "Lightning Reflexes", "Endurance", "Setup", "Ghostly Strike", "Hack and Slash", "Flash of Steel", "Blade Flurry", "Efficient Strikes"],
  defining_interaction="Incoming melee becomes offense: parries enable Riposte (150% weapon damage + 6s disarm) and dodges/resists roll Setup's 45% bonus combo point, while Endurance shortens Evasion up to 60%.",
  combat_loop="Counter-engage -> Ghostly Strike -> Shank (Flash of Steel) + Sinister Strike -> Riposte on parry -> Setup CPs -> Rupture/Kidney/SnD -> Evasion + Stoneform in brawls.",
  resource_engine="Free Setup combo points from enemy attacks + Flash of Steel Shank energy + Efficient Strikes.",
  primary_objective="Melee attrition dueling and dungeon off-peeling without claiming a tank role.",
  racial_contribution="Stoneform -10% physical damage + bleed/poison cleanse; Big Game Hunter vs beasts/pets.",
  profession_contribution=[{"profession": "Leatherworking", "role": "Temporary bracer armor kits, speed saddles, bags"}, {"profession": "Skinning", "role": "Crit camp buff, hide supply"}],
  equipment_dependencies="Slow 1H mace MH + fast mace/fist OH (Hack and Slash mace armor penetration); weightstones with poisons.",
  source_file=s,
  merged_sources=m + [ms(FRAG, f"### Cycle 1A candidates/0/0/idea/1 ({R1A})", PM_1A), ms(FRAG, f"### Cycle 1A candidates/0/1/idea/2 ({R1A})", PM_1A), ms(FRAG, f"### Cycle 1A candidates/0/2/idea/2 ({R1A})", PM_1A),
                      ms(FRAG, "## 3 ext-22/idea/1 (rogue_part3-22)", PM_SPEC), ms(f"{EXT}/rogue_part3.md", "## Experimental IDEA: Dream Fragments (Evasion-Riposte Dungeon Off-Peeler)", PM_SPEC), ms(POST, f"## 2 candidates/0/0/idea/1 ({RP1})", PM_MED)],
  generating_provider_model="unknown",
  known_limitations=[HDR.format(h="12/23/16", hp="Blacksmithing + Mining (or LW)", b="0/35/16", bp="Leatherworking + Skinning"),
                     "Ghostly Strike exact tier and Flash of Steel rank math [Unknown]; Setup internal cooldown [Unknown].",
                     "Merged Cycle 1A seeds cited removed Classic mechanics ('Gun' racial pull, 'Mace Specialization stuns')."],
  duplication_note="Cycle 1A produced three Riposte duelist variants, ext-22 restates the same 0/35/16 talents, and the post-improvement run re-proposed it; all merged.",
  related=["H1-ROG-016", "H2P-ROG-001", "H1-WAR-003"],
  mechanical_fingerprint=fp(["parry-riposte-disarm", "setup-dodge-cp", "evasion-cd-compression", "stoneform-physical-dr"], "energy", "melee-counter-duelist", ["Riposte", "Setup", "Endurance", "Ghostly Strike"], ["world-pvp", "dungeons", "solo-pve"]))

s, m = build_src(4, "Dwarf Rogue — Big Game Hunter / Survivalist Track-Raider & Field Apothecary", "rogue_part1.md", "## Dwarf Rogue Build 4 (d) (L178-L227)")
C(id="H1-ROG-004", name="Big Game Hunter Dual-Axe Track-Raider & Field Apothecary", race="Dwarf", cls="Rogue",
  talent_split="16/35/0",
  essential_talents=["Hack and Slash", "Flash of Steel", "Blade Flurry", "Efficient Strikes", "Endurance", "Blood Splatter", "Improved Poisons"],
  defining_interaction="Hack and Slash gives 1H axes extra-attack procs, so dual axes multiply poison and weapon-enchant triggers, amplified vs beasts by Big Game Hunter and sustained by Alchemy Mixology elixirs.",
  combat_loop="Garrote/Cheap Shot -> Slice and Dice -> Sinister Strike + Shank -> axe extra-attack procs -> Blade Flurry on packs -> Rupture/Eviscerate.",
  resource_engine="Flash of Steel Shank + Efficient Strikes + self-gathered Thistle Tea.",
  primary_objective="Open-world beast/elite grinding, herb and chest collection, contested-zone farming.",
  racial_contribution="Big Game Hunter +5% vs beasts; Find Treasure; Artisan's Precision; Stoneform.",
  profession_contribution=[{"profession": "Alchemy", "role": "Mixology elixirs/flasks, Philosopher's Stone, reputation elixirs"}, {"profession": "Herbalism", "role": "Herbs for Alchemy, Thistle Tea, Vanish/Blind reagents; Intellect candle camp buff"}],
  equipment_dependencies="Dual 1H axes; Philosopher's Stone trinket; sharpening stones with poisons.",
  source_file=s, merged_sources=m, generating_provider_model="unknown",
  known_limitations=[HDR.format(h="16/17/18", hp="Leatherworking + Skinning", b="16/35/0", bp="Alchemy + Herbalism"),
                     "Composure/Flawless Execution placement and Adrenaline Rush tier [Unknown]; Big Game Hunter vs Druid beast forms [Unknown]."],
  related=["H1-ROG-001"],
  mechanical_fingerprint=fp(["axe-extra-attack-procs", "beast-damage-bonus", "mixology-elixir-sustain"], "energy", "melee-dps", ["Hack and Slash", "Flash of Steel", "Blade Flurry"], ["solo-pve", "economy", "world-pvp"]))

s, m = build_src(5, "Gnome Rogue — Expansive Mind (+5% Max Energy) + Vigor + Eureka! Cost-Compression Finisher Burst", "rogue_part2.md", "## Gnome Rogue Build 5 (a) (L7-L62)")
C(id="H1-ROG-005", name="Expansive Mind + Vigor + Eureka! Energy-Compression Finisher Burst", race="Gnome", cls="Rogue",
  talent_split="37/0/14",
  essential_talents=["Vigor", "Venom", "Mutilate", "Cold Blood", "Seal Fate", "Relentless Strikes", "Blood Splatter", "Dirty Tricks"],
  defining_interaction="An enlarged energy pool (Expansive Mind +5% and Vigor) is spent inside Eureka!'s 8s -10% cost/+10% non-periodic damage window, chaining two 5-CP finishers without waiting on regen.",
  combat_loop="Pool energy in stealth -> Garrote/Cheap Shot -> Eureka! -> Shank (Venom) -> Mutilate -> Cold Blood Eviscerate -> Relentless refund -> second Mutilate -> Rupture/Kidney before window ends.",
  resource_engine="Max-energy headroom + Eureka! cost discount + Shank and Relentless Strikes refunds.",
  primary_objective="Compressed single-target burst windows (PvP healer deletion, boss phases).",
  racial_contribution="Expansive Mind (+5% max energy) and Eureka! define the engine; Escape Artist root/snare break.",
  profession_contribution=[{"profession": "Enchanting", "role": "Ring enchants, disenchant self-crafted greens"}, {"profession": "Tailoring", "role": "Cloth Scavenging from pickpocketed humanoids, cloak embroidery"}],
  equipment_dependencies="Slow MH dagger + fast OH dagger; sharpening stones with poisons; Thistle Tea.",
  source_file=s,
  merged_sources=m + [ms(FRAG, f"### Cycle 1A candidates/0/0/idea/4 ({R1A})", PM_1A), ms(FRAG, f"### Cycle 1A candidates/0/2/idea/4 ({R1A})", PM_1A), ms(POST, f"## 2 candidates/0/0/idea/4 ({RP1})", PM_MED)],
  generating_provider_model="unknown",
  known_limitations=[HDR.format(h="21/8/22", hp="Enchanting + Engineering", b="37/0/14", bp="Enchanting + Tailoring"),
                     "Expansive Mind/Vigor stacking and Eureka! rounding on Shank cost [Unknown]; whether Instant Poison counts as non-periodic for Eureka! [Unknown]."],
  duplication_note="Cycle 1A units 0/0/4 and 0/2/4 and post-improvement 0/0/4 are the same energy-pool + Eureka! engine; merged.",
  related=["H1-ROG-007", "H1-ROG-013", "H1-ROG-020", "H1-WAR-001", "H1-WLK-005"],
  mechanical_fingerprint=fp(["eureka-burst-window", "max-resource-pooling", "energy-cost-compression", "double-finisher-chain"], "energy", "melee-burst", ["Vigor", "Mutilate", "Cold Blood", "Seal Fate"], ["world-pvp", "dungeons"]))

s, m = build_src(6, "Gnome Rogue — Escape Artist + Flash of Steel / Shank / Boot Knife Rapid-Attack & Mobility Skirmisher", "rogue_part2.md", "## Gnome Rogue Build 6 (b) (L63-L118)")
C(id="H1-ROG-006", name="Flash of Steel / Shank / Boot Knife Rapid-Attack Mobility Skirmisher", race="Gnome", cls="Rogue",
  talent_split="0/31/20",
  essential_talents=["Flash of Steel", "Boot Knife", "Hemorrhage", "Ghostly Strike", "Setup", "Endurance", "Efficient Strikes", "Hack and Slash", "Deflection", "Riposte"],
  defining_interaction="Flash of Steel lowers Shank's cooldown and raises its energy return while Boot Knife attaches combo points, turning one 5-energy off-hand stab into an energy generator, CP fountain and Crippling Poison applicator.",
  combat_loop="Cheap Shot/Garrote -> Hemorrhage + Ghostly Strike -> frequent Shank -> Eviscerate/Kidney/SnD -> Eureka! during Shank cycles -> Escape Artist and short Sprint to keep contact.",
  resource_engine="Shank cooldown-reduced energy battery + Efficient Strikes + Expansive Mind.",
  primary_objective="Sticky anti-kite skirmishing vs Frost Mages and Hunters.",
  racial_contribution="Escape Artist breaks roots/snares; Eureka!; Expansive Mind.",
  profession_contribution=[{"profession": "Alchemy", "role": "Swiftness/Free Action potions, Mixology, Philosopher's Stone"}, {"profession": "Herbalism", "role": "Thistle Tea reagents, herbs"}],
  equipment_dependencies="Dual ultra-fast fist weapons (Hack and Slash fist crit); thrown weapon; stones with Crippling/Wound poison.",
  source_file=s, merged_sources=m + [ms(FRAG, f"### Cycle 1A candidates/0/2/idea/3 ({R1A})", PM_1A)], generating_provider_model="unknown",
  known_limitations=[HDR.format(h="21/16/14", hp="Leatherworking + Skinning", b="0/31/20", bp="Alchemy + Herbalism"),
                     "Self-flagged: 20 Subtlety may only afford partial Boot Knife ranks; [CONFLICT] Boot Knife proc vs guaranteed CPs."],
  duplication_note="Cycle 1A 0/2/3 'Clockwork Thrown-and-Fist Skirmisher' is the same fist-weapon Escape Artist kiting engine; merged.",
  related=["H1-ROG-007", "H1-ROG-015"],
  mechanical_fingerprint=fp(["shank-cd-energy-battery", "boot-knife-shank-cp", "root-break-sticking"], "energy", "melee-skirmisher", ["Flash of Steel", "Boot Knife", "Setup"], ["world-pvp", "battlegrounds"]))

s, m = build_src(7, "Gnome Rogue — Gadget / Unusual-Weapon Combat & Enchanting/Engineering Hybrid", "rogue_part2.md", "## Gnome Rogue Build 7 (c) (L119-L170)")
C(id="H1-ROG-007", name="Gadget / Mixed-Weapon Adrenaline Rush Burst Hybrid", race="Gnome", cls="Rogue",
  talent_split="11/40/0",
  essential_talents=["Adrenaline Rush", "Blade Flurry", "Hack and Slash", "Flash of Steel", "Efficient Strikes", "Composure", "Flawless Execution", "Riposte"],
  defining_interaction="Adrenaline Rush (2x regen), Blade Flurry and Eureka! overlap with mixed-weapon Hack and Slash procs (mace armor pen MH, axe/fist OH) and Engineering tinkers in one 8s burst.",
  combat_loop="Slice and Dice -> Adrenaline Rush + Blade Flurry + Eureka! -> Sinister Strike + Shank + Eviscerate/Rupture while firing tinkers/explosives.",
  resource_engine="Adrenaline Rush doubled regen + Eureka! discount + Expansive Mind + Shank.",
  primary_objective="Multi-target cleave and mechanical burst windows.",
  racial_contribution="Engineering Specialization; Eureka!; Expansive Mind; Escape Artist.",
  profession_contribution=[{"profession": "Engineering", "role": "Tinkers, explosives, reflectors, Net-o-Matic, gun"}, {"profession": "Enchanting", "role": "Ring enchants, weapon procs"}],
  equipment_dependencies="1H mace MH + fast axe or fist OH; Engineering gadgets.",
  source_file=s, merged_sources=m + [ms(FRAG, f"### Cycle 1A candidates/0/1/idea/3 ({R1A})", PM_1A), ms(POST, f"## 2 candidates/0/1/idea/5 ({RP1})", PM_MED)], generating_provider_model="unknown",
  known_limitations=[HDR.format(h="16/21/14", hp="Engineering + Enchanting", b="11/40/0", bp="Engineering + Enchanting"),
                     "Whether tinkers scale with Eureka! or cleave via Blade Flurry [Unknown]."],
  duplication_note="Cycle 1A 'Eureka! Fist-Weapon Gadget-Brawler' and post-improvement 'Twin-Fist On-Hit Proc & Buff-Stacker' share this Adrenaline Rush/Blade Flurry/Eureka! proc engine; merged.",
  related=["H1-ROG-005", "H1-ROG-006"],
  mechanical_fingerprint=fp(["eureka-burst-window", "doubled-energy-regen", "mixed-weapon-spec-procs", "gadget-burst"], "energy", "melee-cleave-burst", ["Adrenaline Rush", "Blade Flurry", "Hack and Slash"], ["dungeons", "battlegrounds"]))

s, m = build_src(8, "Human Rogue — Ruthless + Will to Survive + Perception Counter-Infiltrator", "rogue_part3.md", "## Overlooked Human Rogue Build 8 (L7-L59)")
C(id="H1-ROG-008", name="Perception + Will to Survive Counter-Infiltrator", race="Human", cls="Rogue",
  talent_split="16/0/35",
  essential_talents=["Death Mark", "Boot Knife", "Preparation", "Premeditation", "Setup", "Ghostly Strike", "Hemorrhage", "Blood Splatter", "Dirty Tricks"],
  defining_interaction="Perception reveals enemy stealthers before their opener and Will to Survive breaks stuns without the PvP trinket, forcing mirror rogues into a Death Mark + bleed cycle.",
  combat_loop="Perception -> Premeditation + Cheap Shot/Garrote -> Death Mark -> Shank (Boot Knife) -> Hemorrhage -> Rupture; if opened on, Will to Survive -> Blind or Ghostly Strike + Evasion into detonation.",
  resource_engine="Shank refund + Ruthlessness + Setup CPs.",
  primary_objective="Anti-stealth counterplay in world PvP and battlegrounds.",
  racial_contribution="Perception (20s stealth detection), Will to Survive (stun break), Ruthless +1% crit, The Human Spirit.",
  profession_contribution=[{"profession": "Blacksmithing", "role": "Belt socket buckles, sharpening stones stacking with poisons"}, {"profession": "Leatherworking", "role": "Bracer armor kits, speed saddle"}],
  equipment_dependencies="Dual 1H swords or sword + dagger; stones with poisons.",
  source_file=s, merged_sources=m, generating_provider_model="unknown",
  known_limitations=[HDR.format(h="16/16/19", hp="Alchemy + Tailoring", b="16/0/35", bp="Blacksmithing + Leatherworking"),
                     "Death Mark tier (31 vs 40) and Boot Knife gate [Unknown]; Will to Survive vs PvP trinket shared CD [Unknown]."],
  related=["H1-ROG-002", "H1-ROG-014", "H1-MAG-006", "H1-HUN-001"],
  mechanical_fingerprint=fp(["stealth-detection-preempt", "stun-break-racial", "death-mark-burst-window", "boot-knife-shank-cp"], "energy", "anti-stealth-duelist", ["Death Mark", "Boot Knife", "Preparation"], ["world-pvp", "battlegrounds"]))

s, m = build_src(9, "Night Elf Rogue — Quickness + Elune's Light + Shadowmeld Combat-Drop Ambush Loop", "rogue_part3.md", "## Overlooked Night Elf Rogue Build 9 (L60-L114)")
C(id="H1-ROG-009", name="Elune's Light + Combat-Shadowmeld Ambush Reset Loop", race="Night Elf", cls="Rogue",
  talent_split="20/0/31",
  essential_talents=["Venom", "Death Mark", "Boot Knife", "Preparation", "Premeditation", "Setup", "Ghostly Strike", "Opportunity", "Blood Splatter"],
  defining_interaction="Elune's Light (+10% crit, 15s) is timed with Shank->Venom critting poisons and Death Mark storage, then combat-usable Shadowmeld or Vanish (+Preparation) resets for another stealth opener.",
  combat_loop="Stalk (Quickness + stealth talents) -> Elune's Light -> Premeditation + Ambush/Garrote -> Death Mark -> Shank (Venom + Boot Knife) -> Backstab/Eviscerate/Rupture -> Shadowmeld or Vanish -> Preparation -> re-open.",
  resource_engine="Shank refund + Boot Knife and Setup CPs + Thistle Tea.",
  primary_objective="Repeatable ambush/disengage cycles in world PvP.",
  racial_contribution="Elune's Light crit window, combat Shadowmeld aggro/target drop, Quickness dodge/speed, Wisp Spirit.",
  profession_contribution=[{"profession": "Enchanting", "role": "Ring, cloak and weapon crit enchants"}, {"profession": "Herbalism", "role": "Swiftthistle for Thistle Tea; contested herbs"}],
  equipment_dependencies="Slow MH dagger + fast OH dagger; stones with poisons.",
  source_file=s, merged_sources=m, generating_provider_model="unknown",
  known_limitations=[HDR.format(h="16/14/21 (alt 20/0/31)", hp="Leatherworking + Herbalism", b="20/0/31", bp="Enchanting + Herbalism"),
                     "Tier-gate risk, self-flagged: Venom is a 20-point-tier talent but the split has exactly 20 Assassination points, so Venom may be unreachable ('Venom (20 vs 21) [Unknown]').",
                     "Combat Shadowmeld vs re-stealth/Ambush availability [Unknown]; Death Mark tier [Unknown]."],
  related=["H1-ROG-002", "H1-ROG-014", "H1-HUN-003"],
  mechanical_fingerprint=fp(["crit-window-racial", "combat-stealth-reset", "shank-venom-poison-window", "death-mark-burst-window"], "energy", "stealth-burst", ["Venom", "Death Mark", "Preparation"], ["world-pvp"]))

# Cycle 5 descendants (Dwarf Rogue)
for vid, vnum, nm, loop, prof, extra in [
    ("H1-ROG-010", 1, "Dual-Dagger Shank/Venom/Boot Knife Infiltrator (Engineering/Tailoring)",
     "Stealth Sap/Distract isolation -> Ambush/Backstab or Garrote -> Shank refunds + Venom window stacking Wound/Mind-Numbing/Crippling -> Boot Knife pressure -> Engineering grenades -> Stoneform before Vanish/Preparation.",
     [{"profession": "Engineering", "role": "Sabotage explosives, goggles, PvP gadgets"}, {"profession": "Tailoring", "role": "Cloth Scavenging, cloak embroidery"}], []),
    ("H1-ROG-011", 2, "Poison-Apothecary Speed-Saddle Skirmisher (Alchemy/Leatherworking)",
     "Mounted/dismounted ambush of backline healers using speed-saddle range control -> Shank chains + Venom poison windows -> Stoneform + Mixology elixirs + Philosopher's Stone to out-sustain DoT trades.",
     [{"profession": "Alchemy", "role": "Mixology, Philosopher's Stone, reputation elixirs"}, {"profession": "Leatherworking", "role": "Bracer armor kits, speed saddles"}], []),
    ("H1-ROG-012", 3, "Curative & Chest-Economy Objective Saboteur (First Aid + Find Treasure)",
     "Avoid fair duels; contest chests/nodes with Find Treasure, Lockpicking, Sap, Blind and Crippling/Mind-Numbing Shank-Venom tags; reset with Stoneform + First Aid curatives/potions and Vanish.",
     [{"profession": "First Aid (secondary)", "role": "Bleed/poison/disease curatives and healing potions"}, {"profession": "Herbalism + Mining (or Enchanting + Leatherworking)", "role": "Node monopolization or ring enchants/bracer kits"}],
     [ms(FRAG, f"### Cycle 1A candidates/0/0/idea/3 ({R1A})", PM_1A), ms(POST, f"## 2 candidates/0/1/idea/1 ({RP1})", PM_MED)]),
]:
    C(id=vid, concept_tier="descendant_variant", name=nm, race="Dwarf", cls="Rogue",
      talent_split="not specified (16/32/48 milestone allocation + 3 flex)",
      essential_talents=["Shank (baseline)", "Venom"] + (["Boot Knife", "Preparation"] if vnum == 1 else (["Lockpicking (class skill)"] if vnum == 3 else [])),
      defining_interaction={1: "Shank refunds and Boot Knife CPs inside the Venom window across three utility poisons, with Engineering grenades as finishers.",
                            2: "Speed-saddle engagement-range control replaces Engineering burst; Venom windows plus Mixology/Philosopher's Stone sustain win DoT trades.",
                            3: "Objective/chest denial in place of dueling; Stoneform and First Aid curatives give mana-free resets after stealing nodes."}[vnum],
      combat_loop=loop, resource_engine="Shank energy refund (5 cost -> 15/25 return).",
      primary_objective={1: "Caster/healer pressure via infiltration", 2: "Mounted world-PvP harassment and sustain", 3: "Chest/node economy denial in world PvP"}[vnum],
      racial_contribution="Artisan's Precision +1% hit; Stoneform -10% physical DR + cleanse" + ("; Find Treasure" if vnum == 3 else ""),
      profession_contribution=prof, equipment_dependencies="Dual fast daggers" if vnum < 3 else "not specified",
      source_file=src(COMP, f"### Cycle 5 ({R5}) — Dwarf Rogue Shinobi Descendant Variants; {R5}/candidates/0/0/idea/{vnum}"),
      merged_sources=[ms(f"{H1}/runs/{R5}/discovery.json", f"candidates/0/1 Variant {vnum} facet units", PM_MED)] + extra,
      generating_provider_model=PM_MED,
      known_limitations=["Talent split not specified at point level.", "Run flagged DISCOVERY_ANCHORING_HIGH (development purpose with evidence supplied).",
                         "Candidate 0/1 restates candidate 0/0 variants as per-facet IDEA lines (identity/loop/leveling/professions): intra-run duplication."],
      duplication_note=("Cycle 1A 'Subterranean Scavenger' and post-improvement 'Vault-Breacher & Node-Hijacker' share this objective-denial engine; merged." if vnum == 3 else "Candidate 0/0 and 0/1 variant restatements merged."),
      related=["H1-ROG-002"] + (["H1-ROG-018"] if vnum == 2 else []),
      mechanical_fingerprint=fp({1: ["shank-venom-poison-window", "boot-knife-shank-cp", "explosive-finisher"],
                                 2: ["shank-venom-poison-window", "speed-saddle-engagement-control", "mixology-elixir-sustain"],
                                 3: ["objective-chest-denial", "curative-reset-loop", "stoneform-dot-reversal"]}[vnum],
                                "energy", {1: "stealth-burst", 2: "mounted-skirmisher", 3: "objective-raider"}[vnum],
                                ["Venom"] + (["Boot Knife"] if vnum == 1 else []),
                                {1: ["world-pvp", "battlegrounds"], 2: ["world-pvp"], 3: ["world-pvp", "economy", "exploration"]}[vnum]))

# Rogue fragments
C(id="H1-ROG-013", concept_tier="fragment", name="Debuff-Architect & CC-Chain Enabler", race="Gnome", cls="Rogue", talent_split="24/5/22",
  essential_talents=["Improved Expose Armor", "Improved Kidney Shot", "Hemorrhage", "Improved Gouge", "Preparation", "Relentless Strikes", "Ruthlessness"],
  defining_interaction="Expansive Mind and Eureka! energy efficiency is spent on debuff/CC finishers (Expose Armor, Kidney Shot, Hemorrhage amp) for group force-multiplication instead of personal damage.",
  combat_loop="Not detailed beyond weaving Expose Armor, Kidney Shot, Hemorrhage and Gouge with Preparation resets.",
  resource_engine="Expansive Mind + Eureka! + Relentless Strikes.", primary_objective="Small-group force multiplication and healer lockdown.",
  racial_contribution="Expansive Mind, Eureka!.", profession_contribution=[], equipment_dependencies="not specified in source excerpt",
  source_file=src(FRAG, f"### Cycle 1A — Rogues; {R1A}/candidates/0/1/idea/4"), generating_provider_model=PM_1A,
  known_limitations=["Unexpanded IDEA unit; talent names partly Classic-era (Improved Expose Armor/Kidney Shot) not checked against Forever trees."],
  related=["H1-ROG-005", "H1-ROG-016"],
  mechanical_fingerprint=fp(["debuff-support-finishers", "cc-chain-lockdown", "eureka-burst-window"], "energy", "support-controller", ["Improved Expose Armor", "Improved Kidney Shot", "Hemorrhage"], ["battlegrounds", "world-pvp"]))

C(id="H1-ROG-014", concept_tier="fragment", name="Shadowmeld-Sentry Stealth-vs-Stealth Interceptor", race="Night Elf", cls="Rogue", talent_split="21/5/25 (unit 0/1/5)",
  essential_talents=["Master of Deception", "Heightened Senses", "Improved Sap", "Hemorrhage", "Preparation", "Improved Expose Armor"],
  defining_interaction="Stacks stealth and stealth-detection to win stealth-vs-stealth reconnaissance at static objectives, pre-Sapping healers and peeling divers.",
  combat_loop="Guard objectives in stealth, out-spot enemy stealthers, Sap/Distract, bleed with Garrote/Rupture/Hemorrhage, Preparation resets.",
  resource_engine="not specified", primary_objective="Objective guarding and anti-stealth reconnaissance.",
  racial_contribution="Shadowmeld stealth bonus, Quickness dodge (unit also cites removed Nature Resistance).", profession_contribution=[],
  equipment_dependencies="Crossbow for peeling (unit 0/2/5).",
  source_file=src(FRAG, f"### Cycle 1A — Rogues; {R1A}/candidates/0/1/idea/5"),
  merged_sources=[ms(FRAG, f"### Cycle 1A; {R1A}/candidates/0/2/idea/5", PM_1A)], generating_provider_model=PM_1A,
  known_limitations=["Cites Night Elf Nature Resistance, removed in WoW Forever (rogue_part1.md drift audit item 2).", "Heightened Senses not verified against Forever tree."],
  duplication_note="Units 0/1/5 and 0/2/5 propose the same NE anti-stealth sentry; merged.",
  related=["H1-ROG-009", "H1-ROG-008"],
  mechanical_fingerprint=fp(["stealth-vs-stealth-detection", "objective-guard-sap"], "energy", "anti-stealth-sentry", ["Master of Deception", "Heightened Senses", "Improved Sap"], ["battlegrounds", "world-pvp"]))

C(id="H1-ROG-015", concept_tier="fragment", name="Escape-Artist Gadget Kiter / Bleed-Poison Skirmisher", race="Gnome", cls="Rogue", talent_split="not specified",
  essential_talents=["Improved Sprint", "Improved Gouge", "Kidney Shot", "Blind", "Garrote", "Rupture"],
  defining_interaction="Escape Artist + Sprint/Gouge/Kidney/Blind chains and Engineering CC gadgets let a rogue kite melee and bleed down healers instead of sticking.",
  combat_loop="Hit-and-run: apply bleeds and Crippling Poison, CC chain, Escape Artist roots, Vanish resets, gadget CC.",
  resource_engine="not specified", primary_objective="Kiting attrition vs melee and healers.",
  racial_contribution="Escape Artist; Eureka! windows for item bursts.",
  profession_contribution=[{"profession": "Engineering", "role": "CC gadgets, gun/thrown"}, {"profession": "Alchemy", "role": "listed as partner profession"}],
  equipment_dependencies="On-hit proc mace or dual fast fist/daggers + Engineering gun/thrown.",
  source_file=src(FRAG, f"### Cycle 1A — Rogues; {R1A}/candidates/0/0/idea/5"),
  merged_sources=[ms(POST, f"## 2 candidates/0/0/idea/5 ({RP1})", PM_MED)], generating_provider_model=PM_1A,
  known_limitations=["Unexpanded IDEA unit."], duplication_note="Post-improvement 'Gadget-Kiting Bleed & Poison Skirmisher' is the same engine; merged.",
  related=["H1-ROG-006", "H1-ROG-007"],
  mechanical_fingerprint=fp(["root-break-kiting", "cc-chain-lockdown", "gadget-cc"], "energy", "ranged-kiter-melee", ["Improved Sprint", "Improved Gouge"], ["world-pvp", "battlegrounds"]))

C(id="H1-ROG-016", concept_tier="fragment", name="Anti-Plate Chokepoint Disruptor", race="Dwarf", cls="Rogue", talent_split="not specified",
  essential_talents=["Improved Expose Armor", "Ghostly Strike", "Riposte", "Evasion"],
  defining_interaction="Armor shredding plus mace stun-locks and avoidance to briefly hold physical chokepoints vs heavy-armor targets.",
  combat_loop="Expose Armor on plate targets, stun-lock, Ghostly Strike/Riposte/Evasion while holding a chokepoint, Stoneform.",
  resource_engine="not specified", primary_objective="Small-scale chokepoint control vs plate.",
  racial_contribution="Stoneform.", profession_contribution=[{"profession": "Blacksmithing", "role": "Sharpening stones"}, {"profession": "Mining", "role": "Ore"}],
  equipment_dependencies="Dual maces or mace/sword.",
  source_file=src(POST, f"## 2. Post-Improvement Generated Rogue Concepts; {RP1}/candidates/0/1/idea/2"), generating_provider_model=PM_MED,
  known_limitations=["Cites 'Mace Specialization stun-locks', removed in WoW Forever (consolidated into Hack and Slash): Classic drift that persisted after the engine fixes."],
  related=["H1-ROG-003", "H1-ROG-013"],
  mechanical_fingerprint=fp(["armor-shred-debuff", "chokepoint-hold", "parry-riposte-disarm"], "energy", "melee-disruptor", ["Improved Expose Armor", "Riposte"], ["battlegrounds", "world-pvp"]))

C(id="H1-ROG-017", concept_tier="fragment", name="Sticky Anti-Caster Reflector & Interrupt Specialist", race="Gnome", cls="Rogue", talent_split="not specified",
  essential_talents=["Kick", "Gouge", "Kidney Shot"],
  defining_interaction="Eureka!-discounted Kick/Gouge/Kidney + Mind-Numbing chains with Engineering spell reflectors and Net-o-Matic to lock casters.",
  combat_loop="Escape Artist out of Frost Nova/Roots -> Eureka! -> Kick/Gouge/Kidney with Mind-Numbing Poison -> reflector vs burst.",
  resource_engine="Expansive Mind + Eureka!.", primary_objective="Caster lockdown.",
  racial_contribution="Escape Artist, Expansive Mind, Eureka!.",
  profession_contribution=[{"profession": "Engineering", "role": "Spell reflectors, Net-o-Matic"}, {"profession": "Enchanting", "role": "Self-disenchant, weapon/resist enchants"}],
  equipment_dependencies="not specified",
  source_file=src(POST, f"## 2. Post-Improvement Generated Rogue Concepts; {RP1}/candidates/0/1/idea/4"), generating_provider_model=PM_MED,
  known_limitations=["Unexpanded IDEA unit."], related=["H1-ROG-005"],
  mechanical_fingerprint=fp(["interrupt-lockdown", "spell-reflect-gadget", "eureka-burst-window"], "energy", "anti-caster", ["Kick", "Kidney Shot"], ["world-pvp", "battlegrounds"]))

C(id="H1-ROG-018", concept_tier="fragment", name="Consumable-Fueled Solo Scout & Caravan Raider", race="Gnome", cls="Rogue", talent_split="Subtlety (points not specified)",
  essential_talents=["Blind", "Vanish"],
  defining_interaction="Escape Artist/Blind/Vanish resets create windows for First Aid curatives and Philosopher's Stone potions; LW saddles dictate engagement range.",
  combat_loop="Blind/Vanish/Escape Artist reset -> curatives + Mixology-extended elixirs -> re-engage with armor kits active.",
  resource_engine="not specified", primary_objective="Solo caravan raiding and scouting.",
  racial_contribution="Escape Artist.",
  profession_contribution=[{"profession": "Alchemy", "role": "Mixology, Philosopher's Stone"}, {"profession": "Leatherworking", "role": "Armor kits, speed saddles"}],
  equipment_dependencies="not specified",
  source_file=src(FRAG, f"### Cycle 1D (wake); {R1D}/candidates/0/0/idea/11-15 (Concept 3)"), generating_provider_model=PM_1BCD,
  known_limitations=["Per-aspect IDEA lines (5 units for one concept), so clustered by 'Concept 3' label rather than mechanics (OBS-18)."],
  related=["H1-ROG-011"],
  mechanical_fingerprint=fp(["curative-reset-loop", "speed-saddle-engagement-control", "mixology-elixir-sustain"], "energy", "solo-raider", ["Blind", "Vanish"], ["world-pvp", "economy"]))

C(id="H1-ROG-019", concept_tier="fragment", name="Humanoid-Camp Cloth Scavenger / Pick-Pocket Syndicate Financier", race="Gnome", cls="Rogue", talent_split="21/0/30 (ext-23); Subtlety/Combat (1D)",
  essential_talents=["Master of Deception", "Dirty Tricks", "Vigor", "Blood Splatter"],
  defining_interaction="Stealth clears of humanoid strongholds combine Pick Pocket with Tailoring Cloth Scavenging, converting cloth/greens into enchanting materials, curatives and Waylaid Crate turn-ins.",
  combat_loop="Stealth clear with cheap Sap/Blind, Pick Pocket, Lockpicking; Blind/Gouge/Vanish resets into First Aid curatives (1D variant).",
  resource_engine="Expansive Mind + Eureka! energy (ext-23).", primary_objective="Economy: Merchant's Favor and gold from humanoid farming.",
  racial_contribution="Expansive Mind, Eureka!, Escape Artist.",
  profession_contribution=[{"profession": "Tailoring", "role": "Cloth Scavenging, embroidery"}, {"profession": "Enchanting or Alchemy", "role": "Ring enchants/shard transmutes (ext-23) or Mixology/Philosopher's Stone (1D)"}],
  equipment_dependencies="not specified",
  source_file=src(FRAG, "## 3; ext-23/idea/1 (rogue_part3-23)"),
  merged_sources=[ms(f"{EXT}/rogue_part3.md", "## Experimental IDEA: Dream Fragments (Pick-Pocket & Waylaid-Crate Syndicate Financier)", PM_SPEC), ms(FRAG, f"### Cycle 1D; {R1D}/candidates/0/1/idea/7-12 (Concept 2)", PM_1BCD)],
  generating_provider_model=PM_SPEC,
  known_limitations=["Unexpanded IDEA units; professions vary between merged sources."],
  duplication_note="Cycle 1D Concept 2 (Tailoring + Alchemy humanoid-camp scavenger) and ext-23 share the cloth-scavenging economy engine; merged.",
  related=["H1-ROG-005", "H1-PRI-006"],
  mechanical_fingerprint=fp(["cloth-scavenging-economy", "pickpocket-economy", "stealth-camp-clear"], "energy", "economy-farmer", ["Master of Deception", "Dirty Tricks"], ["economy", "solo-pve"]))

C(id="H1-ROG-020", concept_tier="fragment", name="Necrotic Apothecary-Thief & Eureka Vial-Saboteur", race="Gnome", cls="Rogue", talent_split="21/14/16",
  essential_talents=["Blood Splatter", "Venom", "Deflection", "Riposte", "Setup", "Ghostly Strike"],
  defining_interaction="Shank->Venom on critting AP-scaled poisons stacked with sharpening stones, with Warlock-style dual-DoT/curative attrition and Eureka! cost compression.",
  combat_loop="not detailed beyond the fragment line", resource_engine="Expansive Mind + Eureka!.",
  primary_objective="DoT attrition saboteur.", racial_contribution="Expansive Mind, Escape Artist, Eureka!.",
  profession_contribution=[{"profession": "Alchemy", "role": "per fragment (truncated in source)"}], equipment_dependencies="Sharpening stones with poisons.",
  source_file=src(FRAG, "## 3; ext-6/idea/1 (cross_pollination_part2-06)"),
  merged_sources=[ms(f"{EXT}/cross_pollination_part2.md", "## 3. Six Cross-Pollination IDEA: Dream Fragments", PM_SPEC)], generating_provider_model=PM_SPEC,
  known_limitations=["Listed as 'Cycle 3 Necrotic Apothecary IDEA' in the build index but never expanded."],
  related=["H1-ROG-001", "H1-ROG-005"],
  mechanical_fingerprint=fp(["shank-venom-poison-window", "poison-stone-stacking", "eureka-burst-window", "dual-dot-attrition"], "energy", "dot-attrition", ["Venom", "Blood Splatter", "Setup"], ["world-pvp"]))

C(id="H1-ROG-021", concept_tier="fragment", name="Thrown-Weapon Kite & Shank-Venom Skirmisher", race="Dwarf", cls="Rogue", talent_split="16/5/30",
  essential_talents=["Blood Splatter", "Dirty Tricks", "Endurance"],
  defining_interaction="Crippling/Mind-Numbing melee tags followed by ranged Throw kiting around terrain, sustained by Blacksmithing weightstones.",
  combat_loop="Melee poison tag -> Throw kite around pillars -> Endurance Sprint resets -> Stoneform.",
  resource_engine="not specified", primary_objective="Ranged-melee kiting skirmish.",
  racial_contribution="Artisan's Precision, Stoneform.",
  profession_contribution=[{"profession": "Blacksmithing", "role": "Weightstones stacking with poisons, belt buckles"}, {"profession": "Mining", "role": "Ore"}],
  equipment_dependencies="Thrown weapon slot.",
  source_file=src(FRAG, "## 3; ext-21/idea/1 (rogue_part3-21)"), merged_sources=[ms(f"{EXT}/rogue_part3.md", "## Experimental IDEA: Dream Fragments", PM_SPEC)], generating_provider_model=PM_SPEC,
  known_limitations=["Unexpanded IDEA unit."], related=["H1-ROG-001"],
  mechanical_fingerprint=fp(["thrown-kite", "poison-tag-kite"], "energy", "ranged-kiter-melee", ["Blood Splatter", "Endurance"], ["world-pvp"]))

C(id="H1-ROG-022", concept_tier="fragment", name="Human Spirit & Collaborative Camp Marathon Soloer", race="Human", cls="Rogue", talent_split="16/35/0",
  essential_talents=["Flash of Steel", "Hack and Slash"],
  defining_interaction="The Human Spirit + Ruthless + Flash of Steel Shank battery + camp upgrades and Philosopher's Stone remove eat/bandage downtime across solo elite chains.",
  combat_loop="not detailed", resource_engine="Shank battery; Spirit-driven out-of-combat recovery.",
  primary_objective="Continuous solo-elite leveling/farming.", racial_contribution="The Human Spirit, Ruthless, Will to Survive.",
  profession_contribution=[{"profession": "Alchemy", "role": "Mixology, Philosopher's Stone"}, {"profession": "Herbalism", "role": "Herbs"}],
  equipment_dependencies="1H axes/swords.",
  source_file=src(FRAG, "## 3; ext-24/idea/1 (rogue_part3-24)"), merged_sources=[ms(f"{EXT}/rogue_part3.md", "## Experimental IDEA: Dream Fragments", PM_SPEC)], generating_provider_model=PM_SPEC,
  known_limitations=["Unexpanded IDEA unit."], related=["H1-WAR-004", "H1-WLK-001"],
  mechanical_fingerprint=fp(["spirit-downtime-elimination", "shank-cd-energy-battery", "camp-buff-stacking"], "energy", "solo-grinder", ["Flash of Steel"], ["solo-pve"]))

# ---------------------------------------------------------------- MAGE
s, m = build_src(10, "Gnome Mage — Comprehension & Magical Weapon-Imbue Battlemage (Pipwick Sprocketblade)", "mage_builds.md", "## Gnome Concept A (L27-L88)")
C(id="H1-MAG-001", name="Comprehension Weapon-Imbue Frost Battlemage", race="Gnome", cls="Mage", talent_split="16/0/35",
  essential_talents=["Ice Lance", "Fingers of Frost", "Shatter", "Frostbite", "Improved Frost Nova", "Ice Barrier", "Cold Snap", "Arcane Shielding", "Wand Specialization", "Arcane Concentration"],
  defining_interaction="Comprehension imbue-blade progression (Coldflame Saber +98 Fire vs Frozen -> Narpas Sword -> Wit's Edge) turns frozen targets into melee-range spellblade hits inside Eureka!.",
  combat_loop="Frostbolt/Cone of Cold for Frostbite/Fingers of Frost -> step in on rooted target -> Eureka! -> Coldflame Saber swing into Ice Lance + Fire Blast -> Escape Artist.",
  resource_engine="Expansive Mind, Arcane Concentration, Manablade imbue, Wit's Edge melee Clearcasting.",
  primary_objective="Close-range spellblade play with accessible non-raid weapons.",
  racial_contribution="Eureka!, Escape Artist, Expansive Mind.",
  profession_contribution=[{"profession": "Blacksmithing", "role": "Belt buckles, resistance patterns, Repair All"}, {"profession": "Mining", "role": "Ore; Melee AP camp upgrade"}],
  equipment_dependencies="Coldflame Saber (lvl 21) -> Narpas Sword (34) -> Wit's Edge (57) via Comprehension.",
  source_file=s, merged_sources=m + [ms(FRAG, f"### Cycle 1B; {R1B}/candidates/0/0/idea/1", PM_1BCD), ms(FRAG, f"### Cycle 1B; {R1B}/candidates/0/1/idea/1", PM_1BCD)], generating_provider_model="unknown",
  known_limitations=[HDR.format(h="16/0/35", hp="Enchanting + Engineering", b="16/0/35", bp="Blacksmithing + Mining"),
                     "Ice Barrier placement and Coldflame scaling [Unknown]. v2 grounding notes Fingers of Frost shares proc chance with Frostbite (non-additive), which weakens the 'fish for both' loop."],
  duplication_note="Cycle 1B produced 'Coldflame Spellblade' twice (0/0/1, 0/1/1); merged.",
  related=["H1-MAG-007", "H1-MAG-010"],
  mechanical_fingerprint=fp(["comprehension-imbue-blade", "frozen-target-melee-bonus", "eureka-burst-window", "shatter-combo"], "mana", "melee-caster-hybrid", ["Ice Lance", "Fingers of Frost", "Arcane Shielding"], ["solo-pve", "world-pvp"]))

s, m = build_src(11, "Gnome Mage — Wand-Oriented & Staff-Imbue Tempo Controller (Tilly Quillspark)", "mage_builds.md", "## Gnome Concept B (L89-L152)")
C(id="H1-MAG-002", name="Wand + Staff-Imbue Five-Second-Rule Tempo Controller", race="Gnome", cls="Mage", talent_split="21/0/30",
  essential_talents=["Wand Specialization", "Arcane Concentration", "Arcane Shielding", "Presence of Mind", "Ice Lance", "Fingers of Frost", "Shatter", "Cold Snap"],
  defining_interaction="Minimal chill/damage casts trigger Scroll of Imbue Quickening (wand speed) and Striking on a staff, then wand Shoot fills five-second-rule gaps so mana regenerates without drinking.",
  combat_loop="Frostbolt/Frostfire Bolt to apply chill and proc Quickening -> Ice Lance on Fingers of Frost -> wand Shoot during regen gaps -> Presence of Mind + Eureka! for burst.",
  resource_engine="Five-second-rule regen during wanding + Clearcasting + Tailoring Spirit banner camp.",
  primary_objective="Zero-drink solo/PvP control.", racial_contribution="Expansive Mind, Eureka!, Escape Artist.",
  profession_contribution=[{"profession": "Tailoring", "role": "Cloth Scavenging, embroidery, Faction Banner (+Spirit) camp"}, {"profession": "Enchanting", "role": "Self-crafted wands, ring enchants, disenchanting"}],
  equipment_dependencies="2H staff with Striking/Quickening imbue + highest-DPS wand.",
  source_file=s,
  merged_sources=m + [ms(FRAG, f"### Cycle 1B; {R1B}/candidates/0/0/idea/2", PM_1BCD), ms(FRAG, f"### Cycle 1B; {R1B}/candidates/0/1/idea/2", PM_1BCD), ms(FRAG, "## 3; ext-14/idea/1 (mage_builds-14)", PM_SPEC)],
  generating_provider_model="unknown",
  known_limitations=["Whether Wand Specialization/Shoot benefits from Eureka! [Unknown]; Arcane row placements [Unknown]."],
  duplication_note="Cycle 1B 'Arcane-Frost Wand-Weave Controller' and 'Eureka Wand-Tempo Attritionist' plus ext-14 'Pure-Wand Quickening Tempo Pacifist' are the same wand five-second-rule engine; merged.",
  related=["H1-MAG-005", "H1-MAG-012"],
  mechanical_fingerprint=fp(["wand-five-second-rule", "staff-imbue-wand-haste", "zero-drink-regen"], "mana", "ranged-controller", ["Wand Specialization", "Presence of Mind", "Fingers of Frost"], ["solo-pve", "world-pvp"]))

s, m = build_src(12, "Gnome Mage — Magical-Technological Gadgeteer & Mana-Shield Tanky Duelist (Zizzbang Fizzbolt)", "mage_builds.md", "## Gnome Concept C (L153-L215)")
C(id="H1-MAG-003", name="Mana-Shield Gadgeteer Fire Duelist", race="Gnome", cls="Mage", talent_split="18/33/0",
  essential_talents=["Arcane Shielding", "Master of Elements", "Heating Up", "Blast Wave", "Impact", "Improved Fire Blast", "Ignite", "Combustion"],
  defining_interaction="Arcane Shielding (-33% Mana Shield drain) converts the Expansive Mind mana pool into effective HP while Master of Elements crit refunds and Eureka! keep offense funded; Imbue Spark makes melee hits reset Fire Blast.",
  combat_loop="Mage Armor -> Scorch/Frostfire Bolt -> Fire Blast + grenade -> Mana Shield + Blast Wave when melee closes -> Eureka! -> Heating Up Pyroblast + Combustion.",
  resource_engine="Master of Elements refunds, Clearcasting, Eureka! discount, mana gems/potions.",
  primary_objective="Tanky caster duelist vs melee.", racial_contribution="Expansive Mind (mana-as-HP), Eureka!, Escape Artist, Engineering Specialization.",
  profession_contribution=[{"profession": "Engineering", "role": "Grenades, reflectors, nets, target dummies, repair/reagent bots"}, {"profession": "Mining", "role": "Ore pipeline, crates"}],
  equipment_dependencies="Sword with Scroll of Imbue Spark, or flame/precision-imbued staff; stamina/intellect gear.",
  source_file=s, merged_sources=m + [ms(FRAG, f"### Cycle 1B; {R1B}/candidates/0/0/idea/3", PM_1BCD)], generating_provider_model="unknown",
  known_limitations=[HDR.format(h="18/33/0", hp="Engineering + Blacksmithing", b="18/33/0", bp="Engineering + Mining"),
                     "Master of Elements row and Mana Shield vs Forever coefficients [Unknown]."],
  related=["H1-MAG-001", "H1-MAG-008"],
  mechanical_fingerprint=fp(["mana-shield-effective-hp", "crit-mana-refund", "melee-hit-fireblast-reset", "gadget-cc"], "mana", "caster-duelist", ["Arcane Shielding", "Master of Elements", "Blast Wave"], ["world-pvp", "battlegrounds"]))

s, m = build_src(13, "Gnome Mage — Tri-School Frostfire Architect & Saddled Scroll-Hunter (Nimbledot Gearwise)", "mage_builds.md", "## Gnome Concept D (L216-L274)")
C(id="H1-MAG-004", name="Tri-School Frostfire Crit Architect", race="Gnome", cls="Mage", talent_split="16/19/16",
  essential_talents=["Wand Specialization", "Arcane Concentration", "Arcane Shielding", "Heating Up", "Ignite", "Master of Elements", "Critical Mass", "Ice Lance", "Fingers of Frost", "Shatter"],
  defining_interaction="Frostfire Bolt counts as both Frost and Fire, so one cast fishes Fingers of Frost/Frostbite and Ignite/Master of Elements/Heating Up procs simultaneously.",
  combat_loop="Familiar + Precision imbue -> Frostfire Bolt -> Ice Lance on Fingers of Frost -> Pyroblast at 2-3 Heating Up stacks under Eureka!.",
  resource_engine="Clearcasting + Master of Elements refunds + Expansive Mind + Eureka! + Familiar intellect.",
  primary_objective="Open-world scroll hunting and tri-school PvP control.", racial_contribution="Eureka!, Expansive Mind, Escape Artist.",
  profession_contribution=[{"profession": "Leatherworking", "role": "Speed saddles, bags, camp tents"}, {"profession": "Skinning", "role": "Critical Strike camp upgrade feeding crit procs"}],
  equipment_dependencies="Staff with Precision/Greater Flame/Greater Frost imbue; crit gear.",
  source_file=s, merged_sources=m + [ms(FRAG, f"### Cycle 1B; {R1B}/candidates/0/1/idea/3", PM_1BCD)], generating_provider_model="unknown",
  known_limitations=[HDR.format(h="16/19/16", hp="Leatherworking + Enchanting", b="16/19/16", bp="Leatherworking + Skinning"),
                     "Fingers of Frost row (15 vs 20 points) [Unknown]; 16/19/16 vs 10/21/20 left open. v2: Fingers of Frost shares proc chance with Frostbite."],
  related=["H1-MAG-005", "H1-MAG-006"],
  mechanical_fingerprint=fp(["dual-school-spell-proc-fishing", "crit-mana-refund", "pyroblast-cast-acceleration"], "mana", "ranged-dps-control", ["Heating Up", "Fingers of Frost", "Master of Elements"], ["exploration", "world-pvp"]))

s, m = build_src(14, "Human Mage — Spirit-Battery Five-Second-Rule Wand & Frostfire Sustainer (Aldous Graythorne)", "mage_builds.md", "## Human Concept E (L279-L340)")
C(id="H1-MAG-005", name="Human-Spirit Wand & Frostfire Sustainer", race="Human", cls="Mage", talent_split="16/21/14",
  essential_talents=["Wand Specialization", "Arcane Concentration", "Arcane Shielding", "Master of Elements", "Heating Up", "Blast Wave", "Ice Lance"],
  defining_interaction="The Human Spirit (+10% Spirit) and Mage Armor regenerate mana during wand-filled five-second-rule gaps, while Will to Survive answers stun openers.",
  combat_loop="Mage Armor + Mixology -> Frostfire Bolt -> Fire Blast/Ice Lance -> wand during regen -> Will to Survive on stun -> Blast Wave/Frost Nova.",
  resource_engine="Spirit regen + Mage Armor + Mixology + Mana Well camp + Master of Elements.",
  primary_objective="Endurance open-world/PvP caster.", racial_contribution="The Human Spirit, Will to Survive, Perception.",
  profession_contribution=[{"profession": "Alchemy", "role": "Mixology, Philosopher's Stone, Mana Well camp"}, {"profession": "Herbalism", "role": "Herbs, Intellect candle"}],
  equipment_dependencies="Spirit/Intellect gear; staff with Quickening/Precision/Striking; fast wand.",
  source_file=s, merged_sources=m, generating_provider_model="unknown",
  known_limitations=[HDR.format(h="16/21/14", hp="Tailoring + Alchemy", b="16/21/14", bp="Alchemy + Herbalism"), "Master of Elements row [Unknown]."],
  related=["H1-MAG-002", "H1-WLK-001"],
  mechanical_fingerprint=fp(["spirit-regen-battery", "wand-five-second-rule", "stun-break-racial"], "mana", "ranged-sustain", ["Arcane Shielding", "Master of Elements", "Blast Wave"], ["solo-pve", "world-pvp"]))

s, m = build_src(15, "Human Mage — Sentinel Archivist & Ambush-Breaker (Corinna Vance)", "mage_builds.md", "## Human Concept F (L341-L400)")
C(id="H1-MAG-006", name="Perception Ambush-Breaker Frost/Fire Archivist", race="Human", cls="Mage", talent_split="0/21/30",
  essential_talents=["Blast Wave", "Impact", "Improved Fire Blast", "Heating Up", "Ice Lance", "Fingers of Frost", "Shatter", "Cold Snap"],
  defining_interaction="Perception unmasks stealthers first; if ambushed, Will to Survive breaks the opener and melee hits on the mage proc Scroll of Imbue Spark Fire Blast resets.",
  combat_loop="Perception at nodes -> open Frostbolt/Frostfire -> if ambushed Will to Survive -> Frost Nova/Blast Wave -> Spark resets -> Ice Lance + Fire Blast + Heating Up Pyroblast.",
  resource_engine="Master of Elements refunds, Minor Evocation scrolls, camp buffs.",
  primary_objective="Anti-ambush caster at contested nodes.", racial_contribution="Perception, Will to Survive.",
  profession_contribution=[{"profession": "Enchanting", "role": "Ring/weapon enchants, Merchant's Favor relics, Stat Shrine camp"}, {"profession": "Herbalism", "role": "Contested herbs, Intellect candle"}],
  equipment_dependencies="1H sword with Imbue Spark (Coldflame -> Narpas); First Aid curatives.",
  source_file=s, merged_sources=m, generating_provider_model="unknown",
  known_limitations=[HDR.format(h="0/21/30", hp="Blacksmithing + Enchanting", b="0/21/30", bp="Enchanting + Herbalism"), "Point caps on Impact/Shatter/Fingers of Frost [Unknown]."],
  related=["H1-ROG-008", "H1-HUN-001", "H1-WAR-004"],
  mechanical_fingerprint=fp(["stealth-detection-preempt", "stun-break-racial", "melee-hit-fireblast-reset", "shatter-combo"], "mana", "anti-ambush-caster", ["Blast Wave", "Ice Lance", "Cold Snap"], ["world-pvp", "battlegrounds"]))

for vid, vnum, nm, di, loop, prof, extra in [
    ("H1-MAG-007", 1, "Comprehension-Failure Decoy Solo Survivor (Tailoring/Leatherworking)",
     "Deliberate Comprehension Failure self-polymorph (or a low-profile dismount) baits ambushers, then Frost Nova sets up Coldflame Saber +98 vs Frozen inside Eureka!.",
     "Bait via Comprehension Failure -> Escape Artist -> Frost Nova -> Coldflame Saber or Frostbolt kite -> Eureka! burst or Liminal Passage reset.",
     [{"profession": "Tailoring", "role": "Cloth Scavenging, cloak embroidery"}, {"profession": "Leatherworking", "role": "Bracer kits, speed saddles for courier escapes"}],
     [ms(FRAG, "## 3; ext-13/idea/1 (mage_builds-13)", PM_SPEC), ms(f"{EXT}/c6_selected_mage_decoy_unit.json", "hdx-85446a380698/ext-13/idea/1", PM_SPEC)]),
    ("H1-MAG-008", 2, "Engineering Gadget-Decoy Wand Battle-Scout",
     "Engineering target dummies/decoys plus Comprehension failure procs split enemy targeting while the mage wand-weaves under Eureka!.",
     "Decoy -> bait kicks onto scroll casts -> wand-weave under Eureka! while kiting with Escape Artist -> Coldflame finisher -> Liminal Passage extract.",
     [{"profession": "Engineering", "role": "Target dummies, decoys"}, {"profession": "Mining or Tailoring", "role": "Materials"}], []),
    ("H1-MAG-009", 3, "Enchanting Ring/Oil Liminal Courier Group Rescuer",
     "Scroll of Liminal Passage group teleport used as a rescue/extraction tool, covered by Frost Nova and Eureka!.",
     "Pre-buff rings/oils -> slip chokepoints -> Frost Nova peel -> channel Liminal Passage under Eureka! to extract party.",
     [{"profession": "Enchanting", "role": "Ring enchants, wizard/mana oils"}, {"profession": "Tailoring or Alchemy", "role": "Disenchant fodder/Scavenging or Mixology/Philosopher's Stone"}], []),
]:
    C(id=vid, concept_tier="descendant_variant", name=nm, race="Gnome", cls="Mage",
      talent_split={1: "32/19 or 16/35 Frost-Arcane (unit 0/1/1)", 2: "not specified", 3: "not specified (Arcane 16-pt + Frost 32-pt milestones)"}[vnum],
      essential_talents=["Frost Nova", "Comprehension (secondary skill)"] + (["Scroll of Liminal Passage"] if vnum != 2 else ["Wand Specialization"]),
      defining_interaction=di, combat_loop=loop, resource_engine="Expansive Mind + Eureka! (-10% cost window).",
      primary_objective={1: "Bait-and-punish world PvP survival", 2: "Scouting contested chokepoints", 3: "Group rescue/extraction"}[vnum],
      racial_contribution="Escape Artist, Eureka!, Expansive Mind" + (", Engineering Specialization" if vnum == 2 else ""),
      profession_contribution=prof, equipment_dependencies="Coldflame Saber (vnum 1/2); Comprehension scrolls.",
      source_file=src(COMP, f"### Cycle 6 ({R6}) — Gnome Mage Polymorph-Failure Decoy Descendant Variants; {R6}/candidates/0/0/idea/{3*vnum-2}..{3*vnum}"),
      merged_sources=[ms(f"{H1}/runs/{R6}/discovery.json", f"candidates/0/1 Variant {vnum} facet units", PM_MED)] + extra,
      generating_provider_model=PM_MED,
      known_limitations=["Polymorph Failure trigger table and Liminal Passage cooldown/range [Unknown] (DREAM_FRAGMENTS open-mechanics item 2).",
                         "Run flagged DISCOVERY_ANCHORING_HIGH; candidate 0/1 duplicates candidate 0/0 variants facet by facet."],
      duplication_note=("Parent external seed ext-13 (decoy + Liminal courier) merged here; its courier element became Variant 3." if vnum == 1 else "Candidate 0/0 and 0/1 restatements merged."),
      related=["H1-MAG-001"] + (["H1-MAG-009"] if vnum == 1 else ["H1-MAG-007"]),
      mechanical_fingerprint=fp({1: ["self-polymorph-bait", "frozen-target-melee-bonus", "eureka-burst-window"],
                                 2: ["decoy-target-split", "wand-five-second-rule", "eureka-burst-window"],
                                 3: ["group-teleport-rescue", "frost-nova-peel"]}[vnum],
                                "mana", {1: "bait-duelist", 2: "scout", 3: "group-utility"}[vnum],
                                {1: ["Frost Nova"], 2: ["Wand Specialization"], 3: ["Frost Nova"]}[vnum],
                                {1: ["world-pvp", "solo-pve"], 2: ["world-pvp", "battlegrounds"], 3: ["dungeons", "group-support"]}[vnum]))

C(id="H1-MAG-010", concept_tier="fragment", name="Wit's Edge Arcane-Explosion Melee Bruiser", race="Gnome", cls="Mage", talent_split="not specified",
  essential_talents=["Arcane Shielding", "Ice Barrier"],
  defining_interaction="Wit's Edge (15% Clearcasting on melee hit) makes physical sword swings fund point-blank Arcane Explosions and Fire Blasts.",
  combat_loop="Weave sword swings between Arcane Explosion and Fire Blast in group skirmishes.",
  resource_engine="Melee-hit Clearcasting.", primary_objective="Melee-range AoE skirmisher.", racial_contribution="not specified",
  profession_contribution=[{"profession": "Blacksmithing", "role": "Belt socket stamina"}], equipment_dependencies="Wit's Edge (Scholomance Witchblade + Scroll of Wit).",
  source_file=src(FRAG, "## 3; ext-15/idea/1 (mage_builds-15)"), merged_sources=[ms(f"{EXT}/mage_builds.md", "# PART 3: EXPERIMENTAL DREAM FRAGMENTS", PM_SPEC)], generating_provider_model=PM_SPEC,
  known_limitations=["Unexpanded IDEA unit."], related=["H1-MAG-001"],
  mechanical_fingerprint=fp(["melee-hit-clearcasting", "pbaoe-melee-weave", "comprehension-imbue-blade"], "mana", "melee-caster-hybrid", ["Arcane Shielding"], ["battlegrounds", "dungeons"]))

C(id="H1-MAG-011", concept_tier="fragment", name="Three-Corners Waylaid Quartermaster & Mixology Scholar", race="Human", cls="Mage", talent_split="not specified",
  essential_talents=[], defining_interaction="Economy-driven support mage: reputation elixirs, Philosopher's Stone, Fish Bowls and 10-slot campfires turn ACA supply runs and camp buffing into the build identity.",
  combat_loop="not specified", resource_engine="not specified", primary_objective="Economy and camp-support role.",
  racial_contribution="Perception, Will to Survive.",
  profession_contribution=[{"profession": "Alchemy", "role": "Reputation-gain elixirs, Philosopher's Stone"}],
  equipment_dependencies="not specified",
  source_file=src(FRAG, "## 3; ext-16/idea/1 (mage_builds-16)"), merged_sources=[ms(f"{EXT}/mage_builds.md", "# PART 3: EXPERIMENTAL DREAM FRAGMENTS", PM_SPEC)], generating_provider_model=PM_SPEC,
  known_limitations=["No talent or combat content; profession/economy-only concept."], related=["H1-WLK-006"],
  mechanical_fingerprint=fp(["reputation-crate-economy", "camp-buff-stacking"], "mana", "economy-support", [], ["economy", "group-support"]))

C(id="H1-MAG-012", concept_tier="fragment", name="Enchanting/Tailoring Burst Skirmisher & Dungeon-Cleave Supplier", race="Gnome", cls="Mage", talent_split="not specified",
  essential_talents=[], defining_interaction="Expansive Mind stacked with ring enchants and wizard oils raises spell-power/mana thresholds; Frost Nova/Blink/Polymorph resets create windows for First Aid curatives.",
  combat_loop="Frost Nova/Blink/Polymorph reset -> First Aid curative -> re-engage; camp intellect buffs between pulls.",
  resource_engine="Expansive Mind + camp mana buffs.", primary_objective="PvP burst skirmish and solo dungeon cleave.",
  racial_contribution="Expansive Mind.",
  profession_contribution=[{"profession": "Enchanting", "role": "Ring enchants, wizard oils"}, {"profession": "Tailoring", "role": "Scavenging, embroidery"}],
  equipment_dependencies="not specified",
  source_file=src(POST, f"## 3. Post-Improvement Replayed Cycle 1D Concepts; {RP2}/candidates/0/1/idea/1-3"), generating_provider_model=PM_MED,
  known_limitations=["Replay of Cycle 1D; light mechanics."], related=["H1-MAG-002"],
  mechanical_fingerprint=fp(["curative-reset-loop", "ring-oil-stat-stacking"], "mana", "ranged-skirmisher", [], ["world-pvp", "dungeons"]))

# ---------------------------------------------------------------- SHAMAN
SH_MW = ("v2 grounding (Mission II) places Maelstrom Weapon at Tier 6 (25 Enhancement points) and limits it to Lightning Bolt cast-time/mana reduction "
         "(20% per stack, max 5); Mission I's 'instant zero-mana Chain Heal' discharge is unsupported there.")
s, m = build_src(16, "Dwarf Shaman — The Voltaic Gearwright (Elemental-Enhancement Systems Engineer)", "hybrid_part1.md", "### Shaman Concept A (L29-L75)")
C(id="H1-SHA-001", name="Elemental-Enhancement Totem-Projection Spell-Blade", race="Dwarf", cls="Shaman", talent_split="21/30/0",
  essential_talents=["Elemental Devastation", "Call of Thunder", "Maelstrom Weapon", "Stormstrike", "Thundering Strikes", "Improved Lightning Shield"],
  defining_interaction="Spell crits feed melee tempo (Elemental Devastation) while dual-imbued fast weapons stack Maelstrom Weapon for instant Lightning Bolts; 5-minute totems are relocated with Totemic Projection and refunded with Totemic Recall.",
  combat_loop="Call of the Elements (4 totems) -> ranged Lightning Bolt/Chain Lightning for a spell crit -> close and Stormstrike + fast swings for Maelstrom -> instant Lightning Bolt -> project Earthbind/Grounding/Tremor -> Totemic Recall.",
  resource_engine="Water Shield, Totemic Recall refunds, Maelstrom discount.",
  primary_objective="Kinetic hybrid spell-melee skirmisher with raid-wide totems.",
  racial_contribution="Stoneform, Artisan's Precision +1% spell and melee hit, Find Treasure, Big Game Hunter.",
  profession_contribution=[{"profession": "Alchemy", "role": "Mixology, Philosopher's Stone, reputation elixirs"}, {"profession": "Engineering", "role": "Tinkers, deployable camp gadgets"}],
  equipment_dependencies="Dual fast 1H weapons with two 60-min imbues stacked with wizard oils/sharpening stones; Windfury Totem overlap.",
  source_file=s, merged_sources=m + [ms(FRAG, f"### Cycle 1C; {R1C}/candidates/0/0/idea/1", PM_1BCD), ms(FRAG, f"### Cycle 1C; {R1C}/candidates/0/1/idea/1", PM_1BCD), ms(FRAG, "## 3; ext-7/idea/1 (hybrid_part2-07)", PM_SPEC)],
  generating_provider_model=PM_SPEC,
  provenance_note="google-antigravity/gemini-4-hydrogen is the recorded origin of the ext-7 IDEA unit for this build; the full 6-section text has no per-build manifest.",
  known_limitations=["Inaccessible talent per v2 grounding: Water Shield is listed as a resource, but v2 places it at Restoration Tier 3 (10 points) and this split has 0 Restoration.",
                     SH_MW, "[CONFLICT] Elemental Devastation row (Elemental vs Enhancement) and effect (melee crit vs attack speed); Maelstrom 2-pt vs 5-pt.",
                     "ext-7 is labeled 'hybrid_part2-07' although this build lives in hybrid_part1.md."],
  duplication_note="Cycle 1C produced the Totemic Projection spell-melee bruiser twice (0/0/1, 0/1/1); merged here (they also seed H1-SHA-002 and H1-SHA-005).",
  related=["H1-SHA-002", "H1-SHA-005", "H2P-SHA-001"],
  mechanical_fingerprint=fp(["spell-crit-to-melee-tempo", "maelstrom-instant-cast", "totem-projection-relocation", "dual-imbue-oil-stacking"], "mana", "melee-caster-hybrid", ["Elemental Devastation", "Maelstrom Weapon", "Stormstrike"], ["world-pvp", "dungeons", "battlegrounds"]))

s, m = build_src(17, "Dwarf Shaman — The Iron-Vein Warder (Rockbiter/Shield 5-Man Off-Tank, NOT formal raid tank)", "hybrid_part1.md", "### Shaman Concept B (L76-L124)")
C(id="H1-SHA-002", name="Rockbiter Shield Off-Tank / Combat Medic", race="Dwarf", cls="Shaman", talent_split="0/32/19",
  essential_talents=["Toughness", "Stormstrike", "Maelstrom Weapon", "Spirit Weapons", "Improved Lightning Shield", "Tidal Focus"],
  defining_interaction="Water Shield turns incoming melee into mana while 1H+shield swings stack Maelstrom Weapon for emergency instant heals without dropping shield armor.",
  combat_loop="60-min Rockbiter + stone, Water Shield -> Earth Shock threat + Stoneform -> fast 1H swings for Maelstrom -> spend on Chain Heal or Lightning Bolt.",
  resource_engine="Water Shield mana-on-hit + Totemic Recall.",
  primary_objective="5-man off-tank / peeler (explicitly not raid tank).",
  racial_contribution="Stoneform -10% physical + cleanse; Artisan's Precision.",
  profession_contribution=[{"profession": "Blacksmithing", "role": "Buckles, sharpening/weight stones"}, {"profession": "Leatherworking", "role": "Armor kits, speed saddles"}],
  equipment_dependencies="Fast 1H mace/axe + high-armor shield.",
  source_file=s, merged_sources=m + [ms(FRAG, "## 3; ext-8/idea/1 (hybrid_part2-08)", PM_SPEC)], generating_provider_model=PM_SPEC,
  known_limitations=[SH_MW + " The Maelstrom Chain Heal discharge is this build's defining heal.", "Earth Shield tier (21 vs 31 Resto) [Unknown]."],
  related=["H1-SHA-001", "H2P-SHA-001", "H1-WAR-002"],
  mechanical_fingerprint=fp(["rockbiter-shield-threat", "mana-on-hit-shield", "maelstrom-instant-cast", "stoneform-physical-dr"], "mana", "off-tank-peeler", ["Toughness", "Maelstrom Weapon", "Tidal Focus"], ["dungeons", "world-pvp"]))

s, m = build_src(18, "Dwarf Shaman — The Crag-Hearth Anchor (Elemental-Restoration Tempo Kiter)", "hybrid_part1.md", "### Shaman Concept C (L125-L171)")
C(id="H1-SHA-003", name="Elemental-Restoration Totem-Projection Tempo Kiter", race="Dwarf", cls="Shaman", talent_split="31/0/20",
  essential_talents=["Call of Thunder", "Lightning Overload", "Lightning Mastery", "Tidal Focus"],
  defining_interaction="Ranged lightning kiting while Totemic Projection flings Earthbind/Stoneclaw/Fire Nova behind the shaman, with Alchemy, First Aid curatives and Stoneform giving mana-free cleanse/recovery.",
  combat_loop="Pre-stage camp buffs -> Flametongue + Wizard Oil, Water Shield -> Lightning Bolt/Chain Lightning for Overload -> project totems behind while strafing -> Frost Shock + Stoneform -> Tidal Focus heals -> Totemic Recall.",
  resource_engine="Tidal Focus, Water Shield, Totemic Recall, Mixology/Philosopher's Stone.",
  primary_objective="Solo/PvP kiting caster with self-healing.", racial_contribution="Stoneform cleanse; Artisan's Precision.",
  profession_contribution=[{"profession": "Herbalism", "role": "Herbs, Intellect candle camp buff"}, {"profession": "Alchemy", "role": "Mixology, Philosopher's Stone"}],
  equipment_dependencies="1H spell mace + shield; Flametongue + Wizard Oil.",
  source_file=s, merged_sources=m, generating_provider_model="unknown",
  known_limitations=["Header/index give primary split 26/0/25 (alt 31/0/20); body uses 31/0/20.", "Lightning Mastery vs Overload point requirements and Earth Shield tier [Unknown]."],
  related=["H1-SHA-001", "H2P-SHA-002"],
  mechanical_fingerprint=fp(["ranged-lightning-kite", "totem-projection-relocation", "curative-reset-loop", "mixology-elixir-sustain"], "mana", "ranged-kiter-healer", ["Lightning Overload", "Call of Thunder", "Tidal Focus"], ["solo-pve", "world-pvp"]))

s, m = build_src(19, "Dwarf Shaman — The Storm-Relay Quartermaster (Restoration-Enhancement Totem & Oil Tactician)", "hybrid_part1.md", "### Shaman Concept D (L172-L217)")
C(id="H1-SHA-004", name="Restoration Frontline Totem-Relay & Oil Tactician", race="Dwarf", cls="Shaman", talent_split="11/9/31",
  essential_talents=["Earth Shield", "Tidal Focus", "Chain Heal talents", "Elemental Devastation", "Thundering Strikes", "Toughness"],
  defining_interaction="Deep Restoration healer projects Grounding/Tremor onto pressured allies 30 yards away while a Flametongue + Wizard Oil weapon and Elemental Devastation give real close-range threat.",
  combat_loop="Call of the Spirits totems -> Earth Shield on self/frontliner -> Flametongue + Wizard Oil, Earth/Flame Shock divers -> project Grounding/Tremor onto allies -> Chain Heal + Totemic Recall.",
  resource_engine="Water/Earth Shield, Tidal Focus, Totemic Recall, Mana Oil.",
  primary_objective="Frontline support healer.", racial_contribution="Stoneform, Artisan's Precision.",
  profession_contribution=[{"profession": "Enchanting", "role": "Ring enchants, wizard/mana oils"}, {"profession": "Mining", "role": "Ore"}],
  equipment_dependencies="Fast spell-power 1H + shield.",
  source_file=s, merged_sources=m, generating_provider_model="unknown",
  known_limitations=[HDR.format(h="11/9/31", hp="Enchanting + Tailoring", b="11/9/31", bp="Enchanting + Mining"), "Elemental Devastation placement decides 11/9 vs 0/20 [Unknown]."],
  related=["H1-SHA-005"],
  mechanical_fingerprint=fp(["totem-projection-ally-defense", "healer-melee-threat-oil", "earth-shield-anchor"], "mana", "frontline-healer", ["Earth Shield", "Tidal Focus", "Elemental Devastation"], ["battlegrounds", "dungeons", "group-support"]))

s, m = build_src(40, "Dwarf Shaman — The Totemic Trap-Lure Quartermaster (Bardin Cranktotem, NOT raid tank)", "cross_pollination_part2.md", "### Build 5 (L113-L167)")
C(id="H1-SHA-005", name="Totemic Trap-Lure Quartermaster", race="Dwarf", cls="Shaman", talent_split="16/19/16",
  essential_talents=["Call of Thunder", "Elemental Devastation", "Thundering Strikes", "Toughness", "Improved Lightning Shield", "Tidal Focus"],
  defining_interaction="Totems hidden behind terrain with Engineering dummies/mines are projected 30 yards onto snared targets, reproducing a Hunter-style remote trap-lure.",
  combat_loop="Call of the Elements/Spirits behind cover -> pre-place dummy/land mine/grenade zone -> Frostbrand/Flametongue + stone/oil -> snare with Frostbrand/Frost Shock/grenade -> project Fire Nova + Earthbind onto target.",
  resource_engine="Water Shield, Totemic Recall, Tidal Focus, 5-min totem longevity.",
  primary_objective="Terrain-control skirmisher and 5-man emergency off-peeler (not raid tank).",
  racial_contribution="Stoneform, Artisan's Precision, Big Game Hunter, Find Treasure.",
  profession_contribution=[{"profession": "Engineering", "role": "Target dummies, land mines, grenades, Net-o-Matic as pseudo-traps"}, {"profession": "Mining", "role": "Ore; Melee AP camp buff"}],
  equipment_dependencies="Fast 1H + shield; lvl 30 Rage of the Storm 2H swap.",
  source_file=s, merged_sources=m + [ms(FRAG, "## 3; ext-5/idea/1 (cross_pollination_part2-05)", PM_SPEC)], generating_provider_model=PM_SPEC,
  known_limitations=["Maelstrom Weapon unreachable at 19 Enhancement (self-acknowledged; v2 grounding confirms the 25-point gate).", "[CONFLICT] Elemental Devastation row; 16-pt milestone node names [Unknown]."],
  related=["H1-SHA-001", "H1-SHA-004", "H1-HUN-001"],
  mechanical_fingerprint=fp(["totem-projection-trap-lure", "gadget-pseudo-trap", "snare-into-totem"], "mana", "terrain-controller", ["Elemental Devastation", "Tidal Focus", "Toughness"], ["world-pvp", "battlegrounds"]))

# ---------------------------------------------------------------- WARRIOR
s, m = build_src(20, "Gnome Warrior — The Crimson Surgeon (Bimbur Quickstitch)", "hybrid_part2.md", "### Warrior Concept 1 (L7-L53)")
C(id="H1-WAR-001", name="Eureka! Rend-to-Overpower Bleed-Weaver", race="Gnome", cls="Warrior", talent_split="31/20/0",
  essential_talents=["Bloodthrill", "Weaponmaster", "Improved Tactical Mastery", "Two-Handed Weapon Specialization", "Spearing Strike", "Boundless Rage", "Lingering Rage", "Flurry", "Slam"],
  defining_interaction="Expansive Mind (+5% max rage) and Lingering/Boundless Rage bank rage that is dumped inside Eureka!'s -10% rage cost/+10% non-periodic damage window while Bloodthrill turns Rend targets into Overpower procs.",
  combat_loop="Charge -> Rend -> main-hand swings proc Bloodthrill Overpower -> Eureka! -> Mortal Strike/Slam/Execute/Victory Rush -> Escape Artist off roots.",
  resource_engine="+100% rage on crits, armor no longer reduces rage from hits, banked rage pool.",
  primary_objective="Burst skirmisher without Engineering.", racial_contribution="Expansive Mind (rage), Eureka!, Escape Artist.",
  profession_contribution=[{"profession": "Alchemy", "role": "Mixology, Philosopher's Stone"}, {"profession": "Herbalism", "role": "Herbs"}],
  equipment_dependencies="Slow 2H (any type via Weaponmaster) + 1H/shield swap.",
  source_file=s, merged_sources=m + [ms(FRAG, "## 3; ext-9/idea/1 (hybrid_part2-09)", PM_SPEC)], generating_provider_model=PM_SPEC,
  known_limitations=["Rows/caps for Boundless/Lingering Rage, Gore Drinker, Raging Blows and Flurry depth [Unknown]."],
  related=["H1-WAR-003", "H1-WAR-004", "H1-ROG-005"],
  mechanical_fingerprint=fp(["eureka-burst-window", "max-resource-pooling", "rend-overpower-proc", "rage-banking"], "rage", "melee-burst", ["Bloodthrill", "Weaponmaster", "Lingering Rage"], ["world-pvp", "battlegrounds"]))

s, m = build_src(21, "Night Elf Warrior — The Dusk-Wall Sentinel (Thaelen Duskguard)", "hybrid_part2.md", "### Warrior Concept 2 (L54-L100)")
C(id="H1-WAR-002", name="Shadowmeld Defensive-Stance Peeler", race="Night Elf", cls="Warrior", talent_split="19/0/32",
  essential_talents=["Defiance", "Improved Tactical Mastery", "Two-Handed Weapon Specialization"],
  defining_interaction="Shadowmeld opener and in-combat Shadowmeld target-drop let a Defensive-Stance warrior break casts or aggro and immediately Intercept/Taunt, while Elune's Light crits double rage.",
  combat_loop="Shadowmeld -> Charge -> Defensive Stance (80% threat + Defiance) -> Thunder Clap in Def Stance -> Elune's Light for crit rage -> combat Shadowmeld -> Intercept/Taunt.",
  resource_engine="+100% rage on crits (Elune's Light window) and unreduced incoming rage.",
  primary_objective="Peeler/vanguard in PvP and 5-man.", racial_contribution="Shadowmeld (opener + combat drop), Elune's Light, Quickness.",
  profession_contribution=[{"profession": "Blacksmithing", "role": "Buckles, repair"}, {"profession": "Leatherworking", "role": "Kits, saddles"}],
  equipment_dependencies="Shield + fast 1H; 2H swap for openers.",
  source_file=s, merged_sources=m + [ms(FRAG, f"### Cycle 1C; {R1C}/candidates/0/0/idea/5", PM_1BCD)], generating_provider_model="unknown",
  known_limitations=["Weaponmaster row (21 vs 25) and Protection capstone [Unknown]."],
  related=["H1-WAR-003"],
  mechanical_fingerprint=fp(["combat-stealth-reset", "crit-window-racial", "stance-dance-peel"], "rage", "peeler-off-tank", ["Defiance", "Improved Tactical Mastery"], ["world-pvp", "dungeons", "battlegrounds"]))

s, m = build_src(36, "Dwarf Warrior — The Stone-Anvil Counter-Juggernaut (Korin Ironfeint)", "cross_pollination_part1.md", "### Build 1 (L33-L85)")
C(id="H1-WAR-003", name="Stoneform Weaponmaster Counter-Juggernaut", race="Dwarf", cls="Warrior", talent_split="26/0/25",
  essential_talents=["Bloodthrill", "Weaponmaster", "Improved Tactical Mastery", "Spearing Strike", "Defiance", "Improved Revenge", "Deflection"],
  defining_interaction="2H Rend->Bloodthrill Overpower pressure swaps (Improved Tactical Mastery) into 1H+shield Defensive Stance with Thunder Clap/Revenge, using Stoneform for burst windows.",
  combat_loop="Charge 2H -> Rend -> Bloodthrill Overpower -> stance-swap to 1H+shield Def Stance -> Thunder Clap, Shield Block -> Revenge -> Stoneform.",
  resource_engine="+100% rage on crits, rage retention across stances.",
  primary_objective="Attrition brawler / 5-man off-tank.", racial_contribution="Stoneform, Artisan's Precision, Big Game Hunter, Find Treasure.",
  profession_contribution=[{"profession": "Leatherworking", "role": "Bracer kits, speed saddles, camp tents"}, {"profession": "Enchanting", "role": "Crusader on both weapons, ring enchants, shrines"}],
  equipment_dependencies="Heavy 2H + fast 1H + shield, Crusader on both.",
  source_file=s, merged_sources=m + [ms(FRAG, "## 3; ext-1/idea/1 (cross_pollination_part2-01)", PM_SPEC), ms(FRAG, f"### Cycle 1D; {R1D}/candidates/0/0/idea/6-10 (Concept 2)", PM_1BCD)],
  generating_provider_model=PM_SPEC,
  known_limitations=["Weaponmaster/Bloodthrill/Spearing Strike rows [Unknown].", "ext-1 is labeled 'cross_pollination_part2-01' although the build is in cross_pollination_part1.md."],
  duplication_note="Cycle 1D Concept 2 (Dwarf Arms/Prot BS+LW armored quartermaster) is cited by this build as its seed; merged.",
  related=["H1-WAR-001", "H1-WAR-002", "H1-ROG-003"],
  mechanical_fingerprint=fp(["rend-overpower-proc", "stance-dance-peel", "stoneform-physical-dr", "dual-weapon-crusader"], "rage", "brawler-off-tank", ["Bloodthrill", "Weaponmaster", "Defiance"], ["world-pvp", "dungeons"]))

s, m = build_src(38, "Human Warrior — The Lantern-Watch Spirit-Tactician (Caelen Wardwright)", "cross_pollination_part2.md", "### Build 3 (L7-L58)")
C(id="H1-WAR-004", name="Human-Spirit Marathon Spell-Breaker", race="Human", cls="Warrior", talent_split="21/30/0",
  essential_talents=["Bloodthrill", "Improved Tactical Mastery", "Boundless Rage", "Lingering Rage", "Flurry", "Slam", "Gore Drinker", "Raging Blows", "Cruelty"],
  defining_interaction="Ruthless +1% crit feeds +100% rage-on-crit and Flurry, while The Human Spirit, Victory Rush, Gore Drinker and Philosopher's Stone remove downtime; Perception/Will to Survive handle ambushes.",
  combat_loop="Elixirs + camp shrine -> Perception -> Charge -> Rend (Bloodthrill) -> crits for rage + Flurry -> Slam + Raging Blows -> 1H+shield swap for Shield Bash.",
  resource_engine="Rage banking (Lingering/Boundless) + crit rage; Spirit-driven out-of-combat recovery.",
  primary_objective="Zero-downtime chain pulling and anti-ambush PvP.", racial_contribution="Ruthless, The Human Spirit, Perception, Will to Survive.",
  profession_contribution=[{"profession": "Alchemy", "role": "Mixology, Philosopher's Stone, protection potions"}, {"profession": "Enchanting", "role": "Crusader/Lifestealing, ring enchants, shrines"}],
  equipment_dependencies="Slow 2H with Crusader/Lifestealing + 1H/shield swap.",
  source_file=s, merged_sources=m + [ms(FRAG, "## 3; ext-3/idea/1 (cross_pollination_part2-03)", PM_SPEC)], generating_provider_model=PM_SPEC,
  known_limitations=["Rows for Weaponmaster/Bloodthrill/Gore Drinker/Raging Blows/Flurry [Unknown]; Will to Survive vs trinket CD [Unknown]."],
  related=["H1-WAR-001", "H1-ROG-022", "H1-WAR-005"],
  mechanical_fingerprint=fp(["crit-rage-generation", "spirit-downtime-elimination", "stealth-detection-preempt", "rend-overpower-proc"], "rage", "melee-sustain", ["Flurry", "Lingering Rage", "Bloodthrill"], ["solo-pve", "world-pvp"]))

C(id="H1-WAR-005", concept_tier="fragment", name="Blacksmithing/Alchemy Self-Sustaining Frontline Bruiser", race="Human", cls="Warrior", talent_split="not specified",
  essential_talents=[], defining_interaction="Mixology elixirs, Philosopher's Stone, belt buckles and field Repair remove durability and recovery downtime; Intimidating Shout/Hamstring gaps used for First Aid curatives.",
  combat_loop="Engage -> Intimidating Shout/Hamstring kiting gap -> First Aid curative -> re-engage with camp buffs.",
  resource_engine="not specified", primary_objective="Attrition open-world PvP.", racial_contribution="not specified",
  profession_contribution=[{"profession": "Blacksmithing", "role": "Belt buckles, field repair"}, {"profession": "Alchemy", "role": "Mixology, Philosopher's Stone"}],
  equipment_dependencies="not specified",
  source_file=src(POST, f"## 3. Post-Improvement Replayed Cycle 1D Concepts; {RP2}/candidates/0/1/idea/4-6"), generating_provider_model=PM_MED,
  known_limitations=["Replay unit; no talent content."], related=["H1-WAR-004"],
  mechanical_fingerprint=fp(["curative-reset-loop", "field-repair-sustain", "mixology-elixir-sustain"], "rage", "melee-sustain", [], ["world-pvp"]))

# ---------------------------------------------------------------- PALADIN
s, m = build_src(22, "Human Paladin — The Spell-Catcher Bastion (Ser Gareth Vance)", "hybrid_part2.md", "### Paladin Concept 1 (L103-L149)")
C(id="H1-PAL-001", name="Shieldsworn Spell-Block Non-Consumed-Seal Bastion", race="Human", cls="Paladin", talent_split="0/35/16",
  essential_talents=["Shieldsworn", "Reckoning", "Righteous Fury"],
  defining_interaction="Shieldsworn lets the shield block spells, restoring mana and stacking Reckoning, while Judgement no longer consumes Seals so Seal procs run continuously; Protection scales with spell power.",
  combat_loop="Permanent Seal of Fury -> Judge for 10-yd taunt/absorb -> Consecration -> Shieldsworn Holy Strike -> spell-block casters for mana + Reckoning -> multi-hit swings.",
  resource_engine="Spell-block mana return + no Seal recast tax + Blessing of Wisdom + oils.",
  primary_objective="Caster-baiting tank-duelist.", racial_contribution="Ruthless, Will to Survive (Cycle 1C seeds cited removed Human weapon skill).",
  profession_contribution=[{"profession": "Blacksmithing", "role": "Buckles"}, {"profession": "Enchanting", "role": "Ring enchants, Wizard Oil"}],
  equipment_dependencies="Fast 1H spell-power weapon + high block-value shield.",
  source_file=s, merged_sources=m + [ms(FRAG, f"### Cycle 1C; {R1C}/candidates/0/0/idea/3", PM_1BCD), ms(FRAG, f"### Cycle 1C; {R1C}/candidates/0/1/idea/5", PM_1BCD), ms(FRAG, "## 3; ext-10/idea/1 (hybrid_part2-10)", PM_SPEC)],
  generating_provider_model=PM_SPEC,
  known_limitations=["Reckoning/Shieldsworn point costs and 16-pt Ret node [Unknown].", "Merged Cycle 1C seeds cited 'Human Sword/Mace weapon skill', removed in WoW Forever (hybrid_part1.md drift audit item 2)."],
  duplication_note="Cycle 1C produced this twice; ext-10 restates it; merged.",
  related=["H1-PAL-002", "H2P-PAL-001"],
  mechanical_fingerprint=fp(["spell-block-mana-return", "non-consumed-seal-uptime", "spellpower-tanking"], "mana", "tank-duelist", ["Shieldsworn", "Reckoning", "Righteous Fury"], ["world-pvp", "battlegrounds", "dungeons"]))

s, m = build_src(23, "Dwarf Paladin — The Runehammer Inquisitor (Thorgar Runehammer)", "hybrid_part2.md", "### Paladin Concept 2 (L150-L196)")
C(id="H1-PAL-002", name="Intellect-Scaled 2H Holy Shock Inquisitor", race="Dwarf", cls="Paladin", talent_split="21/0/30",
  essential_talents=["Holy Shock", "Illumination", "Infusion of Light", "Two-Handed Weapon Specialization", "Vengeance", "Champion of the Light", "Unsealed Wrath", "Repentance"],
  defining_interaction="Champion of the Light converts Intellect to spell power and 2H Weapon Specialization boosts all Holy damage while wielding a 2H, so one stat feeds 10s-CD Holy Shock, Holy Strike, Consecration and Hammer of Wrath.",
  combat_loop="Stack Intellect -> 2H -> Vengeance stacks + Unsealed Wrath seal rotation -> Holy Shock -> Holy Strike + Judgement -> Consecration + Hammer of Wrath.",
  resource_engine="Large Intellect pool + Illumination + Blessing of Wisdom + Philosopher's Stone.",
  primary_objective="Holy-damage 2H striker.", racial_contribution="Stoneform, Artisan's Precision.",
  profession_contribution=[{"profession": "Tailoring", "role": "Cloak embroidery"}, {"profession": "Alchemy", "role": "Mixology, Philosopher's Stone"}],
  equipment_dependencies="Slow 2H with Intellect/spell crit/Strength hybrid stats.",
  source_file=s, merged_sources=m, generating_provider_model="unknown",
  known_limitations=["Champion of the Light cost and Unsealed Wrath mechanics [Unknown]."],
  related=["H1-PAL-001", "H2P-PAL-001", "H1-PRI-003"],
  mechanical_fingerprint=fp(["intellect-to-spellpower", "2h-holy-damage-scaling", "holy-shock-burst"], "mana", "holy-striker", ["Holy Shock", "Champion of the Light", "Two-Handed Weapon Specialization"], ["world-pvp", "solo-pve"]))

C(id="H1-PAL-003", concept_tier="fragment", name="Blacksmithing/Enchanting Small-Group Skirmish Anchor", race="Dwarf", cls="Paladin", talent_split="not specified",
  essential_talents=[], defining_interaction="Buckles and field repair plus ring enchants/oils sustain prolonged engagements; camp buffs and First Aid curatives replace out-of-combat mana spending so mana goes to Blessing/Cleanse.",
  combat_loop="not specified", resource_engine="Mana conserved via curatives and camping.", primary_objective="Small-group world PvP anchor.",
  racial_contribution="not specified",
  profession_contribution=[{"profession": "Blacksmithing", "role": "Buckles, field repair"}, {"profession": "Enchanting", "role": "Ring enchants, weapon oils, disenchanting"}],
  equipment_dependencies="not specified",
  source_file=src(POST, f"## 3. Post-Improvement Replayed Cycle 1D Concepts; {RP2}/candidates/0/0/idea/1-3"), generating_provider_model=PM_MED,
  known_limitations=["Replay unit; no talent content."], related=["H1-PAL-001"],
  mechanical_fingerprint=fp(["field-repair-sustain", "curative-mana-conservation"], "mana", "group-support", [], ["world-pvp", "group-support"]))

# ---------------------------------------------------------------- PRIEST
s, m = build_src(24, "Gnome Priest — The Eureka Saboteur (Mizzet Sparkprayer)", "hybrid_part2.md", "### Priest Concept 1 (L199-L245)")
C(id="H1-PRI-001", name="Eureka! Penance/SW:Death Dual-School Burst Saboteur", race="Gnome", cls="Priest", talent_split="31/0/20",
  essential_talents=["Twin Disciplines", "Power in Light", "Penance", "Shadow Weaving", "Improved Mind Flay", "Early Demise"],
  defining_interaction="Holy Fire primes Power in Light, then Eureka! (-10% cost/+10% non-periodic damage or healing) wraps Penance and instant Shadow Word: Death (Twin Disciplines).",
  combat_loop="Fear Ward + Divine Spirit -> Holy Fire + Devouring Plague -> Eureka! -> Penance + Mind Blast + SW:Death -> Escape Artist + Fade + Mind Flay kite.",
  resource_engine="Expansive Mind + Eureka! + Philosopher's Stone + Mixology.",
  primary_objective="Burst saboteur that can pivot to healing.", racial_contribution="Eureka!, Expansive Mind, Escape Artist (no Arcane Resistance).",
  profession_contribution=[{"profession": "Tailoring", "role": "Caster cloth, scavenging"}, {"profession": "Alchemy", "role": "Mixology, Philosopher's Stone"}],
  equipment_dependencies="Spell-power 1H + off-hand + wand.",
  source_file=s, merged_sources=m + [ms(FRAG, f"### Cycle 1C; {R1C}/candidates/0/0/idea/4", PM_1BCD), ms(FRAG, f"### Cycle 1C; {R1C}/candidates/0/1/idea/4", PM_1BCD), ms(FRAG, "## 3; ext-12/idea/1 (hybrid_part2-12)", PM_SPEC)],
  generating_provider_model=PM_SPEC,
  known_limitations=["Penance tier (21 vs 31) [Unknown].", "Merged Cycle 1C seed 0/0/4 cited Gnome Arcane Resistance, removed in WoW Forever."],
  duplication_note="Cycle 1C produced the Gnome Escape-Artist disruptor twice; ext-12 restates; merged.",
  related=["H1-PRI-003", "H2P-PRI-003"],
  mechanical_fingerprint=fp(["eureka-burst-window", "holy-fire-primer-amp", "instant-cast-amp", "dual-school-burst"], "mana", "caster-burst", ["Power in Light", "Penance", "Twin Disciplines"], ["world-pvp", "battlegrounds"]))

s, m = build_src(25, "Night Elf Priest — The Crescent Litany (Lyraea Moonwhisper)", "hybrid_part2.md", "### Priest Concept 2 (L246-L292)")
C(id="H1-PRI-002", name="Litany Alternating-Heal & Starshards Hybrid Weaver", race="Night Elf", cls="Priest", talent_split="21/30/0",
  essential_talents=["Litany of Light", "Searing Light", "Prayer of Mending", "Binding Heal", "Twin Disciplines", "Power in Light"],
  defining_interaction="Alternating different heals refunds mana via Litany of Light, and when Holy is locked out the Arcane Starshards channel continues pressure under Elune's Light.",
  combat_loop="Elune's Light -> Holy Fire -> Smite/Penance + Holy Nova -> Starshards when kicked -> PoM -> Binding Heal -> Flash Heal -> Heal rotation -> Shadowmeld to break casts/drink.",
  resource_engine="Litany of Light refunds + mana oil + camp candle + Shadowmeld drinking.",
  primary_objective="Healing-capable multi-school skirmisher.", racial_contribution="Elune's Light, Shadowmeld, Quickness, Starshards, Elune's Grace.",
  profession_contribution=[{"profession": "Enchanting", "role": "Mana/wizard oil, enchants"}, {"profession": "Herbalism", "role": "Intellect candle camp"}],
  equipment_dependencies="Crit/spell power mace or staff + wand.",
  source_file=s, merged_sources=m, generating_provider_model="unknown",
  known_limitations=["Penance tier and Litany row [Unknown].", "Uses Litany 5% refund; v2 grounding lists 2 ranks (5%/10%)."],
  related=["H1-PRI-001", "H2P-PRI-001", "H2P-PRI-003"],
  mechanical_fingerprint=fp(["alternating-heal-mana-refund", "lockout-school-swap", "crit-window-racial"], "mana", "hybrid-healer-dps", ["Litany of Light", "Searing Light", "Power in Light"], ["battlegrounds", "dungeons", "world-pvp"]))

s, m = build_src(37, "Dwarf Priest — The Iron-Scripture Inquisitor (Brynna Cinderpsalm)", "cross_pollination_part1.md", "### Build 2 (L86-L134)")
C(id="H1-PRI-003", name="Multi-School Siege Inquisitor", race="Dwarf", cls="Priest", talent_split="21/16/14",
  essential_talents=["Twin Disciplines", "Power in Light", "Penance", "Searing Light", "Divine Fury", "Shadow Affinity"],
  defining_interaction="Triple-vector pressure (Shadow DoTs + SW:Death, Holy Fire->Smite/Penance, point-blank Holy Nova) avoids single-school lockout, with Stoneform solving the priest's inability to remove poisons/bleeds.",
  combat_loop="Buffs -> Devouring Plague + SW:Pain + Holy Fire -> Penance + SW:Death -> Holy Nova + Psychic Scream when melee closes -> wand finish.",
  resource_engine="Divine Spirit + Inner Focus + buckle/embroidery stats + camp upgrades.",
  primary_objective="Melee-tolerant non-healer priest.", racial_contribution="Stoneform cleanse, Artisan's Precision +1% spell hit, Big Game Hunter.",
  profession_contribution=[{"profession": "Tailoring", "role": "Scavenging, embroidery, Faction Banner"}, {"profession": "Blacksmithing", "role": "Belt socket buckle on cloth, Repair All"}],
  equipment_dependencies="1H mace + off-hand + wand; Blacksmithing buckle.",
  source_file=s, merged_sources=m + [ms(FRAG, "## 3; ext-2/idea/1 (cross_pollination_part2-02)", PM_SPEC)], generating_provider_model=PM_SPEC,
  known_limitations=["Penance/Searing Light tiers [Unknown]; whether Twin Disciplines buffs SW:Death [Unknown].", "ext-2 is labeled 'cross_pollination_part2-02' although the build is in cross_pollination_part1.md."],
  related=["H1-PRI-001", "H1-PAL-002"],
  mechanical_fingerprint=fp(["lockout-school-swap", "holy-fire-primer-amp", "stoneform-dot-reversal", "pbaoe-melee-weave"], "mana", "caster-brawler", ["Twin Disciplines", "Power in Light", "Searing Light"], ["world-pvp", "battlegrounds"]))

s, m = build_src(39, "Night Elf Priest — The Eclipse-Veil Starcaller (Saelindra Duskveil)", "cross_pollination_part2.md", "### Build 4 (L59-L112)")
C(id="H1-PRI-004", name="Shadowform Speed-Saddle Burst Ambusher", race="Night Elf", cls="Priest", talent_split="16/0/35",
  essential_talents=["Shadowform", "Shadow Weaving", "Improved Mind Flay", "Early Demise", "Devouring Contagion", "Twin Disciplines"],
  defining_interaction="Skinning Critical Strike camp + Elune's Light crit window stacked onto Mind Blast/SW:Death in Shadowform, with Quickness + speed saddle mounted interception and Starshards as an Arcane opener.",
  combat_loop="Camp crit buff -> mounted intercept (Quickness + saddle) -> Elune's Light -> Shadowmeld -> Starshards or Shadowform -> DP + SW:Pain -> Mind Blast + SW:Death.",
  resource_engine="Reworked Shadowform mana return + Spirit Tap + Divine Spirit.",
  primary_objective="Burst-ambush shadow priest.", racial_contribution="Elune's Light, combat Shadowmeld, Quickness (+2% stacking with mounts), Starshards.",
  profession_contribution=[{"profession": "Leatherworking", "role": "Speed saddles, bags, camp tents"}, {"profession": "Skinning", "role": "Critical Strike camp upgrade"}],
  equipment_dependencies="1H mace/dagger + off-hand + wand.",
  source_file=s, merged_sources=m + [ms(FRAG, "## 3; ext-4/idea/1 (cross_pollination_part2-04)", PM_SPEC)], generating_provider_model=PM_SPEC,
  known_limitations=["Whether Starshards can be channeled in Shadowform [Unknown]; whether periodic ticks crit [Unknown] (v2 grounding says Shadowform DoTs crit at 200%)."],
  related=["H2P-PRI-002", "H1-DRU-002"],
  mechanical_fingerprint=fp(["crit-window-racial", "camp-crit-buff", "mounted-interception", "shadowform-burst"], "mana", "caster-ambusher", ["Shadowform", "Devouring Contagion", "Twin Disciplines"], ["world-pvp"]))

C(id="H1-PRI-005", concept_tier="fragment", name="Stealth-Enabled Cloth-to-Enchant Attrition Caster", race="Night Elf", cls="Priest", talent_split="Discipline or Shadow (points not specified)",
  essential_talents=[], defining_interaction="Shadowmeld camp anchoring plus Tailoring Scavenging -> disenchant -> oils/rings; First Aid curatives preserve mana for dispels and shields.",
  combat_loop="Anchor camps, re-enter Shadowmeld before drinking/repositioning, curatives during silence windows.",
  resource_engine="Curative mana conservation.", primary_objective="Contested-camp attrition caster.", racial_contribution="Shadowmeld.",
  profession_contribution=[{"profession": "Tailoring", "role": "Scavenging, embroidery"}, {"profession": "Enchanting", "role": "Rings, oils from disenchanted cloth surplus"}],
  equipment_dependencies="not specified",
  source_file=src(FRAG, f"### Cycle 1D (wake); {R1D}/candidates/0/0/idea/1-5 (Concept 1)"), generating_provider_model=PM_1BCD,
  known_limitations=["Per-aspect IDEA lines (OBS-18)."], related=["H1-PRI-002", "H1-ROG-019"],
  mechanical_fingerprint=fp(["cloth-scavenging-economy", "curative-mana-conservation", "combat-stealth-reset"], "mana", "attrition-caster", [], ["world-pvp", "economy"]))

C(id="H1-PRI-006", concept_tier="fragment", name="Cloth-Scavenging Attrition Caster (Tailoring/Alchemy)", race="Human", cls="Priest", talent_split="not specified",
  essential_talents=[], defining_interaction="Tailoring Scavenging feeds First Aid curatives, embroidery and crates while Mixology extends defensive/mana elixirs.",
  combat_loop="not specified", resource_engine="Mixology elixirs, camp buffs.", primary_objective="Contested farming and objective staging.",
  racial_contribution="The Human Spirit (unit also cites 'diplomacy', a removed Human racial).",
  profession_contribution=[{"profession": "Tailoring", "role": "Scavenging, embroidery"}, {"profession": "Alchemy", "role": "Mixology"}],
  equipment_dependencies="not specified",
  source_file=src(POST, f"## 3. Post-Improvement Replayed Cycle 1D Concepts; {RP2}/candidates/0/0/idea/7-9"), generating_provider_model=PM_MED,
  known_limitations=["Unit 0/0/idea/8 cites 'Human Spirit/diplomacy synergies'; Diplomacy was removed in WoW Forever (flagged in POST_IMPROVEMENT_DREAMS as drift)."],
  related=["H1-PRI-005", "H1-ROG-019"],
  mechanical_fingerprint=fp(["cloth-scavenging-economy", "mixology-elixir-sustain"], "mana", "attrition-caster", [], ["economy", "world-pvp"]))

# ---------------------------------------------------------------- DRUID
s, m = build_src(26, "Night Elf Druid — The Shifting Eclipse (Vaelis Nightbough)", "hybrid_part2.md", "### Druid Concept 1 (L295-L341)")
C(id="H1-DRU-001", name="In-Form Eclipse + Shifting Power Tri-Hybrid", race="Night Elf", cls="Druid", talent_split="25/26/0",
  essential_talents=["Eclipse", "Insect Swarm", "Starlight Wrath", "Moon and Stars", "Shifting Power", "Lacerate"],
  defining_interaction="Shifting Power converts mana into 40 energy without leaving Cat Form, and potions, racials and weapon procs (Crusader) work in form, so Eclipse casting flows into weapon-DPS-scaled feral without powershifting.",
  combat_loop="In-form Shadowmeld -> Starfire/Wrath + Insect Swarm via Eclipse -> Elune's Light -> Cat Form -> bleeds -> Shifting Power + in-form potions/Thistle Tea -> Bear Lacerate when focused.",
  resource_engine="Mana feeds both Eclipse casts and Cat energy (Shifting Power); Omen of Clarity baseline.",
  primary_objective="Never-stalling hybrid brawler.", racial_contribution="Shadowmeld in form, Elune's Light (spells and claws), Quickness.",
  profession_contribution=[{"profession": "Alchemy", "role": "Mixology, Philosopher's Stone (usable in form)"}, {"profession": "Herbalism", "role": "Herbs, Thistle Tea"}],
  equipment_dependencies="2H staff/mace with Crusader (procs in form).",
  source_file=s, merged_sources=m + [ms(FRAG, f"### Cycle 1C; {R1C}/candidates/0/0/idea/2", PM_1BCD), ms(FRAG, f"### Cycle 1C; {R1C}/candidates/0/1/idea/2", PM_1BCD), ms(FRAG, "## 3; ext-11/idea/1 (hybrid_part2-11)", PM_SPEC)],
  generating_provider_model=PM_SPEC,
  known_limitations=["Rows for Eclipse, Dreamstate and Shifting Power [Unknown]. v2 grounding describes Eclipse as +7/13/20% Wrath crit, not an alternating Arcane/Nature cast mechanic."],
  duplication_note="Cycle 1C produced it twice; ext-11 restates; merged.",
  related=["H1-DRU-002", "H1-DRU-003"],
  mechanical_fingerprint=fp(["mana-to-energy-in-form", "in-form-consumables", "weapon-proc-in-form", "caster-feral-weave"], "mana+energy", "hybrid-brawler", ["Shifting Power", "Eclipse", "Insect Swarm"], ["world-pvp", "battlegrounds"]))

s, m = build_src(27, "Night Elf Druid — The Bloom-Saddle Warden (Sylvanor Mistmane)", "hybrid_part2.md", "### Druid Concept 2 (L342-L388)")
C(id="H1-DRU-002", name="Bloom HoT-Burst Mounted Escort & Proc Bear", race="Night Elf", cls="Druid", talent_split="0/20/31",
  essential_talents=["Bloom", "Wild Growth", "Swiftmend", "Heart of the Wild", "Shifting Power"],
  defining_interaction="Pre-placed HoTs (Rejuvenation, Wild Growth) burst via Bloom when they expire as ambushers open, while Quickness + speed saddle interception and a Crusader 2H bear peel.",
  combat_loop="Ride ahead (saddle + Quickness) -> pre-HoT escorts -> Bloom bursts on expiry -> Swiftmend emergency -> Bear Form with Crusader 2H -> in-form potions + Elune's Light + Shadowmeld.",
  resource_engine="Omen of Clarity, ring enchants, mana/wizard oils, in-form potions.",
  primary_objective="Caravan escort healer/peeler.", racial_contribution="Quickness (+2% stacks with mounts), Elune's Light, Shadowmeld.",
  profession_contribution=[{"profession": "Leatherworking", "role": "Speed saddles, armor kits"}, {"profession": "Enchanting", "role": "Ring enchants, oils, Crusader"}],
  equipment_dependencies="Heavy hybrid 2H with Crusader.",
  source_file=s, merged_sources=m + [ms(FRAG, f"### Cycle 1D (wake); {R1D}/candidates/0/1/idea/1-6 (Concept 1)", PM_1BCD)], generating_provider_model="unknown",
  known_limitations=["Bloom/Heart of the Wild rows and Shifting Power within 20 Feral [Unknown]; oil persistence in form [Unknown]."],
  duplication_note="Cycle 1D Concept 1 (NE Feral/Resto LW+Enchanting mounted Waylaid interceptor) is the seed; merged.",
  related=["H1-DRU-001", "H1-DRU-003", "H1-HUN-005"],
  mechanical_fingerprint=fp(["hot-expiry-burst", "mounted-interception", "weapon-proc-in-form"], "mana", "escort-healer-peeler", ["Bloom", "Wild Growth", "Swiftmend"], ["world-pvp", "group-support"]))

C(id="H1-DRU-003", concept_tier="fragment", name="Alchemy/Leatherworking Mobile Outrider", race="Night Elf", cls="Druid", talent_split="not specified",
  essential_talents=[], defining_interaction="Saddles/kits for speed and burst survivability with Mixology/Philosopher's Stone potions; Shadowmeld hit-and-run windows for curatives and camp buffs.",
  combat_loop="Engage -> disengage via Shadowmeld -> First Aid curative + camp buff -> re-engage.",
  resource_engine="Amplified potions.", primary_objective="Open-world PvP outrider.", racial_contribution="Shadowmeld.",
  profession_contribution=[{"profession": "Alchemy", "role": "Mixology, Philosopher's Stone"}, {"profession": "Leatherworking", "role": "Saddles, armor kits"}],
  equipment_dependencies="not specified",
  source_file=src(POST, f"## 3. Post-Improvement Replayed Cycle 1D Concepts; {RP2}/candidates/0/0/idea/4-6"), generating_provider_model=PM_MED,
  known_limitations=["Replay unit; no talent content."], related=["H1-DRU-002"],
  mechanical_fingerprint=fp(["combat-stealth-reset", "curative-reset-loop", "speed-saddle-engagement-control"], "mana+energy", "outrider", [], ["world-pvp"]))

# ---------------------------------------------------------------- WARLOCK
s, m = build_src(28, "Human Warlock — The Twin-Taboo Librarian (Vespera Blackquill)", "remaining_part1.md", "## Build 1 (L11-L56)")
C(id="H1-WLK-001", name="Bane/Curse Dual-Slot Spirit-Tap Wrack Controller", race="Human", cls="Warlock", talent_split="35/16/0",
  essential_talents=["Wrack", "Siphon Life", "Curse of Exhaustion", "Malevolence", "Shadow Mastery", "Improved Life Tap", "Suppression", "Fel Domination"],
  defining_interaction="Banes and Curses occupy separate slots (one Bane + one utility Curse), Wrack doubles active DoT tick speed, and The Human Spirit amplifies Spirit-scaling Life Tap with trainer Dark Pact draining the pet.",
  combat_loop="Bane (Agony/Doom) + utility Curse (Exhaustion/Elements/Weakness/Recklessness) -> Corruption + Siphon Life -> channel Wrack.",
  resource_engine="Spirit-scaling Life Tap + The Human Spirit + Dark Pact pet battery.",
  primary_objective="Attrition-burst DoT controller.", racial_contribution="The Human Spirit, Ruthless, Will to Survive, Perception.",
  profession_contribution=[{"profession": "Tailoring", "role": "Cloth Scavenging, Spirit/SP embroidery"}, {"profession": "Enchanting", "role": "Ring enchants, oils, disenchant cloth"}],
  equipment_dependencies="High-Spirit staff + shadow wand.",
  source_file=s, merged_sources=m + [ms(FRAG, f"### Cycle 1B; {R1B}/candidates/0/0/idea/4", PM_1BCD), ms(FRAG, f"### Cycle 1B; {R1B}/candidates/0/1/idea/4", PM_1BCD)], generating_provider_model="unknown",
  known_limitations=["Malevolence caps, Affliction 16-pt node and Improved Life Tap stacking [Unknown]."],
  duplication_note="Cycle 1B produced the Spirit-Battery Bane/Curse controller twice; merged.",
  related=["H2P-WLK-002", "H1-WLK-006", "H1-MAG-005"],
  mechanical_fingerprint=fp(["bane-curse-dual-slot", "life-tap-spirit-loop", "dot-tick-acceleration", "pet-mana-battery"], "mana+health", "dot-controller", ["Wrack", "Siphon Life", "Curse of Exhaustion"], ["world-pvp", "solo-pve"]))

s, m = build_src(29, "Human Warlock — The Sanctuary Conjurer (Aldric Vane)", "remaining_part1.md", "## Build 2 (L57-L101)")
C(id="H1-WLK-002", name="Demonic Pact Soul-Link Dual-Buff Summoner", race="Human", cls="Warlock", talent_split="0/35/16",
  essential_talents=["Demonic Pact", "Demonic Sacrifice", "Soul Link", "Demonic Energies", "Decimation", "Unholy Power", "Master Summoner", "Fel Domination", "Bane"],
  defining_interaction="Demonic Pact keeps the Demonic Sacrifice buff after summoning a different demon, so the warlock gets a sacrifice aura plus a Soul-Linked combat pet healed by Demonic Energies spell damage.",
  combat_loop="Sacrifice Imp/Succubus -> Fel Domination Voidwalker/Felhunter (Pact retains buff) -> Bane of Agony + Curse -> Shadow Bolt/Searing Pain (heals pet) -> Soul Link split -> Decimation Soul Fires below 35%.",
  resource_engine="Life Tap shared with pet (Demonic Energies) + Dark Pact + mana potions.",
  primary_objective="Unkillable brawling summoner and ambush logistics.", racial_contribution="Will to Survive, Perception, Ruthless, The Human Spirit.",
  profession_contribution=[{"profession": "Alchemy", "role": "Mixology, Philosopher's Stone, protection potions"}, {"profession": "Herbalism", "role": "Herbs, Intellect candle"}],
  equipment_dependencies="Stamina/SP 1H + off-hand/spellstone + wand.",
  source_file=s, merged_sources=m + [ms(FRAG, f"### Cycle 1B; {R1B}/candidates/0/0/idea/5", PM_1BCD), ms(FRAG, f"### Cycle 1B; {R1B}/candidates/0/1/idea/5", PM_1BCD)], generating_provider_model="unknown",
  known_limitations=["Mission I grounding summarized Demonic Pact as '~30% Shadow/Fire amplification'; v2 grounding calls this inaccurate (the talent retains the Sacrifice buff on a different pet, requires Soul Link). The build body describes the retention mechanic, but its uncertainty note cites the ~30% figure.",
                     "Decimation/Demonic Energies tiers [Unknown]; v2 notes 50% vs 100% Life Tap pet-mana mirror uncertainty."],
  duplication_note="Cycle 1B produced the Soul Link/Demonic Pact summoner twice; merged.",
  related=["H2P-WLK-001", "H1-WLK-004", "H1-WLK-005"],
  mechanical_fingerprint=fp(["sacrifice-buff-plus-pet", "damage-split-to-pet", "spell-damage-heals-pet", "execute-soul-fire"], "mana+health", "pet-bruiser", ["Demonic Pact", "Soul Link", "Demonic Energies", "Decimation"], ["world-pvp", "solo-pve"]))

s, m = build_src(30, "Human Warlock — The Pyre Forgemaster (Corvin Ashveil)", "remaining_part1.md", "## Build 3 (L102-L146)")
C(id="H1-WLK-003", name="Shadow and Flame Cross-School Havoc Duelist", race="Human", cls="Warlock", talent_split="0/16/35",
  essential_talents=["Shadow and Flame", "Bane of Havoc", "Conflagrate", "Incinerate", "Bane", "Ruin", "Fel Domination"],
  defining_interaction="Conflagrate buffs Shadow and Shadowburn buffs Fire (Shadow and Flame), so Immolate->Conflagrate->Shadowburn->Incinerate alternates schools, while Bane of Havoc replicates damage to a second target and leaves the Curse slot free.",
  combat_loop="Bane of Havoc on secondary + Curse of Elements on primary -> Immolate -> Conflagrate -> Shadowburn (shard refund chance) -> Incinerate.",
  resource_engine="Spirit-scaling Life Tap + Dark Pact + Shadowburn shard refunds.",
  primary_objective="Direct-burst duelist.", racial_contribution="Ruthless, Will to Survive, Perception, The Human Spirit.",
  profession_contribution=[{"profession": "Blacksmithing", "role": "Belt socket buckles, Repair All, resistance gear"}, {"profession": "Enchanting", "role": "Ring enchants, Brilliant Wizard Oil"}],
  equipment_dependencies="Spell-crit 1H + off-hand + fire wand.",
  source_file=s, merged_sources=m, generating_provider_model="unknown",
  known_limitations=["Shadow and Flame percentages and Shadowburn row [Unknown]; v2 gives +4% for 20s per school and says Conflagrate no longer requires Shadowburn."],
  related=["H1-WLK-005", "H2P-WLK-001"],
  mechanical_fingerprint=fp(["cross-school-alternation-buff", "secondary-target-replication", "bane-curse-dual-slot"], "mana+health", "caster-burst", ["Shadow and Flame", "Bane of Havoc", "Conflagrate", "Incinerate"], ["world-pvp", "battlegrounds"]))

s, m = build_src(31, "Human Warlock — The Caravan Outrider (Gideon Spur)", "remaining_part1.md", "## Build 4 (L147-L192)")
C(id="H1-WLK-004", name="Mounted Dismount-Snare Pet-Battery Outrider", race="Human", cls="Warlock", talent_split="16/24/11",
  essential_talents=["Curse of Exhaustion", "Demonic Energies", "Soul Link", "Fel Domination", "Unholy Power", "Bane", "Improved Life Tap"],
  defining_interaction="Speed-saddle interception then dismount into Curse of Exhaustion + Bane of Agony (dual slot) so targets cannot escape, trading through Soul Link while Demonic Energies heals the pet.",
  combat_loop="Saddle chase -> dismount -> Exhaustion + Agony + Corruption -> Shadow Bolt/Searing Pain/Drain Life heal pet -> Soul Link trade.",
  resource_engine="Spirit Life Tap fueling warlock and pet via Demonic Energies + Dark Pact.",
  primary_objective="Open-world caravan interception.", racial_contribution="The Human Spirit, Ruthless, Will to Survive, Perception.",
  profession_contribution=[{"profession": "Leatherworking", "role": "Speed saddles, SP/Stamina bracer kits, bags"}, {"profession": "Skinning", "role": "Critical Strike camp upgrade"}],
  equipment_dependencies="Crit/stamina 1H + off-hand + wand; speed saddle.",
  source_file=s, merged_sources=m, generating_provider_model="unknown",
  known_limitations=["Soul Link row and Affliction 16-pt node [Unknown]."],
  related=["H1-WLK-002", "H1-HUN-005"],
  mechanical_fingerprint=fp(["mounted-interception", "bane-curse-dual-slot", "damage-split-to-pet", "spell-damage-heals-pet"], "mana+health", "mounted-skirmisher", ["Curse of Exhaustion", "Soul Link", "Demonic Energies"], ["world-pvp"]))

s, m = build_src(32, "Gnome Warlock — The Eureka Decimator (Fizzwidget Sparkbleed)", "remaining_part1.md", "## Build 5 (L193-L236)")
C(id="H1-WLK-005", name="Eureka! Decimation Non-Periodic Execute Saboteur", race="Gnome", cls="Warlock", talent_split="0/26/25",
  essential_talents=["Decimation", "Soul Link", "Demonic Energies", "Fel Domination", "Bane", "Conflagrate", "Shadowburn", "Bane of Havoc", "Ruin"],
  defining_interaction="Eureka! rewards only non-periodic damage, so it is timed for the sub-35% Decimation window where Soul Fire, Searing Pain and Shadowburn are fast and cheap, with Bane of Havoc copying the burst.",
  combat_loop="Chip to 35-40% with Immolate + Searing Pain/Shadow Bolt + Havoc -> Escape Artist on roots -> Eureka! -> Searing Pain (Decimation) -> rapid Soul Fire, Conflagrate, Shadowburn.",
  resource_engine="Expansive Mind mana buffer + Dark Pact.",
  primary_objective="Execute-window burst skirmisher.", racial_contribution="Eureka!, Expansive Mind, Escape Artist, Engineering Specialization.",
  profession_contribution=[{"profession": "Engineering", "role": "Tinkers, stun grenades, repair bots"}, {"profession": "Tailoring", "role": "Scavenging, embroidery"}],
  equipment_dependencies="Spell-crit 1H + off-hand + wand.",
  source_file=s, merged_sources=m, generating_provider_model="unknown",
  known_limitations=["Decimation/Ruin/Soul Link rows [Unknown]; whether Conflagrate direct hit counts for Eureka! [Unknown]."],
  related=["H1-WLK-003", "H1-WLK-007", "H1-ROG-005"],
  mechanical_fingerprint=fp(["eureka-burst-window", "execute-soul-fire", "secondary-target-replication", "root-break-sticking"], "mana", "caster-execute", ["Decimation", "Bane of Havoc", "Shadowburn"], ["world-pvp", "battlegrounds"]))

C(id="H1-WLK-006", concept_tier="fragment", name="Collaborative-Camp Logistics & Fishing-Fueled Drain Tank", race="Human", cls="Warlock", talent_split="Affliction/Demonology (points not specified)",
  essential_talents=["Wrack", "Demonic Energies"], defining_interaction="Spirit-scaling Life Tap (Human Spirit) plus Fish Bowls and camp logistics sustain endless multi-camp crate farming via drain-tanking.",
  combat_loop="not detailed", resource_engine="Spirit Life Tap + Demonic Energies.", primary_objective="Endless Waylaid Crate farming.",
  racial_contribution="The Human Spirit.",
  profession_contribution=[{"profession": "Alchemy", "role": "Mixology, reputation elixirs"}, {"profession": "Tailoring", "role": "Scavenging, embroidery"}],
  equipment_dependencies="not specified",
  source_file=src(FRAG, "## 3; ext-17/idea/1 (remaining_part2-17)"), merged_sources=[ms(f"{EXT}/remaining_part2.md", "## 4 Experimental Dream Fragments", PM_SPEC)], generating_provider_model=PM_SPEC,
  known_limitations=["Unexpanded IDEA unit."], related=["H1-WLK-001", "H1-MAG-011"],
  mechanical_fingerprint=fp(["life-tap-spirit-loop", "drain-tank-farming", "camp-buff-stacking"], "mana+health", "solo-farmer", ["Wrack", "Demonic Energies"], ["economy", "solo-pve"]))

C(id="H1-WLK-007", concept_tier="fragment", name="Fel-Iron Field Engineer & Soul-Link Decimation Bruiser", race="Gnome", cls="Warlock", talent_split="Demonology/Destruction (points not specified)",
  essential_talents=["Soul Link", "Demonic Pact", "Bane of Havoc", "Decimation"],
  defining_interaction="Eureka!/Expansive Mind/Escape Artist with Soul Link + Demonic Pact and Bane of Havoc, plus Blacksmithing buckles/repair and Engineering repair deployables, as a cloth siege-support caster.",
  combat_loop="not detailed", resource_engine="Expansive Mind + Eureka!.", primary_objective="Siege support caster.",
  racial_contribution="Eureka!, Expansive Mind, Escape Artist, Engineering Specialization.",
  profession_contribution=[{"profession": "Blacksmithing", "role": "Belt buckles, Repair All"}, {"profession": "Engineering", "role": "Tinkers, deployable camp repair"}],
  equipment_dependencies="not specified",
  source_file=src(FRAG, "## 3; ext-18/idea/1 (remaining_part2-18)"), merged_sources=[ms(f"{EXT}/remaining_part2.md", "## 4 Experimental Dream Fragments", PM_SPEC)], generating_provider_model=PM_SPEC,
  known_limitations=["Unexpanded IDEA unit."], related=["H1-WLK-005", "H1-WLK-002"],
  mechanical_fingerprint=fp(["damage-split-to-pet", "sacrifice-buff-plus-pet", "field-repair-sustain", "eureka-burst-window"], "mana", "siege-support", ["Soul Link", "Demonic Pact", "Decimation"], ["battlegrounds", "world-pvp"]))

# ---------------------------------------------------------------- HUNTER
s, m = build_src(33, "Human Hunter — The Counter-Stalker (Garrick Thorne)", "remaining_part2.md", "## Build 6 (L7-L51)")
C(id="H1-HUN-001", name="Perception Survival Deadzone Melee-Trap Fencer", race="Human", cls="Hunter", talent_split="0/16/35",
  essential_talents=["Counterattack", "Strider Kick", "Expose Prey", "Lacerating Strikes", "Entrapment", "Surefooted", "Efficiency", "Lethal Shots"],
  defining_interaction="Strider Kick (+30% speed, 3s) bridges the 5-8 yd deadzone into Raptor Strike + Mongoose Bite, where Lacerating Strikes adds a 21s bleed and Expose Prey resets Mongoose Bite; Perception pre-empts stealth openers.",
  combat_loop="Perception + Flare/Track Hidden -> trap at feet -> Hunter's Mark -> Aimed Shot/Multi-Shot beyond 8 yd -> Strider Kick inward -> Raptor Strike + Mongoose Bite (bleed) -> Expose Prey resets.",
  resource_engine="Human Spirit regen during Feign resets + Efficiency.",
  primary_objective="Anti-stealth melee/trap duelist.", racial_contribution="Perception, Will to Survive, Ruthless, The Human Spirit.",
  profession_contribution=[{"profession": "Blacksmithing", "role": "Sharpening/weight stones, buckles, Repair All"}, {"profession": "Mining", "role": "Melee AP camp upgrade, ore"}],
  equipment_dependencies="Slow 2H polearm/axe + bow/crossbow/gun.",
  source_file=s, merged_sources=m + [ms(FRAG, f"### Cycle 1C; {R1C}/candidates/0/1/idea/3", PM_1BCD)], generating_provider_model="unknown",
  known_limitations=["Expose Prey proc rate and Lacerating Strikes coefficient [Unknown]."],
  related=["H1-HUN-004", "H1-SHA-005", "H1-ROG-008"],
  mechanical_fingerprint=fp(["deadzone-melee-bridge", "mongoose-reset-bleed", "trap-anchor", "stealth-detection-preempt"], "mana", "melee-ranged-hybrid", ["Strider Kick", "Expose Prey", "Lacerating Strikes", "Counterattack"], ["world-pvp", "battlegrounds"]))

s, m = build_src(34, "Dwarf Hunter — The Aerie Packmaster (Bramm Ironfeather)", "remaining_part2.md", "## Build 7 (L52-L97)")
C(id="H1-HUN-002", name="Summon Hawk Multi-Beast Flock Commander", race="Dwarf", cls="Hunter", talent_split="35/16/0",
  essential_talents=["Summon Hawk", "Focused Fire", "Deadly Aspects", "Bestial Wrath", "Unleashed Fury", "Ferocity", "Lethal Shots"],
  defining_interaction="Summon Hawk (16-pt, up to 2 active, shares cooldown with Arcane Shot) adds two hawks beside the primary pet, while the pet inherits 100% hunter crit, so stacking crit (Skinning camp) feeds the swarm.",
  combat_loop="Pet in -> Aimed Shot -> Serpent Sting -> Hawk #1 -> Auto/Multi-Shot under Deadly Aspects -> Hawk #2 on refresh -> Bestial Wrath on peel.",
  resource_engine="Efficiency; Summon Hawk on Arcane Shot's cooldown.",
  primary_objective="Pet-swarm ranged DPS.", racial_contribution="Artisan's Precision, Stoneform, Big Game Hunter.",
  profession_contribution=[{"profession": "Leatherworking", "role": "Mail armor, bracer kits, saddles, ammo bags"}, {"profession": "Skinning", "role": "Critical Strike camp upgrade"}],
  equipment_dependencies="Highest-DPS ranged weapon.",
  source_file=s, merged_sources=m, generating_provider_model="unknown",
  known_limitations=["Whether hawks inherit hunter crit/AP like the primary pet [Unknown]; Big Game Hunter vs Druid forms [Unknown]."],
  related=["H1-HUN-006"],
  mechanical_fingerprint=fp(["multi-pet-swarm", "pet-crit-inheritance", "camp-crit-buff"], "mana", "pet-ranged-dps", ["Summon Hawk", "Bestial Wrath", "Focused Fire"], ["world-pvp", "solo-pve"]))

s, m = build_src(35, "Night Elf Hunter — The Ghost of the Timberline (Lyra Moonbough)", "remaining_part2.md", "## Build 8 (L98-L142)")
C(id="H1-HUN-003", name="Petless 45-Yard Shadowmeld Sniper", race="Night Elf", cls="Hunter", talent_split="0/35/16",
  essential_talents=["Lone Wolf", "Sniper Shot", "Lethal Shots", "Mortal Shots", "Scatter Shot", "Trueshot Aura", "Rapid Killing", "Counterattack"],
  defining_interaction="Lone Wolf (+20% without pet) and Elune's Light open with a 45-yd Sniper Shot, then combat Shadowmeld acts as a second Feign Death to drop target locks and re-open at range.",
  combat_loop="Trap under perch -> Elune's Light + elixir -> Sniper Shot -> Aimed Shot -> Multi/Arcane -> Scatter + trap if charged -> combat Shadowmeld -> drink/bandage -> re-open.",
  resource_engine="Intellect candle camp + Mixology mana potions + Efficiency.",
  primary_objective="Long-range ambush and reset.", racial_contribution="Elune's Light, combat Shadowmeld, Quickness.",
  profession_contribution=[{"profession": "Alchemy", "role": "Mixology, Philosopher's Stone, AP flasks"}, {"profession": "Herbalism", "role": "Contested herbs, Intellect candle"}],
  equipment_dependencies="Slow ranged weapon + agility 2H stat stick.",
  source_file=s, merged_sources=m, generating_provider_model="unknown",
  known_limitations=["Sniper Shot damage scalar; whether combat Shadowmeld clears DoTs/Hunter's Mark [Unknown]."],
  related=["H1-ROG-009", "H1-HUN-005"],
  mechanical_fingerprint=fp(["petless-damage-bonus", "max-range-opener", "combat-stealth-reset", "crit-window-racial"], "mana", "ranged-sniper", ["Lone Wolf", "Sniper Shot", "Counterattack"], ["world-pvp"]))

C(id="H1-HUN-004", concept_tier="fragment", name="Stoneform Dual-Trap Siege-Camp Quartermaster", race="Dwarf", cls="Hunter", talent_split="Survival/Beast Mastery (points not specified)",
  essential_talents=["Lacerating Strikes", "Summon Hawk", "Counterattack"],
  defining_interaction="Survival melee bleeds (Mongoose Bite/Lacerating Strikes) plus Summon Hawk around fortified camp chokepoints, with Blacksmithing field repair and enchanted melee oils for deadzone trades.",
  combat_loop="Trap-weave kiting at chokepoints; Raptor Strike/Wing Clip/Counterattack with oils when opponents close; Stoneform + curatives under poison/bleed.",
  resource_engine="not specified", primary_objective="Forward siege-camp support.", racial_contribution="Stoneform, Big Game Hunter, Artisan's Precision.",
  profession_contribution=[{"profession": "Blacksmithing", "role": "Stones, buckles, Repair All"}, {"profession": "Enchanting", "role": "Ring enchants, melee/stat oils"}],
  equipment_dependencies="not specified",
  source_file=src(FRAG, "## 3; ext-19/idea/1 (remaining_part2-19)"),
  merged_sources=[ms(f"{EXT}/remaining_part2.md", "## 4 Experimental Dream Fragments", PM_SPEC), ms(FRAG, f"### Cycle 1D; {R1D}/candidates/0/1/idea/13-18 (Concept 3)", PM_1BCD)], generating_provider_model=PM_SPEC,
  known_limitations=["Unexpanded."], duplication_note="Cycle 1D Concept 3 (Dwarf Survival/BM BS+Enchanting siege-camp quartermaster) and ext-19 are the same concept; merged.",
  related=["H1-HUN-001", "H1-HUN-002"],
  mechanical_fingerprint=fp(["trap-anchor", "mongoose-reset-bleed", "field-repair-sustain", "multi-pet-swarm"], "mana", "siege-support", ["Lacerating Strikes", "Summon Hawk"], ["world-pvp", "group-support"]))

C(id="H1-HUN-005", concept_tier="fragment", name="Quickness Speed-Saddle Courier & Mid-Combat Shadowmeld Trapper", race="Night Elf", cls="Hunter", talent_split="not specified",
  essential_talents=["Strider Kick", "Lone Wolf"], defining_interaction="Speed saddles stacking with Quickness +2% plus mid-combat Shadowmeld trapping turn crate escort/interception into a high-mobility skirmish loop.",
  combat_loop="not detailed", resource_engine="not specified", primary_objective="Crate escort/interception.",
  racial_contribution="Quickness, Shadowmeld, Elune's Light.",
  profession_contribution=[{"profession": "Leatherworking", "role": "Speed saddles, bracer kits"}, {"profession": "Skinning", "role": "Critical Strike camp aura"}],
  equipment_dependencies="not specified",
  source_file=src(FRAG, "## 3; ext-20/idea/1 (remaining_part2-20)"), merged_sources=[ms(f"{EXT}/remaining_part2.md", "## 4 Experimental Dream Fragments", PM_SPEC)], generating_provider_model=PM_SPEC,
  known_limitations=["Unexpanded."], related=["H1-HUN-003", "H1-DRU-002", "H1-WLK-004"],
  mechanical_fingerprint=fp(["mounted-interception", "combat-stealth-reset", "camp-crit-buff"], "mana", "mounted-skirmisher", ["Strider Kick", "Lone Wolf"], ["world-pvp", "economy"]))

C(id="H1-HUN-006", concept_tier="fragment", name="Leatherworking/Engineering Open-Field Pursuit Controller", race="Dwarf", cls="Hunter", talent_split="not specified",
  essential_talents=[], defining_interaction="Mount saddles and armor kits with non-bomb Engineering tinkers/scopes win open-field pursuit; Feign Death, Freezing Trap and Stoneform create windows for curatives.",
  combat_loop="Pursue -> Feign Death/Freezing Trap -> Stoneform + First Aid curative -> resume.",
  resource_engine="not specified", primary_objective="Open-world terrain control.", racial_contribution="Stoneform.",
  profession_contribution=[{"profession": "Leatherworking", "role": "Saddles, kits"}, {"profession": "Engineering", "role": "Non-bomb tinkers, scopes"}],
  equipment_dependencies="not specified",
  source_file=src(POST, f"## 3. Post-Improvement Replayed Cycle 1D Concepts; {RP2}/candidates/0/1/idea/7-9"), generating_provider_model=PM_MED,
  known_limitations=["Replay unit; no talent content."], related=["H1-HUN-002"],
  mechanical_fingerprint=fp(["speed-saddle-engagement-control", "curative-reset-loop"], "mana", "ranged-pursuit", [], ["world-pvp"]))

# ---------------------------------------------------------------- MISSION II (in progress)
M2SRC = f"{M2}/raw_executions"


def m2(**kw):
    kw["source_mission"] = "hydrogen-mission-ii-in-progress"
    kw["snapshot_timestamp"] = M2_SNAPSHOT
    kw["concept_tier"] = "fragment"
    kw["generating_provider_model"] = PM_M2
    C(**kw)


m2(id="H2P-PAL-001", name="Spellpower-Reckoning Holy/Protection Hybrid", race="Dwarf", cls="Paladin", talent_split="26/25/0",
   essential_talents=["Holy Shock", "Reckoning"], defining_interaction="Holy Shock burst combined with Reckoning extra swings on a fast 1H, scaling Seal of Righteousness and Consecration with spell power.",
   combat_loop="Holy Shock burst + Reckoning swings with Seal of Righteousness and Consecration; Stoneform for bleeds/poisons.",
   resource_engine="not specified", primary_objective="not specified", racial_contribution="Stoneform cleanse.",
   profession_contribution=[{"profession": "Engineering", "role": "Burst gadgets, grenades"}, {"profession": "Enchanting", "role": "Weapon spellpower/fiery procs"}],
   equipment_dependencies="High-spellpower plate/mail + fast 1H.",
   source_file=src(f"{M2SRC}/{M2A}/discovery.json", f"{M2A}/candidates/0/0/idea/1-3"),
   known_limitations=["In-progress snapshot; per-aspect IDEA lines split one concept into 3 clusters."],
   related=["H1-PAL-001", "H1-PAL-002"],
   mechanical_fingerprint=fp(["spellpower-melee-hybrid", "holy-shock-burst", "extra-swing-procs"], "mana", "melee-caster-hybrid", ["Holy Shock", "Reckoning"], ["not-specified"]))

m2(id="H2P-ROG-001", name="Avoidance-Riposte Dungeon Off-Tank / Elite Kiter", race="Night Elf", cls="Rogue", talent_split="0/30/21",
   essential_talents=["Deflection", "Lightning Reflexes", "Riposte", "Ghostly Strike", "Preparation"],
   defining_interaction="Agility + avoidance talents + Quickness chain Evasion windows and Riposte disarms for dungeon off-tanking.",
   combat_loop="Chain Evasion windows (Preparation), Riposte disarms, Ghostly Strike.", resource_engine="not specified",
   primary_objective="Dungeon off-tanking and solo elite kiting.", racial_contribution="Quickness dodge.",
   profession_contribution=[{"profession": "Engineering", "role": "Target dummies, Iron Grenades"}, {"profession": "Alchemy", "role": "Agility/armor elixirs"}],
   equipment_dependencies="not specified",
   source_file=src(f"{M2SRC}/{M2A}/discovery.json", f"{M2A}/candidates/0/0/idea/4-6"),
   known_limitations=["In-progress snapshot.", "Mechanically re-treads H1-ROG-003 (Riposte/Deflection/Ghostly Strike avoidance duelist) with a race swap: historical dedup did not catch it."],
   related=["H1-ROG-003"],
   mechanical_fingerprint=fp(["parry-riposte-disarm", "evasion-cd-compression", "avoidance-stacking"], "energy", "off-tank-peeler", ["Riposte", "Deflection", "Ghostly Strike"], ["dungeons", "solo-pve"]))

m2(id="H2P-WLK-001", name="Dual-Demon Pact Weaver", race="Human", cls="Warlock", talent_split="0/31/20",
   essential_talents=["Demonic Pact", "Demonic Sacrifice", "Conflagrate", "Shadowburn", "Bane of Havoc"],
   defining_interaction="Demonic Sacrifice cycled into a different active pet via Demonic Pact, while alternating Conflagrate and Shadowburn with Bane of Havoc and Life Tap pet-mana feeding.",
   combat_loop="Sacrifice -> summon different demon (Pact) -> Conflagrate/Shadowburn alternation + Havoc -> Life Tap feeds pet.",
   resource_engine="Life Tap pet-mana feeding.", primary_objective="not specified", racial_contribution="not specified (high-Spirit gear implied).",
   profession_contribution=[{"profession": "Enchanting", "role": "not specified"}, {"profession": "Alchemy", "role": "not specified"}],
   equipment_dependencies="High-Spirit staff or 1H sword + off-hand.",
   source_file=src(f"{M2SRC}/{M2B}/discovery.json", f"{M2B}/candidates/0/0/idea/1"),
   known_limitations=["In-progress snapshot.", "Combines H1-WLK-002 (Pact/Sacrifice) with H1-WLK-003 (Conflagrate/Shadowburn/Havoc). New pairing, but no new engine."],
   related=["H1-WLK-002", "H1-WLK-003"],
   mechanical_fingerprint=fp(["sacrifice-buff-plus-pet", "cross-school-alternation-buff", "secondary-target-replication", "pet-mana-battery"], "mana+health", "pet-caster-burst", ["Demonic Pact", "Conflagrate", "Bane of Havoc"], ["not-specified"]))

m2(id="H2P-PRI-001", name="Elune Arcane-Light Battle-Mender", race="Night Elf", cls="Priest", talent_split="31/20/0 (or 26/25/0)",
   essential_talents=["Power in Light", "Penance", "Prayer of Mending", "Litany of Light"],
   defining_interaction="Holy Fire/SW:Pain primes Power in Light Smite/Penance alongside Elune's Light Starshards, while alternating heals refund mana via Litany of Light; combat Shadowmeld resets.",
   combat_loop="Holy Fire or SW:Pain -> Smite/Penance + Starshards under Elune's Light -> PoM/Litany alternation -> Shadowmeld reset.",
   resource_engine="Litany of Light refunds.", primary_objective="not specified", racial_contribution="Elune's Light, Starshards, combat Shadowmeld.",
   profession_contribution=[{"profession": "Enchanting", "role": "not specified"}, {"profession": "Engineering", "role": "not specified"}],
   equipment_dependencies="Spell-crit mace + off-hand.",
   source_file=src(f"{M2SRC}/{M2B}/discovery.json", f"{M2B}/candidates/0/0/idea/2"),
   known_limitations=["In-progress snapshot.", "Near-duplicate of H1-PRI-002 (Litany + Power in Light + Starshards + Shadowmeld)."],
   related=["H1-PRI-002", "H2P-PRI-003"],
   mechanical_fingerprint=fp(["alternating-heal-mana-refund", "holy-fire-primer-amp", "crit-window-racial", "combat-stealth-reset"], "mana", "hybrid-healer-dps", ["Power in Light", "Litany of Light", "Penance"], ["not-specified"]))

m2(id="H2P-SHA-001", name="Stone-Shielded Maelstrom Bruiser", race="Dwarf", cls="Shaman", talent_split="0/31/20",
   essential_talents=["Maelstrom Weapon", "Water Shield", "Elemental Devastation"],
   defining_interaction="5-stack Maelstrom Weapon instant zero-cost Lightning Bolts whose crits proc Water Shield 2% mana and Elemental Devastation melee crit, on a 1H + shield with stacked imbue + oil/stone.",
   combat_loop="Melee to 5 Maelstrom -> instant Lightning Bolt -> crit procs Water Shield + Elemental Devastation; Stoneform and Totemic Projection control.",
   resource_engine="Water Shield 2% mana on spell crit.", primary_objective="not specified", racial_contribution="Stoneform.",
   profession_contribution=[{"profession": "Enchanting", "role": "not specified"}, {"profession": "Blacksmithing", "role": "not specified"}],
   equipment_dependencies="Fast 1H + shield; 60-min imbue + oil/stone.",
   source_file=src(f"{M2SRC}/{M2B}/discovery.json", f"{M2B}/candidates/0/0/idea/3"),
   known_limitations=["In-progress snapshot.", "Elemental Devastation placement conflict carries over from Mission I; with 0 Elemental it depends on Enhancement placement.", "Re-treads H1-SHA-002/H1-SHA-001 engines."],
   related=["H1-SHA-002", "H1-SHA-001"],
   mechanical_fingerprint=fp(["maelstrom-instant-cast", "spell-crit-mana-shield", "spell-crit-to-melee-tempo", "rockbiter-shield-threat"], "mana", "melee-caster-hybrid", ["Maelstrom Weapon", "Water Shield", "Elemental Devastation"], ["not-specified"]))

m2(id="H2P-WLK-002", name="Affliction/Destruction Bane-Wrack Cross-Burn Siphoner", race="Human", cls="Warlock", talent_split="35/0/16",
   essential_talents=["Soul Siphon", "Wrack", "Shadowburn", "Siphon Life"],
   defining_interaction="Utility Curse plus Bane of Agony/Corruption/Siphon Life in separate slots scale Soul Siphon (up to +36%) Drain Life and Wrack, with Shadowburn granting +4% Fire for 20s.",
   combat_loop="Curse + Bane of Agony + Corruption + Siphon Life -> Shadowburn -> Soul Siphon-boosted Drain Life -> Wrack.",
   resource_engine="Human Spirit + Ruthless sustaining Life Tap; +25% drink/food recovery.", primary_objective="not specified",
   racial_contribution="The Human Spirit, Ruthless.",
   profession_contribution=[{"profession": "Enchanting", "role": "Weapon oil"}, {"profession": "Tailoring", "role": "not specified"}],
   equipment_dependencies="High-stamina staff or dagger + off-hand.",
   source_file=src(f"{M2SRC}/{M2B}/discovery.json", f"{M2B}/candidates/0/2/idea/1"),
   known_limitations=["In-progress snapshot.", "Near-duplicate of H1-WLK-001 (same race, Bane/Curse + Wrack + Spirit Life Tap, same Tailoring + Enchanting pair); Soul Siphon scaling is the only new element."],
   related=["H1-WLK-001"],
   mechanical_fingerprint=fp(["bane-curse-dual-slot", "dot-count-drain-scaling", "dot-tick-acceleration", "life-tap-spirit-loop"], "mana+health", "dot-controller", ["Wrack", "Soul Siphon", "Siphon Life"], ["not-specified"]))

m2(id="H2P-PRI-002", name="Shadow/Discipline Combat-Meld Dark-Inspiration DoT-Crit Engine", race="Night Elf", cls="Priest", talent_split="20/0/31",
   essential_talents=["Shadowform", "Dark Inspiration", "Twin Disciplines", "Soul Warding"],
   defining_interaction="Shadowform's 200% crits including DoTs under Elune's Light, with Dark Inspiration giving the party +15% Spirit on Mind Blast/full Mind Flay, and combat Shadowmeld aggro drop.",
   combat_loop="Shadowmeld -> Elune's Light -> SW:Pain + Devouring Plague + Starshards -> Mind Blast/Mind Flay (Dark Inspiration) -> Quickness + combat Shadowmeld reset with buffed potions.",
   resource_engine="Shadowform -50% Shadow mana cost; +25% potions/drinks.", primary_objective="not specified",
   racial_contribution="Elune's Light, Quickness, combat Shadowmeld, Starshards.",
   profession_contribution=[{"profession": "Alchemy", "role": "not specified"}, {"profession": "Enchanting", "role": "not specified"}],
   equipment_dependencies="Spell-power staff + wand.",
   source_file=src(f"{M2SRC}/{M2B}/discovery.json", f"{M2B}/candidates/0/2/idea/2"),
   known_limitations=["In-progress snapshot.", "Overlaps H1-PRI-004 (NE Shadowform + Elune's Light crit + Shadowmeld); Dark Inspiration party Spirit is the new element."],
   related=["H1-PRI-004"],
   mechanical_fingerprint=fp(["shadowform-burst", "dot-crit-window", "crit-window-racial", "party-spirit-aura", "combat-stealth-reset"], "mana", "caster-dps", ["Shadowform", "Dark Inspiration", "Twin Disciplines"], ["not-specified"]))

m2(id="H2P-SHA-002", name="Elemental/Restoration Water-Shield Crit-Battery Totem-Kiter", race="Dwarf", cls="Shaman", talent_split="31/0/20",
   essential_talents=["Water Shield", "Elemental Devastation", "Elemental capstone (unnamed)"],
   defining_interaction="Spell crits trigger Water Shield's 2% max-mana refund (a crit battery) while kiting at range and relocating totems 30 yd with Totemic Projection to deny LoS/range.",
   combat_loop="Call of the Elements -> range kite critting spells (Water Shield refunds, Elemental Devastation) -> Totemic Projection reposition -> Stoneform when rushed.",
   resource_engine="Water Shield 2% mana per spell crit.", primary_objective="World PvP and battlegrounds.", racial_contribution="Stoneform.",
   profession_contribution=[{"profession": "Blacksmithing", "role": "Belt buckle socket"}, {"profession": "Enchanting", "role": "Ring enchants, Wizard Oil"}],
   equipment_dependencies="1H spell dagger + shield; imbue + Wizard Oil.",
   source_file=src(f"{M2SRC}/{M2B}/discovery.json", f"{M2B}/candidates/0/2/idea/3"),
   known_limitations=["In-progress snapshot.", "Near-duplicate of H1-SHA-003 (same 31/0/20 Ele/Resto totem-projection kiter); the Water Shield spell-crit battery is the new element."],
   related=["H1-SHA-003"],
   mechanical_fingerprint=fp(["spell-crit-mana-shield", "ranged-lightning-kite", "totem-projection-relocation"], "mana", "ranged-kiter", ["Water Shield", "Elemental Devastation"], ["world-pvp", "battlegrounds"]))

m2(id="H2P-PRI-003", name="Discipline/Holy Eureka-Litany Alternating Burst Engine", race="Gnome", cls="Priest", talent_split="31/20/0",
   essential_talents=["Power in Light", "Penance", "Divine Aegis", "Litany of Light", "Prayer of Mending"],
   defining_interaction="Eureka! (-10% cost/+10% non-periodic damage and healing) with Expansive Mind, alternating Penance -> PoM -> Flash Heal/Smite to refund 10% base mana via Litany of Light.",
   combat_loop="Holy Fire/SW:Pain for Power in Light -> Eureka! -> Penance -> PoM -> Flash Heal/Smite alternation.",
   resource_engine="Litany of Light refunds + Eureka! discount + Expansive Mind.", primary_objective="not specified",
   racial_contribution="Eureka!, Expansive Mind.",
   profession_contribution=[{"profession": "Engineering", "role": "Gadgets"}, {"profession": "Enchanting", "role": "Oil"}],
   equipment_dependencies="1H spell mace + off-hand with oil.",
   source_file=src(f"{M2SRC}/{M2B}/discovery.json", f"{M2B}/candidates/0/2/idea/4"),
   known_limitations=["In-progress snapshot.", "Fuses H1-PRI-001 (Gnome Eureka! Penance) and H1-PRI-002 (Litany alternation)."],
   related=["H1-PRI-001", "H1-PRI-002", "H2P-PRI-001"],
   mechanical_fingerprint=fp(["eureka-burst-window", "alternating-heal-mana-refund", "holy-fire-primer-amp"], "mana", "hybrid-healer-dps", ["Power in Light", "Litany of Light", "Penance"], ["not-specified"]))

# ---------------------------------------------------------------- explored engines
explored = {
    "Rogue": [
        "Off-hand Shank energy refunds have been used as an energy battery and as the trigger for a short poison-amplification window, sometimes with combo-point riders and cooldown reduction from Combat. Poison and sharpening-stone stacking with extended bleeds, and burst stored then detonated in a 6s damage window, are both well covered.",
        "Avoidance-to-offense loops (parry into disarm counterstrike, dodge into bonus combo point, shortened evasion) are covered repeatedly, including as a non-tank dungeon peeler, and Mission II re-proposed this engine.",
        "Gnome resource pooling (larger max energy dumped inside the 8s cost/damage racial window), doubled-regen cleave bursts with mixed weapon-type procs, and root-break sticking or kiting with CC chains and gadgets are explored. Stealth-economy angles (chest/node denial, pickpocket plus cloth scavenging, curative resets) exist only as fragments.",
        "Racial stealth plays (crit-window ambush with in-combat stealth reset, stealth detection plus stun-break anti-infiltration) are covered. Thrown-weapon kiting, armor-shred debuff support and interrupt lockdown exist only as one-line fragments.",
    ],
    "Mage": [
        "Comprehension weapon imbues are the dominant engine: imbued blades bonus-damaging frozen targets for melee-range spellblade play, melee-hit Fire Blast resets, and staff imbues that speed up wands so five-second-rule regen fills mana without drinking.",
        "Mana-as-health via a cheapened Mana Shield on a larger mana pool, crit-refund fire burst and dual-school Frostfire proc fishing are covered. Self-polymorph baiting, decoy target splitting and group-teleport rescue appear only as descendant variants.",
        "Arcane Blast intellect stacking, deep Arcane capstones, AoE-centric play and Clearcasting on melee hit exist at most as fragments; mages built around Spirit regen and anti-ambush racials are covered once each.",
    ],
    "Shaman": [
        "Every Shaman concept relocates 5-minute totems with Projection and refunds them with Recall. Spell crits feeding melee tempo, Maelstrom-stack instant casts, and two 60-minute imbues stacked with oils or stones are the recurring hybrid core.",
        "Shield-and-1H Rockbiter off-peeling with mana-on-hit and instant emergency heals, ranged lightning kiting with totems flung behind, a deep-Restoration frontline healer projecting defensive totems onto allies, and totem-plus-gadget remote trap-lures are all covered. Mission II re-proposed the shield bruiser and the Elemental/Restoration kiter.",
        "Water Shield's mana-on-spell-crit battery appears only in Mission II. Pure Restoration, Riptide and 2H Enhancement are not explored (deliberately, as conventional).",
    ],
    "Warrior": [
        "Rend-to-Overpower proc pressure with flexible weapon-type mastery and stance swapping is shared by most Warrior concepts, paired with Defensive Stance threat, Thunder Clap and shield peeling or with Fury rage banking and Flurry.",
        "Burst windows pairing a larger rage pool with the gnome cost/damage racial, crit-rage generation from crit racials (temporary crit window or +1% crit), and in-combat stealth drop for peel or aggro resets are covered. Downtime elimination through Spirit, self-heals and potion amplification is covered once.",
        "Iron Will stun reduction, Gore Drinker or Raging Blows as a core engine, and a profession-defined (non-sustain) warrior remain thin.",
    ],
    "Paladin": [
        "Explored engines: spell blocking with a shield that returns mana and charges counterstrikes, continuous Seal uptime because Judgement no longer consumes Seals, and spell-power tanking.",
        "Intellect converted to spell power on a two-hander, with all Holy damage amplified while wielding a 2H, feeding a short-cooldown Holy Shock striker. Mission II adds a Holy/Protection hybrid with Reckoning extra swings.",
        "Judgement of Command melee-proc triggers, single-target blessing interactions, Exorcism crit scaling and Gnome or Night Elf alternatives (not legal races) are unexplored.",
    ],
    "Priest": [
        "Holy Fire priming a Smite/Penance damage amplifier, instant-cast amplification of Shadow Word: Death, and gnome cost/damage windows around Penance are covered more than once, including a three-school anti-lockout caster.",
        "Litany-style mana refunds from alternating heals combined with an Arcane racial channel when Holy is locked out is covered, and Mission II re-proposed it twice. Shadowform crit-window ambushes with mounted interception and in-combat stealth resets are covered.",
        "Party Spirit auras from Shadow channels, shield/aegis absorption engines, mana-burn attrition and profession-economy priests exist only as fragments or in Mission II.",
    ],
    "Druid": [
        "Explored engines: converting mana to energy without leaving form, consumables and weapon procs working while shifted, and caster-to-feral weaving without powershifting.",
        "HoTs that burst on expiry, pre-placed on escorts with mounted interception speed stacking, combined with a proc-weapon bear for peels; a mounted alchemy outrider exists as a fragment.",
        "Root-spreading control, Innervate-return loops, fear-immunity berserk play and pure Balance or Bear engines are unexplored.",
    ],
    "Warlock": [
        "Separate Bane and Curse slots, so a damage Bane coexists with a utility Curse, are used in most Warlock concepts, often with channeled DoT-tick acceleration and Spirit-scaled Life Tap draining a pet battery. Mission II re-proposed this nearly verbatim.",
        "Retaining a sacrifice buff while a different combat pet is active, damage splitting to the pet, spell damage healing the pet, and execute-range fast shard nukes are covered. So is cross-school alternation, where each school buffs the other, with damage replicated onto a secondary target.",
        "Gnome non-periodic execute bursts and mounted dismount-snare interception are covered once each. DoT-count drain scaling appears only in Mission II, and drain-tank camp farming only as a fragment.",
    ],
    "Hunter": [
        "Survival deadzone melee is covered: a speed burst bridging the minimum-range gap into a bleed-applying strike with proc resets, anchored by traps and stealth detection.",
        "Multi-pet swarms (extra summoned birds alongside a primary pet that inherits full hunter crit) and petless max-range sniping with in-combat stealth as a second feign are covered.",
        "Trap-camp siege support, mounted courier interception and saddle/gadget pursuit exist only as fragments. Marksmanship without Lone Wolf, Beast Mastery melee-weave and pet-type-specific engines are unexplored.",
    ],
}

# ---------------------------------------------------------------- write
artifact_presence = {}
for n in ["WOW_FOREVER_HOWLDREAM_BEYOND_THE_META.md", "WOW_FOREVER_HIDDEN_GEMS.md", "WOW_FOREVER_BUILD_COMPARISON.md",
          "wow_forever_builds.json", "wow_forever_discovery_catalog.json"]:
    artifact_presence[n] = {"exists": False, "paths": [],
                            "searched": ["/run/host/run/media/system/tallgeese/dev/howldream", "/run/host/run/media/system/tallgeese/dev/howldream-claude"],
                            "checked_at": GENERATED}

sources = [
    {"mission": "hydrogen-mission-i", "path": H1, "note": f"Byte-identical (148 files, sha256) to {H1_ORIG}; compendium links point at the original path."},
    {"mission": "hydrogen-mission-i", "path": COMP, "role": "40 full builds + Cycle 5/6 descendant summaries"},
    {"mission": "hydrogen-mission-i", "path": f"{H1}/WOW_FOREVER_BUILD_INDEX.md", "role": "index (header split/profession columns disagree with bodies)"},
    {"mission": "hydrogen-mission-i", "path": FRAG, "role": "native Cycle 1A-1D IDEA units, 24 external IDEA units, transfer map"},
    {"mission": "hydrogen-mission-i", "path": POST, "role": "post-improvement native runs"},
    {"mission": "hydrogen-mission-i", "path": f"{EXT}/*.md", "role": "specialist source texts for BUILD-01..40 and IDEA fragments"},
    {"mission": "hydrogen-mission-i", "path": f"{H1}/runs/*/manifest.json, discovery.json", "role": "provider/model and unit text"},
    {"mission": "hydrogen-mission-i", "path": f"{H1}/post_improvement_runs/*", "role": "post-fix runs"},
    {"mission": "hydrogen-mission-i", "path": f"{H1}/HOWLDREAM_WOW_FOREVER_DOGFOOD.md", "role": "attribution boundary"},
    {"mission": "hydrogen-mission-i", "path": f"{H1}/OBSERVATION_LOG.md", "role": "engine defects (OBS-01..22)"},
    {"mission": "hydrogen-mission-ii-in-progress", "path": M2, "snapshot_timestamp": M2_SNAPSHOT,
     "files_seen": ["WOW_FOREVER_MECHANICS_GROUNDING_V2.md", "wow_forever_mechanics_v2_evidence.json", f"raw_executions/{M2A}/*", f"raw_executions/{M2B}/*"],
     "note": "Untracked, being written by another agent; read only. Run 033318 is PARTIAL (candidate 0/1 RATE_LIMIT, BUDGET_EXHAUSTED)."},
]

catalog = {"schema": "howldream.wow.historical_catalog/v1", "generated": GENERATED, "sources": sources,
           "artifact_presence": artifact_presence, "concepts": concepts, "explored_engines": explored}

ids = [c["id"] for c in concepts]
assert len(ids) == len(set(ids)), "duplicate ids"
idset = set(ids)
for c in concepts:
    for r in c["related"]:
        assert r in idset, (c["id"], r)
    c["class"] = c.pop("cls")

# reorder keys for readability
ORDER = ["id", "name", "race", "class", "concept_tier", "talent_split", "essential_talents", "defining_interaction", "combat_loop",
         "resource_engine", "primary_objective", "racial_contribution", "profession_contribution", "equipment_dependencies",
         "source_mission", "snapshot_timestamp", "source_file", "merged_sources", "generating_provider_model", "provenance_note",
         "known_limitations", "duplication_note", "related", "mechanical_fingerprint"]
catalog["concepts"] = [{k: c[k] for k in ORDER if k in c} for c in concepts]

with open(f"{OUT}/historical_catalog.json", "w") as f:
    json.dump(catalog, f, indent=2, ensure_ascii=False)
    f.write("\n")

# ---------------------------------------------------------------- markdown
cs = catalog["concepts"]
h1 = [c for c in cs if c["source_mission"] == "hydrogen-mission-i"]
h2 = [c for c in cs if c["source_mission"] != "hydrogen-mission-i"]
CLASSES = ["Warrior", "Paladin", "Hunter", "Rogue", "Priest", "Shaman", "Mage", "Warlock", "Druid"]
RACES = ["Human", "Dwarf", "Gnome", "Night Elf"]


def matrix(rows):
    out = ["| Class | " + " | ".join(RACES) + " | Total |", "| --- | " + " | ".join(["---:"] * (len(RACES) + 1)) + " |"]
    for cl in CLASSES:
        cnt = [sum(1 for c in rows if c["class"] == cl and c["race"] == r) for r in RACES]
        out.append(f"| {cl} | " + " | ".join(str(x) for x in cnt) + f" | {sum(cnt)} |")
    tot = [sum(1 for c in rows if c["race"] == r) for r in RACES]
    out.append("| **Total** | " + " | ".join(str(x) for x in tot) + f" | **{len(rows)}** |")
    return out


tiers = Counter(c["concept_tier"] for c in h1)
L = []
L.append("# Historical Discovery Catalog: WoW Forever")
L.append("")
L.append(f"Generated {GENERATED}. Machine-readable source of truth: `historical_catalog.json` (schema `howldream.wow.historical_catalog/v1`).")
L.append("Use it to deduplicate new ideas by `mechanical_fingerprint.engine_tags`, not by name.")
L.append("")
L.append("## Counts")
L.append("")
L.append(f"- **{len(cs)} distinct concepts** after merging duplicates: {len(h1)} from Hydrogen Mission I and {len(h2)} from the in-progress Mission II (snapshot {M2_SNAPSHOT}).")
L.append(f"- Mission I tiers: {tiers['full_build']} full 6-section builds (BUILD-01..40), {tiers['descendant_variant']} Cycle 5/6 descendant variants, {tiers['fragment']} unexpanded IDEA-fragment concepts.")
merged_n = sum(len(c["merged_sources"]) for c in cs)
unit_refs = sum(1 for c in cs for s_ in c["merged_sources"] if "idea" in s_["section"].lower() or "candidates/" in s_["section"])
L.append(f"- {merged_n} merged source references are attached to concepts, {unit_refs} of them IDEA-unit references (seeds or duplicates) folded into an existing concept instead of being listed separately.")
L.append("")
L.append("### Mission I by class and race (all tiers)")
L.append("")
L += matrix(h1)
L.append("")
L.append("### Mission I full builds only")
L.append("")
L += matrix([c for c in h1 if c["concept_tier"] == "full_build"])
L.append("")
L.append("### Mission II (in progress)")
L.append("")
L += matrix(h2)
L.append("")
L.append("## Artifact presence")
L.append("")
L.append("None of the requested later-stage artifacts exist under `dev/howldream` or `dev/howldream-claude`:")
L.append("")
for n in artifact_presence:
    L.append(f"- `{n}`: absent")
L.append("")
L.append("## Concepts")
L.append("")
L.append("One-line engine = `engine_tags`. Tier: B = full build, D = descendant variant, F = fragment.")
L.append("")
TIERC = {"full_build": "B", "descendant_variant": "D", "fragment": "F"}
for cl in CLASSES:
    rows = [c for c in cs if c["class"] == cl]
    if not rows:
        continue
    L.append(f"### {cl} ({len(rows)})")
    L.append("")
    L.append("| ID | T | Race | Name | Split | Engine |")
    L.append("| --- | --- | --- | --- | --- | --- |")
    for c in rows:
        L.append(f"| `{c['id']}` | {TIERC[c['concept_tier']]} | {c['race']} | {c['name']} | {c['talent_split']} | {', '.join(c['mechanical_fingerprint']['engine_tags'])} |")
    L.append("")

L.append("## Data-quality problems in the historical artifacts (dogfooding evidence)")
L.append("")
L.append("1. **Compendium header and build index disagree with build bodies.** The `51 pts:` header split differs from the body split for BUILD-01..08 (and BUILD-09 and 18 match only the header's alternate). The header `Primary Professions` differs from the body for 13 builds: 01, 03, 04, 05, 06, 08, 09, 10, 12, 13, 14, 15, 19. `WOW_FOREVER_BUILD_INDEX.md` copies the wrong header values. The `external/*.md` sources match the bodies, and `mage_builds.md` confirms only one mage uses Engineering, so the bodies are canonical. The catalog uses the bodies.")
L.append("2. **Talents a build cannot reach, per Mission II's grounding v2.** BUILD-16 (21/30/0) relies on Water Shield, which v2 places at Restoration Tier 3 (10 points); the build has 0 Restoration points. BUILD-09 (20 Assassination) takes Venom, a 20-point-tier talent; the build flags this itself.")
L.append("3. **Grounding errors carried into builds.** Mission I grounding called Maelstrom Weapon 'instant zero-mana Lightning Bolt / Chain Heal'. v2 says it reduces Lightning Bolt cast time and mana by 20% per stack (Tier 6, 25 points). Builds 16 and 17 and the Cycle 1C seeds depend on the Chain Heal discharge. Mission I also summarized Demonic Pact as '~30% amplification', which v2 calls inaccurate; BUILD-29's uncertainty note cites it. v2 describes Eclipse as +Wrath crit, not the alternating-cast mechanic BUILD-26 uses.")
L.append("4. **Classic-era drift in native units.** Removed racials and talents appear in native units: Dwarf gun bonus, Night Elf Nature Resistance, Gnome Arcane Resistance, Human weapon skill and 'diplomacy', and Mace Specialization stuns. The 'Mace Specialization stun-locks' (post-improvement run 022822, unit 0/1/2) and 'diplomacy' (022929, unit 0/0/8) cases come **after** the engine fixes.")
L.append("5. **Duplication.** Cycle 1A produced the Dwarf 'Shinobi Poison-Saboteur' three times and the Riposte duelist three times. Cycle 1B and 1C repeated nearly every archetype across candidates 0 and 1. Cycle 5/6 candidate 0/1 restates candidate 0/0 facet by facet. ext-1..5 and ext-7..12 restate full builds, and ext-14 and ext-22 restate BUILD-11 and BUILD-03.")
L.append("6. **Mission II repeats Mission I.** 6 of 9 in-progress concepts are near-duplicates or recombinations of Mission I engines (H2P-ROG-001≈H1-ROG-003, H2P-WLK-002≈H1-WLK-001 with the same professions, H2P-SHA-002≈H1-SHA-003, H2P-PRI-001≈H1-PRI-002, H2P-SHA-001≈H1-SHA-002, H2P-PRI-002≈H1-PRI-004). No historical dedup was applied. Run 033318 also repeats its own 0/0 archetypes in 0/2 and fired `DISCOVERY_ANCHORING_HIGH`.")
L.append("7. **Provenance gaps.** The 40 full builds have no per-build run manifest; only the external IDEA bundle records `google-antigravity/gemini-4-hydrogen`, so most builds carry `generating_provider_model: unknown`. Mission II manifests record `provider.model=gemini-4-hydrogen-medium` but `participation.origin_model='unknown'`. The compendium cites the provider loosely as `agy / gemini-4-hydrogen`, while the run manifests say xhigh, high or medium.")
L.append("8. **Labeling and formatting errors.** In the external cluster, ext-1/ext-2 are labeled `cross_pollination_part2` but live in part1, and ext-7 is labeled `hybrid_part2` but lives in hybrid_part1. `IDEA: IDEA:` prefixes are doubled (OBS-20). DREAM_FRAGMENTS repeats its section 1 heading. hybrid_part2 announces 'Five' fragments but lists six. The Cycle 1D heading names the wake run `213002`, but the units carry the dream run id `212803`.")
L.append("9. **Per-aspect IDEA lines.** Cycle 1D, Cycle 5/6 and Mission II split one concept into 3-6 IDEA lines (identity, loop, leveling, professions). Clustering then groups by labels such as 'Concept 1' or 'Variant 2' instead of mechanics (OBS-18).")
L.append("")
L.append("## Coverage gaps (Mission I + II)")
L.append("")
L.append("- Thin classes: Paladin (2 full builds, Human/Dwarf only), Druid (2), Hunter (3, plus 3 fragments). Rogue is over-represented (22 Mission I concepts).")
L.append("- Thin race/class cells: Gnome Warlock (1 full build), Dwarf Priest (1), Human Hunter (1), Dwarf Hunter (1). No Night Elf Mage, Human Shaman and so on: those combinations are not legal in the source scope.")
L.append("- Mechanics never used as a core engine: Arcane Blast intellect stacking, Judgement of Command melee procs, Exorcism crit scaling, Oath of Light, Druid Overgrowth multi-root, Dreamstate Innervate return, Berserk fear immunity, Warrior Iron Will, Riptide, Divine Aegis/Soul Warding absorption, Mana Burn attrition, Beast Mastery melee-weave and pet-type engines, deep Arcane Mage. Mission II grounding v2 section 3 lists several of these as community blind spots.")
L.append("- Environments: almost everything targets world PvP. Dedicated 5-man roles beyond off-peeling, exploration-first loops and pure economy builds are fragments only.")
L.append("")
L.append("## Explored engines per class")
L.append("")
L.append("Mechanical summaries without build names, for directed-novelty prompts. Full text is in `historical_catalog.json` under `explored_engines`.")
L.append("")
for cl, items in explored.items():
    L.append(f"**{cl}.** " + " ".join(items))
    L.append("")

with open(f"{OUT}/HISTORICAL_CATALOG.md", "w") as f:
    f.write("\n".join(L))

print(len(cs), len(h1), len(h2), dict(tiers), merged_n)
print(Counter(c["class"] for c in cs))
