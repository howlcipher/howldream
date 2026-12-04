import json
from pathlib import Path

MISSION = Path("/run/host/run/media/system/tallgeese/dev/howldream-claude/dogfood/wow-forever-claude-2026-12-02")
DATA = json.loads((MISSION / "research/talents_shaman.json").read_text())
IDX = {t["name"]: (tree, t) for tree, ts in DATA["trees"].items() for t in ts if not t.get("superseded")}
TREES = list(DATA["trees"].keys())

PA = "hd-20261203-040541-162b7709f672"
PC = "hd-20261203-205522-c65cf4cd40e9"
MODEL = "claude-opus-5-5"
AGENT = "Claude Opus 5.5 synthesis dreamer (shaman stream)"
SUMMARY = "Claude Opus 5.5 via native HowlDream (Phase A blind + Phase C directed) + Claude Opus 5.5 synthesis agent"

SOURCES = [
    "research/talents_shaman.json (talentsforever.com export, client 1.60.1.70755 plus 3 Nov hotfixes, CC BY 4.0; cross-checked with timesaver.gg)",
    "research/raw/talentsforever/export_shaman.json class_abilities and racials (Totemic Call 30 sec cooldown teleports totems to you; totem timers; Fire Nova is a spell centred on your Fire totem; Ghost Wolf; Dwarf racials)",
    "research/FOREVER_TALENT_RESEARCH.md (Water Shield as talent, Totemic Call level 22, Totemic Recall level 20 with 25% refund, no dual wield)",
    "Community: no search performed (account near rate limit).",
]


def T(name, rank, role, note):
    tree, t = IDX[name]
    return {"name": t["name"], "tree": tree, "row": t["row"], "rank": rank, "max_rank": t["max_rank"],
            "points_required": 5 * (t["row"] - 1), "role": role, "note": note}


def talents(lst, subs, leveling):
    split = {tr: 0 for tr in TREES}
    for t in lst:
        split[t["tree"]] += t["rank"]
    return {"split": split, "status": "complete_rank_verified", "status_note": "talent_check.py: OK",
            "talents": lst, "substitutions": subs, "leveling": leveling}


def eff(**kw):
    keys = ["solo_leveling", "solo_elites", "sustained_grinding", "dungeons", "healing", "tanking",
            "world_pvp", "battlegrounds", "exploration", "resource_efficiency", "survivability",
            "equipment_accessibility"]
    out = {}
    for k in keys:
        r, why = kw[k]
        out[k] = {"rating": r, "reason": why}
    return out


S, M, Si, L, X, I, NA = ("Strong potential", "Moderate potential", "Situational potential",
                         "Limited potential", "Exceptional potential", "Insufficient information",
                         "Not applicable")


def build(**b):
    base = {"race": "Dwarf", "class": "Shaman", "active_character": "Howl Stray", "sources": SOURCES}
    base.update(b)
    base["generated_by"] = {"summary": SUMMARY, "dream_units": b["dream_units"], "models": [MODEL],
                            "synthesis_agent": AGENT}
    del base["dream_units"]
    order = ["id", "name", "race", "class", "archetype", "environments", "objective", "novelty", "generated_by",
             "why_claude_chose_it", "talents", "engine", "advantage", "tradeoffs", "effectiveness", "confidence",
             "professions", "equipment", "blind_spot", "recommendation", "open_questions", "hidden_gem",
             "active_character", "sources"]
    return {k: base[k] for k in order if k in base}


builds = []

# ---------------------------------------------------------------- 001
builds.append(build(
    id="C1-SHA-001",
    name="Reel-Line Kiln",
    archetype="totem-reel pack controller with remote Fire Nova detonation",
    environments=["solo questing", "sustained grinding", "five-player dungeons", "world PvP"],
    objective="Use the Fire totem as a remote bomb you detonate with Fire Nova from up to 36 yd, and Totemic Call as the reel that pulls the whole kit (bomb, Earthbind, Stoneclaw, Healing Stream) back to your feet every 30 sec.",
    novelty={
        "classification": "substantial_evolution",
        "related_ids": ["H1-SHA-005", "H1-SHA-003", "CA-SHA-TOTEM-RELOCATION", "CA-SHA-FIRE-TOTEM-SOLO", "CA-SHA-GADGET-LOCKDOWN"],
        "rationale": "Phase D cross-model synthesis: Hydrogen's Totemic Trap-Lure Quartermaster (H1-SHA-005, totems projected onto snared targets) reversed into a legal engine where the target is brought to the totems, combined with Claude's Reel-Line Shepherd and Kiln Circle.",
        "assessment": "H1-SHA-005 and H1-SHA-003 need Totemic Projection to fling totems outward, which no longer exists. This build uses two Forever-specific facts the catalog never touched: Fire Nova is now a spell that blasts everything within 10 yd of your Fire totem at 30 yd range (a remote detonator, not a totem), and Totemic Call teleports every active totem to you on a 30 sec cooldown. No Engineering decoys; the trap is the totem set itself, and Earthbound's root fires on a fresh Earthbind cast at the arrival point.",
    },
    dream_units=[f"{PC}/candidates/0/2/idea/0", f"{PC}/candidates/0/1/idea/1", f"{PA}/candidates/0/1/idea/1",
                 f"{PA}/candidates/0/0/idea/1", f"{PA}/candidates/0/1/idea/0"],
    why_claude_chose_it="Several Phase A ideas died with Totemic Projection. Reading the client notes again, Fire Nova is no longer a totem: it is an instant spell, 30 yd range, 10 sec cooldown, that explodes around wherever your Fire totem stands. That makes any Searing or Magma Totem a mine you can set off from range. Totemic Call then reverses the old Projection: it cannot send totems out, but it brings them all back to you. Put together, the shaman sets a kill spot, pulls or lures a pack into it, detonates from range, then reels the whole kit to a new spot in one cast. Elemental Reach adds 6 yd to Fire Nova, Trial by Fire takes 4 sec off its cooldown and extends Magma by 20 sec, Call of Flame adds 15% to fire totems and Fire Nova, Earthbound turns each fresh Earthbind into a 5 sec root, and Earth's Grasp makes Stoneclaw sturdier and Earthbind wider. Totemic Focus discounts both summoning and moving totems. The assumption challenged is that losing Projection killed totem terrain control; it only reversed its direction.",
    talents=talents([
        T("Convection", 5, "required", "cheaper Flame/Frost/Earth Shock while the totems do the work"),
        T("Concussion", 1, "filler", "gate point toward row 3"),
        T("Call of Flame", 3, "required", "+15% Fire totem and Fire Nova damage, +9 sec Flame Shock"),
        T("Reverberation", 2, "supporting", "shorter shock cooldowns for Frost Shock on leakers"),
        T("Elemental Focus", 1, "supporting", "clearcasting on Fire/Frost/Nature damage spells, Fire Nova included"),
        T("Elemental Warding", 3, "supporting", "-10% Fire/Frost/Nature damage taken from caster packs"),
        T("Trial by Fire", 2, "required", "Fire Nova -4 sec cooldown and +20%; Magma +20 sec"),
        T("Earthbound", 1, "required", "fresh Earthbind cast roots everything nearby for 5 sec"),
        T("Eye of the Storm", 2, "filler", "gate points to row 5; some bolt pushback protection"),
        T("Elemental Reach", 2, "required", "+6 yd on Fire Nova: detonate the mine from further out"),
        T("Earth's Grasp", 2, "required", "+50% Stoneclaw health, +20% Earthbind radius"),
        T("Ancestral Knowledge", 5, "supporting", "+10% Intellect for a longer kiting fight"),
        T("Guardian Totems", 2, "supporting", "stronger Stoneskin; shorter Grounding cooldown in world PvP"),
        T("Tidal Focus", 5, "supporting", "cheaper self heals between reels"),
        T("Totemic Focus", 5, "required", "-25% cost on totems and spells that summon or move them (Totemic Call)"),
        T("Natural Grace", 3, "required", "-15% spell threat so Fire Nova does not pull the pack off Stoneclaw"),
        T("Mindfulness", 2, "supporting", "regen continues while casting"),
        T("Healing Focus", 2, "supporting", "self Healing Wave survives hits"),
        T("Restorative Totems", 3, "supporting", "Healing Stream +30% travels with the kit"),
    ], ["Swap Eye of the Storm for Elemental Alacrity 2 if you bolt more than you heal.",
        "Drop Natural Grace for Healing Focus 3 if Stoneclaw turns out not to draw attacks in Forever."],
        [{"level": 20, "milestone": "Call of the Elements and Totemic Recall; Totemic Focus being filled"},
         {"level": 22, "milestone": "Totemic Call learned: the reel turns on"},
         {"level": 30, "milestone": "Earthbound once 15 Elemental points are spent: every fresh Earthbind at the arrival point roots for 5 sec"},
         {"level": 32, "milestone": "Fire Nova rank 3 and Trial by Fire: detonation every 6 sec"},
         {"level": 40, "milestone": "Elemental Reach 2/2: detonate from about 36 yd"}]),
    engine={
        "loop": "Set a kill spot: Searing or Magma, Healing Stream, Earthbind not yet cast. Walk out, drop Stoneclaw at the pack edge (if it still draws attacks) or pull with Flame Shock. Run back past the kill spot; Fire Nova from range as they cross the Fire totem (blast within 10 yd of it). If the fight drifts, cast Totemic Call: the whole kit lands at your feet, then cast a fresh Earthbind so Earthbound roots everything for 5 sec, and Fire Nova again (6 sec cooldown). Frost Shock leakers. End with Totemic Recall for the 25% refund.",
        "resource": "Totem mana discounted 25% by Totemic Focus, including Totemic Call. Pace is set by Totemic Call (30 sec), Fire Nova (6 sec) and the short totem timers (Magma 40 sec with Trial by Fire, Stoneclaw 15, Earthbind 45), not by mana.",
        "reinforcement": "Elemental Reach lets you detonate from outside melee; Natural Grace keeps your fire threat under Stoneclaw's; Earth's Grasp widens Earthbind so the root catches the whole pack; Stoneform covers the moment a pack reaches you; Elemental Warding shaves caster mobs' spells.",
        "limits": "[Unknown] whether Stoneclaw draws attacks in Forever and whether mobs fighting a totem follow it after Totemic Call or reset. [Unknown] Earthbind's cooldown. Totemic Call moves all totems, so you cannot leave one behind and reel another. Fire Nova needs a living Fire totem in place. Indoor dungeon pulls leave little room to set a separate kill spot.",
    },
    advantage="[Interpretation] Turns totems into terrain again without Projection: the kill zone moves with you every 30 sec at a discount, and Fire Nova lets you damage a pack that never reaches you. Compared with conventional Elemental, damage is AoE and position-driven, and the shaman spends GCDs on control instead of Lightning Bolt.",
    tradeoffs="No Lightning Overload, Elemental Fury or Call of Thunder, so single-target damage on an elite is weak. Fire totems have short timers, so the kit must be re-dropped often. If Stoneclaw no longer taunts, the lure half collapses into a plain Fire Nova and Earthbind kiting build; that version is still playable but limited.",
    effectiveness=eff(
        solo_leveling=(S, "pack pulls into a prepared spot; mana discounts on totems"),
        solo_elites=(L, "weak single-target damage; only Flame Shock and Fire Nova"),
        sustained_grinding=(S, "reusable kill spot, Totemic Recall refund, cheap Totemic Call"),
        dungeons=(M, "trash pack root and AoE; healer must accept AoE threat risk"),
        healing=(L, "self Healing Wave and Healing Stream only"),
        tanking=(NA, "no tank talents"),
        world_pvp=(M, "Earthbound root plus remote Fire Nova on a chasing ganker; Grounding shortened"),
        battlegrounds=(Si, "node defense where you choose the ground"),
        exploration=(L, "nothing specific"),
        resource_efficiency=(S, "Totemic Focus covers summon and move; Elemental Focus; Recall refund"),
        survivability=(M, "root and Stoneform buy time, low armor"),
        equipment_accessibility=(S, "any Intellect/spell gear works"),
    ),
    confidence={"documented": "high: Fire Nova range and totem-centred blast, Totemic Call 30 sec teleport, totem timers and all talents come from the export",
                "structural": "high: talent_check passes",
                "speculative": "medium: Stoneclaw threat and mob following after Totemic Call are unverified"},
    professions=[
        {"name": "Engineering", "primary": True, "kind": "profession_exclusive", "benefit": "Engineer-only nets and grenades are a second root/stun when Earthbind is on cooldown; which devices exist in Forever is [Unknown]."},
        {"name": "Mining", "primary": True, "kind": "economic", "benefit": "Feeds Engineering; Find Treasure is unrelated."},
    ],
    equipment={"weapons": "Staff or one-hand plus shield; Flametongue as the imbue.", "stats": "Intellect, spell damage, Stamina.",
               "essential": "Nothing rare.", "optional": "Spell damage to raise Fire Nova and totem output.",
               "consumables": "Normal mana potions.", "affordable": "Quest caster mail or cloth.",
               "aspirational": "Spell damage dungeon blues."},
    blind_spot={"conventional": "Elemental Lightning Bolt caster or 2H Enhancement.",
                "different": "Damage and control are delivered through where the totems stand; Totemic Call repositions the whole kit to you.",
                "advantage_where": "Open terrain with packs; world PvP chases; pulls you can set up in advance.",
                "conventional_better_where": "Single elites, tight indoor pulls, burst fights.",
                "similar_exists": "H1-SHA-005 used Projection for the same goal in the other direction. No Forever guide checked.",
                "why_overlooked": "Fire Nova changed from a totem to a totem-centred spell and Projection was renamed and reversed in the 2 Nov notes; older plans assume the old rules."},
    recommendation="Turns on at 22 with Totemic Call and becomes distinct at 24 with Earthbound. Worth playing if a test at level 22 shows mobs follow a called Stoneclaw or at least that Earthbind roots on each new cast.",
    open_questions=["Does Stoneclaw Totem still draw attacks, and do those mobs follow it after Totemic Call?",
                    "Does Totemic Call keep remaining totem duration?",
                    "What is Earthbind's cooldown in Forever?",
                    "Does Fire Nova's 30 yd range check against the target, the totem or you?"],
    hidden_gem={"interaction": "Fire Nova now detonates around your Fire totem at 30 yd (36 with Elemental Reach), and Totemic Call reels the totem kit to you every 30 sec.",
                "why": "Together they replace the lost Projection: a remote mine plus a cheap re-anchor, with Earthbound rooting on every fresh Earthbind at the arrival point.",
                "where_it_loses": "Single-target elites, cramped indoor pulls, and anywhere mobs reset when their totem target teleports.",
                "how_to_try": "At 22+, drop Searing and Earthbind, pull a pack with Flame Shock, kite them across the Searing Totem and cast Fire Nova from range; then move 20 yd and cast Totemic Call, fresh Earthbind, Fire Nova."},
))

# ---------------------------------------------------------------- 002
builds.append(build(
    id="C1-SHA-002",
    name="Ember Shepherd",
    archetype="fire-totem attrition self-healer for solo elites",
    environments=["solo elites", "solo questing", "sustained grinding"],
    objective="Let fire totems, Flame Shock and Fire Nova around a totem at your feet carry the damage while almost every cast goes into Riptide and Healing Wave, outlasting elites instead of out-damaging them.",
    novelty={
        "classification": "genuine_new_discovery",
        "related_ids": ["CA-SHA-FIRE-TOTEM-SOLO", "CA-SHA-RESTO-RIPTIDE", "H1-SHA-004"],
        "rationale": "Offensive healing by delegation: the healer spec's damage comes from totems and a long DoT, not from weaving Lightning Bolt.",
        "assessment": "Conventional Resto (CA-SHA-RESTO-RIPTIDE) weaves Lightning Bolt in lulls; H1-SHA-004 is a frontline group healer built on Earth Shield and Projection. Here damage is delegated to Searing/Magma (Call of Flame), a 21+ sec Flame Shock and Fire Nova at your own feet, and Totemic Call keeps the damage and Healing Stream on top of you when the elite drags the fight.",
    },
    dream_units=[f"{PA}/candidates/0/1/idea/1", f"{PC}/candidates/0/1/idea/1"],
    why_claude_chose_it="Phase A's Ember Shepherd was rated genuinely new: an elite fight is won by staying alive longer, and a shaman's fire totems do damage without the shaman casting. Forever adds two pieces: Fire Nova blasts around your Fire totem, so a totem at your feet turns into a 6 sec cooldown AoE around you (Trial by Fire), and Call of Flame adds 9 sec to Flame Shock. Restoration supplies Riptide (445 over 15 sec, instant), Healing Way and Restorative Totems (+50% Healing Stream). Totemic Call means the damage and healing totems come with you if the elite knocks you around or you step out of a patrol. The challenged assumption is that a healer spec needs to cast damage to solo.",
    talents=talents([
        T("Improved Healing Wave", 5, "required", "Healing Wave cast time -0.5 sec"),
        T("Tidal Focus", 5, "required", "-5% heal cost"),
        T("Totemic Focus", 5, "required", "cheap re-drops of short fire totems and Totemic Call"),
        T("Mindfulness", 2, "supporting", "regen continues while casting long heals"),
        T("Healing Focus", 3, "required", "heals keep casting while the elite hits you"),
        T("Restorative Totems", 5, "required", "Healing Stream +50%, Mana Spring +25%"),
        T("Healing Way", 3, "required", "+25% Healing Wave; Riptide prerequisite"),
        T("Nature's Swiftness", 1, "supporting", "instant Healing Wave when a crit spike lands"),
        T("Purification", 1, "filler", "gate point to row 7"),
        T("Riptide", 1, "required", "instant HoT, 12 sec cooldown"),
        T("Convection", 5, "supporting", "cheaper Flame Shock"),
        T("Concussion", 1, "filler", "gate point"),
        T("Call of Flame", 3, "required", "+15% fire totems and Fire Nova, +9 sec Flame Shock"),
        T("Reverberation", 2, "supporting", "Flame Shock back sooner"),
        T("Elemental Focus", 1, "supporting", "free damage spells"),
        T("Elemental Warding", 3, "supporting", "-10% Fire/Frost/Nature from caster elites"),
        T("Trial by Fire", 2, "required", "Fire Nova every 6 sec, Magma +20 sec"),
        T("Earthbound", 1, "supporting", "5 sec root when a fight must reset"),
        T("Eye of the Storm", 2, "filler", "gate points"),
    ], ["Eye of the Storm 2 and Earthbound can go to Elemental Alacrity 3 if you prefer finishing with Lightning Bolt."],
        [{"level": 22, "milestone": "Totemic Call: Searing and Healing Stream follow you"},
         {"level": 30, "milestone": "Restorative Totems 5/5 and Call of Flame 3/3"},
         {"level": 40, "milestone": "Riptide (31 Restoration) completes the self-heal kit"}]),
    engine={
        "loop": "Searing (or Magma on packs) + Healing Stream + Stoneskin at your feet -> Flame Shock -> Fire Nova every 6 sec since the Fire totem is beside you and the elite -> Riptide -> Healing Wave as needed; Totemic Call if the elite moves you away from the kit.",
        "resource": "Mana goes mostly to heals; Totemic Focus and Restorative Totems' Mana Spring keep totem upkeep low.",
        "reinforcement": "Healing Focus keeps heals casting under melee; Elemental Warding against caster elites; Stoneform for physical burst and poisons.",
        "limits": "Damage is low and depends on short fire totem timers; very hard-hitting elites can outpace heals. [Unknown] whether elites target the totem first.",
    },
    advantage="[Interpretation] Sustain on long elite fights where conventional Enhancement must stop and drink; healing output is high because nearly every GCD is a heal.",
    tradeoffs="Slow kills. Weak in groups except as a healer with unusual AoE. Interesting but likely limited to elites and grinding.",
    effectiveness=eff(
        solo_leveling=(M, "safe but slow"), solo_elites=(S, "outlasts rather than outdamages"),
        sustained_grinding=(M, "low downtime, slow kills"), dungeons=(M, "can heal; Fire Nova adds trash AoE"),
        healing=(S, "31 Restoration with Riptide"), tanking=(NA, "none"),
        world_pvp=(L, "low pressure"), battlegrounds=(L, "healer without group tools beyond Riptide"),
        exploration=(M, "survives hostile areas"), resource_efficiency=(S, "cheap totems and heals"),
        survivability=(S, "self-healing and Stoneform"), equipment_accessibility=(S, "healing gear is common"),
    ),
    confidence={"documented": "high: talent text and Fire Nova notes", "structural": "high: talent_check passes",
                "speculative": "medium: real elite damage versus totem output is untested"},
    professions=[
        {"name": "Alchemy", "primary": True, "kind": "profession_exclusive", "benefit": "Philosopher's Stone and Mixology for long elite sessions; exclusivity in Forever is [Unknown]."},
        {"name": "Herbalism", "primary": True, "kind": "economic", "benefit": "Feeds Alchemy."},
    ],
    equipment={"weapons": "One-hand plus shield (armor while you tank the elite yourself).", "stats": "Intellect, healing, Stamina, armor.",
               "essential": "A shield.", "optional": "Spell damage pieces for totem output if they scale [Unknown].",
               "consumables": "Normal mana potions.", "affordable": "Quest mail and shields.", "aspirational": "Healing dungeon blues."},
    blind_spot={"conventional": "Enhancement or Elemental to kill elites fast.", "different": "Totems do the damage and the shaman heals.",
                "advantage_where": "Long elite fights, group quests done alone.", "conventional_better_where": "Anything time-limited.",
                "similar_exists": "Not in catalog; no search.", "why_overlooked": "Fire totems are seen as filler, not a main damage source."},
    recommendation="Worth trying at 40 once Riptide arrives; before that it is a slow Resto leveler.",
    open_questions=["Do Searing/Magma totem attacks scale with spell damage?", "Do elites attack totems at your feet first?"],
))

# ---------------------------------------------------------------- 003
builds.append(build(
    id="C1-SHA-003",
    name="Parry-Current Auditor",
    archetype="battleground healer-hunter whose Stormstrike is reset by the bodyguards",
    environments=["battlegrounds", "world PvP"],
    objective="Dive enemy healers and turn their bodyguards' melee swings into Stormstrike resets, each one arming an amplified Earth Shock, while Purge and Grounding deny the healer's tools.",
    novelty={
        "classification": "genuine_new_discovery",
        "related_ids": ["CA-SHA-PURGE-DENIAL", "CA-SHA-ENH-2H-STORMSTRIKE", "H1-ROG-017"],
        "rationale": "Improved Stormstrike resets Stormstrike's 8 sec cooldown on every dodge or parry at 2/2; the enemy peel becomes your shock supply.",
        "assessment": "Merges Phase A Silencer's Bulwark and Hex Auditor (buff and cast denial) with Phase C Parry-Reset Healer Hunter. CA-SHA-ENH-2H-STORMSTRIKE uses Stormstrike for damage plus Maelstrom; nothing in the catalog uses the Forever-specific dodge/parry reset as a denial engine. H1-ROG-017 is a rogue interrupt idea only.",
    },
    dream_units=[f"{PC}/candidates/0/0/idea/0", f"{PA}/candidates/0/1/idea/2", f"{PA}/candidates/0/2/idea/2"],
    why_claude_chose_it="Improved Stormstrike 2/2 is unusual: 100% chance to reset Stormstrike on each dodge or parry, and Stormstrike (8 sec cooldown) boosts the next Earth Shock by 20%. Anticipation adds 6% dodge and Spirit Weapons gives a parry chance, so a shaman sitting on a healer while warriors and rogues peel has more Stormstrikes, not fewer. Reverberation and Convection keep shocks cheap and frequent, Earthbound roots a fleeing healer, Guardian Totems shortens Grounding. The assumption challenged is that peel protects a healer: here it fuels the attacker.",
    talents=talents([
        T("Thundering Strikes", 5, "required", "+5% crit with spells and attacks"),
        T("Mental Dexterity", 3, "supporting", "Attack Power from Intellect: one gear set"),
        T("Guardian Totems", 2, "required", "Grounding cooldown -2 sec"),
        T("Anticipation", 3, "required", "+6% dodge: more resets"),
        T("Shamanistic Focus", 1, "required", "-45% shock cost"),
        T("Elemental Weapons", 3, "supporting", "imbue damage"),
        T("Stormstrike", 1, "required", "8 sec cooldown strike; next Earth Shock +20%"),
        T("Toughness", 4, "supporting", "Stamina while focused"),
        T("Spirit Weapons", 1, "required", "parry chance: more resets"),
        T("Improved Stormstrike", 2, "required", "100% reset on dodge or parry; casting regen window"),
        T("Convection", 5, "required", "cheaper shocks"),
        T("Concussion", 5, "supporting", "+5% Earth Shock"),
        T("Reverberation", 5, "required", "shock cooldown -1 sec"),
        T("Elemental Warding", 3, "supporting", "-10% from caster peel"),
        T("Elemental Focus", 1, "supporting", "free shock"),
        T("Earthbound", 1, "required", "root the healer as they run"),
        T("Tidal Focus", 5, "supporting", "+5% hit claimed by text (scope [Unknown]); cheaper heals"),
        T("Totemic Focus", 1, "filler", "last point"),
    ], ["Toughness 4 can become Improved Ghost Wolf 2 + Toughness 2 for faster catch-up between targets."],
        [{"level": 24, "milestone": "Stormstrike (15 Enhancement points)"},
         {"level": 29, "milestone": "Improved Stormstrike 2/2 and Spirit Weapons: resets turn on"},
         {"level": 45, "milestone": "Reverberation 5/5 and Earthbound complete the denial kit"}]),
    engine={
        "loop": "Grounding down -> close on the enemy healer (Frost Shock if they run) -> Purge their shield or HoT -> Stormstrike -> Earth Shock their cast (20% boosted) -> each dodge or parry against the peelers resets Stormstrike -> repeat; fresh Earthbind for a 5 sec root if they break away.",
        "resource": "The scarce resource is Stormstrike availability, refilled by enemy melee. Mana: Shamanistic Focus and Convection cut shock cost, Improved Stormstrike gives 50% casting regen for 15 sec after each Stormstrike.",
        "reinforcement": "Stoneform answers rogue poisons and bleeds while you stay on target; Artisan's Precision helps strikes and shocks land.",
        "limits": "Against an unguarded healer it is just a normal Stormstrike rotation. [Unknown] whether Earth Shock interrupts in Forever, and whether Spirit Weapons parry works with a two-hander. Ranged peel does not reset anything.",
    },
    advantage="[Interpretation] More shock pressure exactly when the enemy commits more melee to stopping you; conventional Enhancement gets weaker under peel.",
    tradeoffs="Little solo PvE identity beyond a standard melee shaman. Healing is emergency only. Earth Shock interrupt is an assumption.",
    effectiveness=eff(
        solo_leveling=(M, "standard Stormstrike melee"), solo_elites=(M, "resets on dodge help in long melee fights"),
        sustained_grinding=(M, "casting regen window"), dungeons=(Si, "interrupts and Purge on casters"),
        healing=(L, "emergency only"), tanking=(NA, "none"),
        world_pvp=(S, "beats melee-guarded casters"), battlegrounds=(S, "healer denial is valuable in objectives"),
        exploration=(L, "nothing specific"), resource_efficiency=(M, "cheap shocks, regen window"),
        survivability=(M, "dodge, parry, Stoneform"), equipment_accessibility=(S, "Intellect converts to Attack Power"),
    ),
    confidence={"documented": "high: Improved Stormstrike, Stormstrike cooldown and talents from client text",
                "structural": "high: talent_check passes",
                "speculative": "medium: interrupt behavior and real dodge/parry frequency untested"},
    professions=[
        {"name": "Engineering", "primary": True, "kind": "profession_exclusive", "benefit": "Engineer-only nets to keep a healer from escaping; Forever devices are [Unknown]."},
        {"name": "Mining", "primary": True, "kind": "economic", "benefit": "Feeds Engineering."},
    ],
    equipment={"weapons": "Two-hander with Windfury or Rockbiter (Rockbiter raises threat, irrelevant in PvP).",
               "stats": "Intellect, Stamina, hit, Agility for dodge.", "essential": "A two-hander.",
               "optional": "Dodge gear.", "consumables": "Normal.", "affordable": "Quest two-handers.", "aspirational": "Dungeon two-handers."},
    blind_spot={"conventional": "Maelstrom bolt Enhancement.", "different": "The engine is the opponent's melee.",
                "advantage_where": "Guarded healers in battlegrounds.", "conventional_better_where": "PvE and unguarded targets.",
                "similar_exists": "No search.", "why_overlooked": "The reset is a Forever-specific talent change."},
    recommendation="Turns on at 29; worth playing if Earth Shock interrupts. Test in the first battleground at 30.",
    open_questions=["Does Earth Shock interrupt in Forever?", "Does Spirit Weapons parry with a two-hander?", "Is there a hidden internal cooldown on the reset?"],
    hidden_gem={"interaction": "Improved Stormstrike 2/2 resets Stormstrike on every dodge or parry, and Stormstrike boosts the next Earth Shock by 20%.",
                "why": "Peelers who melee you give more shocks; Anticipation and Spirit Weapons raise the reset rate.",
                "where_it_loses": "Against ranged peel or unguarded casters.",
                "how_to_try": "Duel a warrior friend at 30 and count Stormstrikes per minute versus a dummy."},
))

# ---------------------------------------------------------------- 004
builds.append(build(
    id="C1-SHA-004",
    name="Unflinching Thunderwell",
    archetype="stationary caster who stands in melee with Lightning Shield",
    environments=["solo elites", "solo questing", "world PvP"],
    objective="Hard-cast Lightning Bolt and Healing Wave inside an elite's melee range, with pushback protection on both and Lightning Shield orbs punishing every hit.",
    novelty={
        "classification": "substantial_evolution",
        "related_ids": ["H1-SHA-002", "H2P-SHA-001", "CA-SHA-SHIELD-STRUCK-MANA"],
        "rationale": "Being hit is converted into damage by Lightning Shield, not into mana by Water Shield, and the shaman is a caster, not a Rockbiter tank.",
        "assessment": "H1-SHA-002 and H2P-SHA-001 turn hits into mana via Water Shield with Rockbiter or Maelstrom melee. Water Shield's text says only one Elemental Shield can be active, so this build gives it up on purpose. Merges Phase C Unflinching Thunderwell, Thornwire Fence's orb idea and Thunderhide Mentor.",
    },
    dream_units=[f"{PC}/candidates/0/0/idea/2", f"{PC}/candidates/0/2/idea/1", f"{PC}/candidates/0/1/idea/3"],
    why_claude_chose_it="Eye of the Storm 3/3 gives Lightning Bolt 70% chance to ignore pushback, Healing Focus 3/3 does the same for heals, and Shamanistic Focus makes Lightning Shield refreshes 45% cheaper. A Dwarf adds Stoneform. That lets a caster stop kiting. Melee/caster interaction is the user's interest, and this is a caster who chooses melee range.",
    talents=talents([
        T("Convection", 5, "required", "cheaper bolts"),
        T("Concussion", 5, "required", "+5% bolt damage"),
        T("Elemental Alacrity", 3, "required", "-0.5 sec bolt cast"),
        T("Elemental Warding", 3, "supporting", "-10% elemental damage"),
        T("Elemental Focus", 1, "supporting", "free casts"),
        T("Eye of the Storm", 3, "required", "70% no pushback on bolts"),
        T("Call of Thunder", 1, "supporting", "+5% bolt crit"),
        T("Thundering Strikes", 5, "supporting", "+5% crit"),
        T("Ancestral Knowledge", 1, "filler", "gate point"),
        T("Improved Lightning Shield", 3, "required", "+15% orb damage"),
        T("Guardian Totems", 2, "supporting", "stronger Stoneskin"),
        T("Shamanistic Focus", 1, "required", "-45% Lightning Shield cost"),
        T("Anticipation", 3, "supporting", "dodge"),
        T("Tidal Focus", 5, "supporting", "cheaper heals"),
        T("Improved Healing Wave", 4, "supporting", "faster Healing Wave"),
        T("Mindfulness", 3, "required", "regen while casting continuously"),
        T("Healing Focus", 3, "required", "70% no pushback on heals"),
    ], ["Lightning Overload is not reachable at 21 Elemental with this layout; a 26/10/15 version can add it at the cost of Lightning Shield talents."],
        [{"level": 20, "milestone": "Eye of the Storm in reach (15 Elemental)"}, {"level": 30, "milestone": "Healing Focus and Shamanistic Focus"}]),
    engine={"loop": "Lightning Shield, Stoneskin, Searing -> let the elite close -> hard-cast Lightning Bolt -> Healing Wave when needed -> refresh Lightning Shield cheaply -> Stoneform on spikes.",
            "resource": "Mana via Mindfulness and Convection; no Water Shield.",
            "reinforcement": "Pushback protection on both casts, Stoneform, Elemental Warding, 1H+shield armor.",
            "limits": "[Unknown] Lightning Shield orb count. Very hard-hitting elites still win. Interesting but likely limited."},
    advantage="[Interpretation] No kiting needed, so fights in cramped areas are possible for a caster.",
    tradeoffs="Lower mana sustain than Water Shield builds; damage lower than deep Elemental.",
    effectiveness=eff(
        solo_leveling=(M, "steady caster"), solo_elites=(M, "stand and cast"), sustained_grinding=(M, "no battery"),
        dungeons=(L, "not a tank, not a full healer"), healing=(L, "self only"), tanking=(NA, "none"),
        world_pvp=(M, "survives melee gankers"), battlegrounds=(L, "no group tool"), exploration=(M, "survives in caves"),
        resource_efficiency=(M, "Mindfulness"), survivability=(M, "shield, Stoneform"), equipment_accessibility=(S, "caster mail"),
    ),
    confidence={"documented": "high: talents and Water Shield exclusivity text", "structural": "high: talent_check passes",
                "speculative": "medium: orb behavior unverified"},
    professions=[
        {"name": "Blacksmithing", "primary": True, "kind": "crafting_convenience", "benefit": "Shields and mail; belt buckle socket [Unknown] in Forever."},
        {"name": "Mining", "primary": True, "kind": "economic", "benefit": "Feeds Blacksmithing."},
    ],
    equipment={"weapons": "One-hand plus shield.", "stats": "Intellect, spell damage, Stamina.", "essential": "Shield.",
               "optional": "Spell damage.", "consumables": "Normal.", "affordable": "Quest gear.", "aspirational": "Dungeon blues."},
    blind_spot={"conventional": "Kiting Elemental.", "different": "Stays in melee.", "advantage_where": "Cramped terrain.",
                "conventional_better_where": "Open ground.", "similar_exists": "No search.", "why_overlooked": "Casters are taught to kite."},
    recommendation="Interesting at 30 once Healing Focus arrives.",
    open_questions=["How many Lightning Shield orbs, and do they fire on blocks?"],
))

# ---------------------------------------------------------------- 005
builds.append(build(
    id="C1-SHA-005",
    name="Single-Ledger Field Medic",
    archetype="melee-weaving dungeon healer on one Intellect stat",
    environments=["five-player dungeons", "solo questing", "battlegrounds"],
    objective="Heal a five-player dungeon from melee range, with Intellect feeding mana, Attack Power and healing at once, and Stormstrike opening a 15 sec casting-regen window.",
    novelty={
        "classification": "substantial_evolution",
        "related_ids": ["H1-SHA-002", "CA-SHA-ENH-2H-STORMSTRIKE", "CA-SHA-RESTO-RIPTIDE"],
        "rationale": "Replaces H1-SHA-002's now-invalid Maelstrom heals with Improved Stormstrike's regen window and a single-stat gear ledger.",
        "assessment": "H1-SHA-002's combat medic spent Maelstrom on heals, which is invalid (Lightning Bolt only). Merges Phase C Single-Ledger Farseer, Lodestone Savant and Stormtap Field Medic.",
    },
    dream_units=[f"{PC}/candidates/0/2/idea/2", f"{PC}/candidates/0/1/idea/0", f"{PC}/candidates/0/0/idea/4"],
    why_claude_chose_it="Mental Dexterity gives Attack Power equal to 100% of Intellect, Mental Quickness gives spell damage and healing up to 30% of Intellect, and Ancestral Knowledge raises Intellect 10%. Improved Stormstrike 2/2 grants 50% mana regen while casting for 15 sec after each Stormstrike. So healer gear is melee gear, and melee is a mana tap.",
    talents=talents([
        T("Ancestral Knowledge", 5, "required", "+10% Intellect"),
        T("Thundering Strikes", 5, "supporting", "+5% crit: heal crits feed Ancestral Healing [Unknown scope]"),
        T("Mental Dexterity", 3, "required", "Attack Power = Intellect"),
        T("Guardian Totems", 2, "supporting", "stronger Stoneskin"),
        T("Elemental Weapons", 2, "filler", "imbue damage"),
        T("Shamanistic Focus", 1, "supporting", "cheap shocks"),
        T("Stormstrike", 1, "required", "opens the regen window"),
        T("Toughness", 2, "filler", "gate points"),
        T("Mental Quickness", 2, "required", "healing from Intellect"),
        T("Improved Stormstrike", 2, "required", "50% casting regen for 15 sec"),
        T("Improved Healing Wave", 5, "required", "faster Healing Wave"),
        T("Tidal Focus", 5, "required", "cheaper heals"),
        T("Mindfulness", 3, "required", "50% regen while casting"),
        T("Healing Focus", 3, "supporting", "heal through melee hits"),
        T("Ancestral Healing", 3, "supporting", "+25% armor on crit-healed tank"),
        T("Tidal Mastery", 3, "supporting", "+3% heal crit"),
        T("Healing Way", 3, "required", "+25% Healing Wave"),
        T("Nature's Swiftness", 1, "required", "emergency instant heal"),
    ], [], [{"level": 30, "milestone": "Stormstrike once 15 Enhancement points are spent"}, {"level": 34, "milestone": "Improved Stormstrike and Mental Quickness"}]),
    engine={"loop": "Stormstrike the tank's target -> 15 sec window of improved casting regen -> Healing Wave/Chain Heal -> return to melee to reopen.",
            "resource": "Intellect-driven pool, Mindfulness plus Improved Stormstrike regen.",
            "reinforcement": "Artisan's Precision for Stormstrike; Stoneform self cleanse.",
            "limits": "[Unknown] whether Improved Stormstrike stacks with Mindfulness. Time in melee costs reaction time; no Riptide."},
    advantage="[Interpretation] One gear set for healing and melee; regen that comes from attacking rather than drinking.",
    tradeoffs="Lower raw healing than 31+ Restoration; risky in hard dungeons.",
    effectiveness=eff(
        solo_leveling=(S, "melee with heals"), solo_elites=(M, "self heals"), sustained_grinding=(S, "regen from Stormstrike"),
        dungeons=(M, "healer for normal dungeons"), healing=(M, "no Riptide"), tanking=(NA, "none"),
        world_pvp=(M, "hybrid"), battlegrounds=(M, "hybrid"), exploration=(L, "nothing specific"),
        resource_efficiency=(S, "regen window"), survivability=(M, "self heals"), equipment_accessibility=(X, "Intellect gear is everywhere"),
    ),
    confidence={"documented": "high: talent text", "structural": "high: talent_check passes",
                "speculative": "medium: regen stacking untested"},
    professions=[
        {"name": "Tailoring", "primary": True, "kind": "crafting_convenience", "benefit": "Intellect cloth crafted for yourself."},
        {"name": "Enchanting", "primary": True, "kind": "profession_exclusive", "benefit": "Ring enchants; exclusivity [Unknown]."},
    ],
    equipment={"weapons": "Intellect staff or 2H mace.", "stats": "Intellect.", "essential": "Any Intellect two-hander.",
               "optional": "Hit.", "consumables": "Normal.", "affordable": "Quest staves.", "aspirational": "Dungeon staves."},
    blind_spot={"conventional": "Strength/Agility Enhancement or caster Resto.", "different": "Single stat for both.",
                "advantage_where": "Leveling dungeons.", "conventional_better_where": "Hard dungeons.",
                "similar_exists": "Mental Dexterity Enhancement guides likely exist [Unknown].",
                "why_overlooked": "Healers do not think to melee."},
    recommendation="Interesting from 34.",
    open_questions=["Do Mental Dexterity and Mental Quickness read total Intellect?"],
))

# ---------------------------------------------------------------- 006
builds.append(build(
    id="C1-SHA-006",
    name="Ankh Courier",
    archetype="world PvP escort and objective runner with Reincarnation as a scheduled commitment",
    environments=["world PvP", "battlegrounds", "exploration"],
    objective="Run objectives and protect lowbies in Ghost Wolf, carry a pocket defense of totems via Totemic Call, and commit harder only when Reincarnation is ready.",
    novelty={
        "classification": "genuine_new_discovery",
        "related_ids": ["CA-SHA-REINCARNATION", "CA-SHA-GHOSTWOLF-CARRIER", "H1-HUN-005"],
        "rationale": "Merges Ankh Gambit, Wolfline Courier and Ridgeline Overwatch.",
        "assessment": "No historical build uses Reincarnation timing or Ghost Wolf with indoor use as an objective engine.",
    },
    dream_units=[f"{PA}/candidates/0/2/idea/4", f"{PA}/candidates/0/2/idea/1", f"{PC}/candidates/0/2/idea/3"],
    why_claude_chose_it="Improved Reincarnation cuts 20 min, adds 4% health and 20% more health and mana on revival. Improved Ghost Wolf makes Ghost Wolf instant and indoor. Totemic Call brings Grounding, Tremor, Stoneskin and Earthbind to you while fleeing.",
    talents=talents([
        T("Improved Healing Wave", 5, "supporting", "faster heals"),
        T("Tidal Focus", 5, "supporting", "cheaper heals"),
        T("Improved Reincarnation", 2, "required", "shorter cooldown, more health"),
        T("Totemic Focus", 4, "supporting", "cheaper totems and Totemic Call"),
        T("Healing Focus", 3, "supporting", "heal while hit"),
        T("Tidal Mastery", 3, "supporting", "heal crit"),
        T("Healing Way", 3, "required", "Riptide prerequisite"),
        T("Nature's Swiftness", 1, "required", "instant heal"),
        T("Purification", 4, "supporting", "heal power"),
        T("Riptide", 1, "required", "instant HoT"),
        T("Earth's Grasp", 2, "required", "wider Earthbind"),
        T("Thundering Strikes", 5, "supporting", "crit"),
        T("Ancestral Knowledge", 1, "filler", "gate point"),
        T("Guardian Totems", 2, "required", "shorter Grounding cooldown"),
        T("Anticipation", 3, "supporting", "dodge"),
        T("Shamanistic Focus", 1, "supporting", "cheap shocks"),
        T("Elemental Weapons", 1, "filler", "gate point"),
        T("Improved Ghost Wolf", 2, "required", "instant indoor Ghost Wolf"),
        T("Toughness", 3, "supporting", "Stamina"),
    ], [], [{"level": 22, "milestone": "Totemic Call"}, {"level": 40, "milestone": "Riptide"}]),
    engine={"loop": "Ghost Wolf -> drop totems on the route -> Totemic Call pulls them to you -> Riptide -> Nature's Swiftness emergency.",
            "resource": "Reincarnation timer as the risk budget.",
            "reinforcement": "Stoneform, Riptide, Grounding.",
            "limits": "[Unknown] base Reincarnation cooldown."},
    advantage="[Interpretation] Better objective survival than a pure healer.",
    tradeoffs="Low damage.",
    effectiveness=eff(
        solo_leveling=(L, "slow"), solo_elites=(L, "low damage"), sustained_grinding=(L, "slow"),
        dungeons=(M, "Resto healer"), healing=(M, "31 Resto"), tanking=(NA, "none"),
        world_pvp=(S, "escort"), battlegrounds=(S, "flag runner"), exploration=(S, "Ghost Wolf indoors"),
        resource_efficiency=(M, "cheap heals"), survivability=(S, "Reincarnation and Riptide"), equipment_accessibility=(S, "healing gear"),
    ),
    confidence={"documented": "high: talents", "structural": "high: talent_check passes", "speculative": "medium"},
    professions=[
        {"name": "Leatherworking", "primary": True, "kind": "crafting_convenience", "benefit": "Saddles [Unknown]."},
        {"name": "Skinning", "primary": True, "kind": "economic", "benefit": "Feeds Leatherworking."},
    ],
    equipment={"weapons": "One-hand plus shield.", "stats": "Intellect, Stamina.", "essential": "Shield.",
               "optional": "Stamina.", "consumables": "Normal.", "affordable": "Quest gear.", "aspirational": "Dungeon blues."},
    blind_spot={"conventional": "Healer.", "different": "Runner.", "advantage_where": "Objectives.",
                "conventional_better_where": "Dungeons.", "similar_exists": "No search.", "why_overlooked": "Reincarnation seen as insurance."},
    recommendation="Interesting at 40.",
    open_questions=["Base Reincarnation cooldown in Forever?"],
))

# ---------------------------------------------------------------- 007
builds.append(build(
    id="C1-SHA-007",
    name="Totem Caravan Warden",
    archetype="totem-first dungeon healer whose camp follows the party",
    environments=["five-player dungeons", "solo questing"],
    objective="Heal dungeons mostly through 5-minute totems moved pull to pull with Totemic Call, with Mana Tide and Riptide as the active layer.",
    novelty={
        "classification": "meaningful_variant",
        "related_ids": ["CA-SHA-RESTO-RIPTIDE", "H1-SHA-004"],
        "rationale": "Totemic Call as the healer's camp mover.",
        "assessment": "Merges Totem-Caravan Shepherd and Ironclad Second.",
    },
    dream_units=[f"{PC}/candidates/0/0/idea/1", f"{PC}/candidates/0/1/idea/2"],
    why_claude_chose_it="Restorative Totems, Totemic Focus and Totemic Call make the camp portable.",
    talents=talents([
        T("Improved Healing Wave", 5, "supporting", "faster heals"),
        T("Tidal Focus", 5, "required", "cheaper heals"),
        T("Totemic Focus", 5, "required", "cheaper totems and Call"),
        T("Mindfulness", 3, "required", "regen"),
        T("Healing Focus", 2, "supporting", "heal while hit"),
        T("Ancestral Healing", 3, "required", "armor on crit"),
        T("Restorative Totems", 5, "required", "Healing Stream +50%"),
        T("Mana Tide Totem", 1, "required", "group mana"),
        T("Healing Way", 3, "required", "Riptide prerequisite"),
        T("Purification", 1, "filler", "gate point"),
        T("Riptide", 1, "required", "instant HoT"),
        T("Nature's Swiftness", 1, "required", "emergency"),
        T("Earth's Grasp", 2, "supporting", "Stoneclaw decoy"),
        T("Ancestral Knowledge", 5, "supporting", "Intellect"),
        T("Thundering Strikes", 3, "supporting", "heal crit [Unknown scope]"),
        T("Guardian Totems", 2, "required", "Stoneskin"),
        T("Anticipation", 3, "filler", "dodge"),
        T("Shamanistic Focus", 1, "filler", "cheap shocks"),
    ], [], [{"level": 22, "milestone": "Totemic Call"}, {"level": 40, "milestone": "Riptide"}]),
    engine={"loop": "Call of the Spirits -> heal -> Totemic Call when moving.", "resource": "Mana Tide.",
            "reinforcement": "Restorative Totems.", "limits": "Totem timers."},
    advantage="[Interpretation] Fewer recasts.", tradeoffs="Conventional at heart.",
    effectiveness=eff(
        solo_leveling=(L, "slow"), solo_elites=(L, "slow"), sustained_grinding=(L, "slow"),
        dungeons=(S, "healer"), healing=(S, "Resto"), tanking=(NA, "none"),
        world_pvp=(L, "none"), battlegrounds=(M, "healer"), exploration=(L, "none"),
        resource_efficiency=(S, "Mana Tide"), survivability=(M, "heals"), equipment_accessibility=(S, "healing gear"),
    ),
    confidence={"documented": "high", "structural": "high: talent_check passes", "speculative": "medium"},
    professions=[
        {"name": "Alchemy", "primary": True, "kind": "profession_exclusive", "benefit": "Philosopher's Stone [Unknown]."},
        {"name": "Herbalism", "primary": True, "kind": "economic", "benefit": "Feeds Alchemy."},
    ],
    equipment={"weapons": "One-hand plus shield.", "stats": "Intellect, healing.", "essential": "None.",
               "optional": "None.", "consumables": "Normal.", "affordable": "Quest gear.", "aspirational": "Dungeon blues."},
    blind_spot={"conventional": "Resto.", "different": "Camp moves.", "advantage_where": "Dungeons.",
                "conventional_better_where": "None.", "similar_exists": "No search.", "why_overlooked": "Call is new."},
    recommendation="From 40.",
    open_questions=["Does Totemic Call keep duration?"],
))

out = {"stream": "shaman", "agent_model": MODEL, "builds": builds, "convergence": [], "fragments": [],
       "active_character_notes": ""}
(MISSION / "synthesis/builds_shaman.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
