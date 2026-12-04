import json
from pathlib import Path

MISSION = Path("/run/host/run/media/system/tallgeese/dev/howldream-claude/dogfood/wow-forever-claude-2026-12-02")
F = MISSION / "synthesis/builds_shaman.json"
d = json.loads(F.read_text())
B = {b["id"]: b for b in d["builds"]}
PA = "hd-20261203-040541-162b7709f672"
PC = "hd-20261203-205522-c65cf4cd40e9"

# ---------------- 004
b = B["C1-SHA-004"]
b["novelty"]["assessment"] = ("H1-SHA-002 and H2P-SHA-001 turn incoming hits into mana through Water Shield, with Rockbiter or Maelstrom melee as the "
    "damage. Water Shield's own text says only one Elemental Shield can be active, so this build gives the battery up on purpose and keeps "
    "Lightning Shield: hits become damage, and the shaman is a caster who refuses to kite, not a melee tank. Merges Phase C Unflinching "
    "Thunderwell with the orb half of Thornwire Fence and Thunderhide Mentor (their Stormstrike-reset half lives in C1-SHA-003).")
b["why_claude_chose_it"] = ("Every caster guide says kite. Forever gives a shaman two separate 70% pushback guards: Eye of the Storm 3/3 for Lightning "
    "Bolt and Chain Lightning, and Healing Focus 3/3 for heals. Add Shamanistic Focus (-45% Lightning Shield cost), Improved Lightning Shield "
    "(+15% orb damage), a shield for armor, Stoneskin with Guardian Totems, and Stoneform's 10% physical reduction, and a caster can stand "
    "inside an elite's swing range and keep casting at full length. Elemental Alacrity shortens Lightning Bolt to 2 sec. Mindfulness keeps "
    "regen running through continuous casting. The assumption challenged is that a caster must kite or be peeled; this is the user's "
    "melee/caster interaction from the caster side, useful in caves, ships and indoor quest spots where kiting is impossible.")
b["engine"] = {
    "loop": "Lightning Shield, Stoneskin and Searing down before the pull -> Flame Shock to pull -> let the elite reach you -> hard-cast Lightning Bolt (2 sec) back to back while orbs discharge on its hits -> Healing Wave at about half health -> refresh Lightning Shield when orbs run out -> Stoneform on the elite's burst or a poison/bleed.",
    "resource": "Mana from Mindfulness (50% regen while casting) plus Convection on bolts and Shamanistic Focus on shield refreshes; Elemental Focus clearcasts. No Water Shield battery: that is the price of the orbs.",
    "reinforcement": "Two independent pushback guards cover both halves of the rotation; Anticipation and the shield reduce how often orbs are spent; Elemental Warding cuts damage from caster elites; Artisan's Precision and Tidal Focus's hit text help bolts land.",
    "limits": "[Unknown] Lightning Shield orb count, damage and whether orbs fire on blocked hits. Mana runs out faster than in a Water Shield build. Very hard-hitting elites still win a straight trade; Stoneform is a 3 min cooldown. Interesting but likely limited to mid-difficulty elites and cramped spaces.",
}
b["advantage"] = "[Interpretation] In cramped spaces (caves, ships, indoor quest rooms) where a kiting caster has nowhere to go, it keeps full-length casts and adds passive orb damage. It also beats melee gankers who expect a caster to panic."
b["tradeoffs"] = "Lower sustained mana than the Water Shield battery builds; lower damage than 31+ Elemental (no Lightning Overload or Elemental Fury). No group role. Interesting but likely limited."
b["effectiveness"]["solo_elites"] = {"rating": "Moderate potential", "reason": "stand-and-cast with pushback guards; limited by mana"}
b["professions"] = [
    {"name": "Blacksmithing", "primary": True, "kind": "crafting_convenience", "benefit": "Crafted mail and shields at your level; any portable repair or belt-buckle socket in Forever is [Unknown]."},
    {"name": "Mining", "primary": True, "kind": "economic", "benefit": "Feeds Blacksmithing and sells well."},
]
b["equipment"] = {"weapons": "One-hand mace with Flametongue plus shield.", "stats": "Intellect, spell damage, Stamina; armor from the shield.",
                  "essential": "Any shield.", "optional": "Spell damage gear for orbs and bolts if orbs scale [Unknown].",
                  "consumables": "Normal mana potions.", "affordable": "Quest mail and shields.", "aspirational": "Spell damage dungeon blues."}
b["blind_spot"] = {"conventional": "Kiting Elemental with Frost Shock and range.",
                   "different": "Chooses melee range and relies on pushback immunity plus reactive orbs.",
                   "advantage_where": "Caves, indoor quests, ganks by melee classes.",
                   "conventional_better_where": "Open ground and mana-heavy long sessions.",
                   "similar_exists": "Shield caster ideas exist in the catalog only as Water Shield mana builds. No search performed.",
                   "why_overlooked": "Eye of the Storm and Healing Focus are seen as filler, not as a role."}
b["recommendation"] = "Becomes itself at about 30 once Eye of the Storm, Healing Focus and Shamanistic Focus are all in. Worth playing if Lightning Shield orbs hold up in a test against a melee elite."
b["open_questions"] = ["How many Lightning Shield orbs are there, and do they fire on blocked or dodged hits?",
                       "Does Lightning Shield orb damage scale with spell damage?"]

# ---------------- 005
b = B["C1-SHA-005"]
b["novelty"]["assessment"] = ("H1-SHA-002's combat medic spent Maelstrom on instant heals, which Forever disallows (Maelstrom Weapon is Lightning Bolt only). "
    "Here the melee half pays the healer half in mana through Improved Stormstrike's 15 sec casting-regen window, and one stat (Intellect) "
    "feeds pool, Attack Power and healing. Merges Phase C Single-Ledger Farseer, Lodestone Savant and Stormtap Field Medic. "
    "Unlike CA-SHA-ENH-2H-STORMSTRIKE it has no Windfury/Maelstrom focus, and unlike CA-SHA-RESTO-RIPTIDE it does not stand back.")
b["why_claude_chose_it"] = ("The user wants healing and dungeons but not conventional Enhancement. Mental Dexterity gives Attack Power equal to 100% of "
    "Intellect, Mental Quickness gives spell damage and healing up to 30% of Intellect, and Ancestral Knowledge raises Intellect by 10%. "
    "So a healer's gear is also a melee set, which matters for accessible equipment. Improved Stormstrike 2/2 grants 50% mana regen while "
    "casting for 15 sec on every Stormstrike, on top of Mindfulness. The healer hits the tank's target to open a regen window, then heals "
    "inside it. The assumption challenged is that a melee shaman's mana loop must run through Maelstrom or Water Shield.")
b["engine"] = {
    "loop": "Pull: Stormstrike the tank's target (8 sec cooldown) -> 15 sec window of extra casting regen -> Healing Wave or Chain Heal on the tank; heal crits put +25% armor on the tank (Ancestral Healing) -> step back in and Stormstrike to reopen. Emergencies: Nature's Swiftness Healing Wave. Solo: Stormstrike plus shocks with Healing Wave between fights.",
    "resource": "Intellect-sized mana pool; Mindfulness and Improved Stormstrike stack [Unknown] for regen while casting; Tidal Focus on heals.",
    "reinforcement": "Artisan's Precision helps Stormstrike land; Stoneform self-cleanses so no heal is spent on yourself; Healing Focus protects heals when adds hit you in melee.",
    "limits": "[Unknown] whether Improved Stormstrike regen stacks with Mindfulness. No Riptide or Purification, so raw healing is lower than deep Restoration. Melee positioning costs reaction time on spikes; hard dungeons may punish it.",
}
b["advantage"] = "[Interpretation] One gear set does both jobs and mana comes from hitting instead of drinking, so it levels well and can heal normal five-player dungeons without a separate set."
b["tradeoffs"] = "Weaker raw healing than a 31+ Restoration healer; weaker damage than full Enhancement. It is a generalist that is good in normal dungeons and on the way to 60, not an endgame specialist."
b["professions"] = [
    {"name": "Tailoring", "primary": True, "kind": "crafting_convenience", "benefit": "Intellect cloth pieces for yourself; embroidery exclusivity is [Unknown]."},
    {"name": "Enchanting", "primary": True, "kind": "profession_exclusive", "benefit": "Ring enchants on your own rings; enchanter-only in Forever is [Unknown]."},
]
b["equipment"] = {"weapons": "Intellect staff or two-handed mace with Rockbiter or Flametongue.",
                  "stats": "Intellect first; Stamina; hit.",
                  "essential": "Any Intellect two-hander.", "optional": "Healing gear doubles as melee gear.",
                  "consumables": "Normal mana potions.", "affordable": "Quest and vendor caster staves.",
                  "aspirational": "Dungeon caster staves."}
b["blind_spot"] = {"conventional": "Strength/Agility Enhancement or standing-back Restoration.",
                   "different": "One stat and one gear set; melee is the mana source for heals.",
                   "advantage_where": "Leveling and normal dungeons, battlegrounds as a hybrid.",
                   "conventional_better_where": "Hard dungeons that need maximal healing.",
                   "similar_exists": "Forever Enhancement players may already gear Intellect for Mental Dexterity [Unknown]; the melee-healer use is less likely to be common. No search performed.",
                   "why_overlooked": "Healers rarely think of melee as a mana tap."}
b["recommendation"] = "Turns on at about 34 with Improved Stormstrike and Mental Quickness. Worth playing if a normal dungeon run shows the regen window covers the healing cost."
b["open_questions"] = ["Do Mental Dexterity and Mental Quickness both read total Intellect, including Ancestral Knowledge?",
                       "Does Improved Stormstrike's regen stack with Mindfulness?",
                       "Does Thundering Strikes' 'all spells' crit apply to heals?"]

# ---------------- 006
b = B["C1-SHA-006"]
b["novelty"]["assessment"] = ("Merges Phase A Ankh Gambit (Reincarnation as a scheduled resource, curator-rated genuinely new) and Wolfline Courier "
    "(Ghost Wolf objective runner) with Phase C Ridgeline Overwatch (lowbie escort on a PvP realm). Wolfline's 'project totems backwards' is "
    "replaced by the legal opposite: totems dropped along the route are reeled to you with Totemic Call when you are caught. No historical "
    "build uses Reincarnation timing, indoor Ghost Wolf or escort play; H1-HUN-005 is a hunter carrier idea.")
b["why_claude_chose_it"] = ("Howl Stray is on a US PvP realm. Improved Reincarnation 2/2 cuts 20 min from Reincarnation's cooldown, adds 4% health and "
    "20% more health and mana on revival, which makes a death a planned event: commit to a defense or a flag run when it is ready, play "
    "evasive when it is not. Improved Ghost Wolf 2/2 makes Ghost Wolf instant and usable indoors, so the shaman can intercept or escape "
    "inside buildings and caves. Totemic Call gives a pocket defense: Grounding (shorter with Guardian Totems), Earthbind (wider with "
    "Earth's Grasp) and Stoneskin dropped where you stood come back to your feet in one cast if they are still alive. 31 Restoration gives "
    "Riptide and Nature's Swiftness for others. The assumption challenged is that world PvP value is kills.")
b["engine"] = {
    "loop": "Escort: scout with Far Sight (in the spellbook; whether it reveals players is [Unknown]) -> drop Grounding/Tremor/Earthbind/Stoneskin at the lowbies' work spot -> Riptide the exposed player, Healing Wave between -> on a gank: instant Ghost Wolf to intercept, Totemic Call to bring the defense to the fight, fresh Earthbind, Nature's Swiftness Healing Wave. Flag or node: run in Ghost Wolf, drop Earthbind behind, Totemic Call the set to you at the next choke. Commit fully when Reincarnation is up; otherwise disengage.",
    "resource": "Reincarnation's cooldown is the risk budget; Nature's Swiftness (3 min) is the one-shot save; Totemic Focus keeps totem and Call mana low.",
    "reinforcement": "Stoneform answers rogue openers and poisons; Improved Reincarnation's 4% health is always on; Riptide is instant and castable while moving.",
    "limits": "[Unknown] Reincarnation's base cooldown in Forever and whether it needs an Ankh reagent. Damage is low; it protects rather than kills. Totemic Call only helps if totems survive.",
}
b["advantage"] = "[Interpretation] Better at keeping third parties alive and objectives moving than a damage spec, and more mobile than a standard healer because Ghost Wolf works indoors and is instant."
b["tradeoffs"] = "Low damage, slow solo leveling. The Reincarnation framing is a habit, not a power gain: its value depends on the player choosing to commit when the timer is ready."
b["professions"] = [
    {"name": "Engineering", "primary": True, "kind": "profession_exclusive", "benefit": "Engineer-only nets and devices for one more stop on a chaser; Forever devices are [Unknown]."},
    {"name": "Mining", "primary": True, "kind": "economic", "benefit": "Feeds Engineering; Find Treasure fits exploration."},
]
b["equipment"] = {"weapons": "One-hand mace plus shield.", "stats": "Intellect, healing, Stamina.", "essential": "Shield.",
                  "optional": "Stamina for surviving the opener.", "consumables": "Normal; Stoneform covers poisons.",
                  "affordable": "Quest mail and healing gear.", "aspirational": "Healing dungeon blues."}
b["blind_spot"] = {"conventional": "Restoration healer that stays with the group, or Enhancement ganker.",
                   "different": "Protection of others through movement and a portable totem defense, with death timing planned.",
                   "advantage_where": "Contested quest zones, flag runs, node defense.",
                   "conventional_better_where": "Dungeons and any fight that needs damage.",
                   "similar_exists": "Not in the catalog. No search performed.",
                   "why_overlooked": "Reincarnation is treated as insurance rather than a schedule, and Totemic Call is new."}
b["recommendation"] = "Usable from 22 (Totemic Call) as a habit; becomes distinct at 40 with Riptide and Nature's Swiftness. Worth playing if world PvP on the realm is active in leveling zones."
b["open_questions"] = ["What is Reincarnation's base cooldown and reagent in Forever?", "Does Far Sight exist and show players?",
                       "Does Totemic Call move totems that are out of line of sight?"]

# ---------------- 007
b = B["C1-SHA-007"]
b["novelty"]["rationale"] = "A Restoration healer whose main healing is a 5-minute totem camp that moves with the party through Totemic Call, plus crit-to-armor on the tank."
b["novelty"]["assessment"] = ("Conventional Resto (CA-SHA-RESTO-RIPTIDE) re-drops totems each pull and leans on Chain Heal. H1-SHA-004 projected "
    "defensive totems onto allies, now impossible. Here Healing Stream (+50% with Restorative Totems) and Mana Spring stay up 5 min and "
    "Totemic Call teleports the camp to the healer after each move, so totem upkeep becomes one discounted cast instead of four. Merges "
    "Phase C Totem-Caravan Shepherd (escort camp) and Ironclad Second (heal crits as armor uptime). Honest label: a meaningful variant of "
    "Restoration, not a new engine.")
b["why_claude_chose_it"] = ("The user asked about dungeon healing, emergency group support and Totemic Call. Forever's lasting totems last 5 min, "
    "Healing Stream and Mana Spring 1 min [Documented, client notes]; Totemic Call (30 sec cooldown) brings all of them to you. With "
    "Totemic Focus discounting 'spells that summon or move' totems, the camp follows the party for one cheap cast per pull. Mana Tide "
    "(88 mana every 3 sec for 12 sec to the group) is the emergency for everyone. Ancestral Healing puts +25% armor on a crit-healed tank. "
    "Earth's Grasp makes Stoneclaw a sturdier decoy when a lowbie or the healer gets aggro.")
b["engine"] = {
    "loop": "Before the first pull: Call of the Spirits (four totems in one 3 sec cast). Each pull: Riptide on the tank, Healing Wave/Chain Heal; heal crits add armor. After the pull, move up and cast Totemic Call instead of re-dropping. Re-drop Healing Stream and Mana Spring each minute. Mana Tide on the hardest pull; Stoneclaw as a decoy; Nature's Swiftness for an emergency.",
    "resource": "Mana Spring (+25%) and Mana Tide; totem upkeep cut by Totemic Focus and Totemic Call.",
    "reinforcement": "Stoneform self-cleanse; Healing Focus when adds hit the healer; Guardian Totems for Stoneskin on melee packs.",
    "limits": "[Unknown] whether Totemic Call keeps remaining duration. Healing Stream and Mana Spring are only 1 min, so the camp still needs recasts. Conventional at heart: its gain is fewer GCDs on upkeep, not a new healing source.",
}
b["advantage"] = "[Interpretation] Fewer GCDs spent on totems in long dungeons, so more on heals; Mana Tide and crit armor add emergency group support."
b["tradeoffs"] = "Little solo power. It is closer to standard Restoration than the other builds; included because the user asked for dungeon healing with Totemic Call."
b["professions"] = [
    {"name": "Alchemy", "primary": True, "kind": "profession_exclusive", "benefit": "Philosopher's Stone (alchemist-only by analogy; Forever [Unknown]) and Mixology for longer elixirs."},
    {"name": "Herbalism", "primary": True, "kind": "economic", "benefit": "Feeds Alchemy."},
]
b["equipment"] = {"weapons": "One-hand mace plus shield.", "stats": "Intellect, healing, Stamina.",
                  "essential": "Nothing rare.", "optional": "Healing crit gear for Ancestral Healing armor.",
                  "consumables": "Normal mana potions.", "affordable": "Quest and dungeon healing gear.", "aspirational": "Healing dungeon blues."}
b["blind_spot"] = {"conventional": "Standard Restoration that re-drops totems every pull.",
                   "different": "Camp is moved, not rebuilt.", "advantage_where": "Long linear dungeons and escorts of lowbies.",
                   "conventional_better_where": "Short fights where totems are rarely needed.",
                   "similar_exists": "Not in the catalog. No search performed.",
                   "why_overlooked": "Totemic Call is a renamed and reversed spell from 2 Nov."}
b["recommendation"] = "Starts at 22 with Totemic Call; full at 40 with Riptide and Mana Tide. Worth playing as Howl Stray's dungeon healer."
b["open_questions"] = ["Does Totemic Call keep remaining duration?", "Does Mana Tide restore the caster's own mana?",
                       "Does Thundering Strikes' crit apply to heals?"]

# ---------------- 003 and 002 extra polish
B["C1-SHA-002"]["advantage"] = ("[Interpretation] Sustain on long elite fights where conventional Enhancement must stop and drink: nearly every GCD is a heal, "
    "while damage comes from totems, a long Flame Shock and Fire Nova around the totem at your feet.")

d["convergence"] = [
    {"dream_unit_ids": [f"{PA}/baseline/0/0/idea/1", f"{PA}/baseline/0/1/idea/1", f"{PA}/candidates/0/0/idea/0"],
     "historical_ids": ["H2P-SHA-002", "H2P-SHA-001"],
     "note": "Stormglass Conduit, Storm Battery and Static Tide are the Water Shield crit battery (spell crits pop globes for 2% max mana). Static Tide's heal-funding twist is a meaningful variant, but the engine is H2P-SHA-002. Not published."},
    {"dream_unit_ids": [f"{PA}/baseline/0/0/idea/3", f"{PA}/baseline/0/1/idea/4", f"{PA}/candidates/0/0/idea/2", f"{PA}/candidates/0/0/idea/3"],
     "historical_ids": ["H1-SHA-002"],
     "note": "Bedrock Bulwark, Stonewall Penitent, Undertow Brawler and Bedrock Warden are the Rockbiter 1H+shield mana-when-struck off-tank. Not published; C1-SHA-004 keeps the 'being hit is fuel' idea with Lightning Shield damage instead."},
    {"dream_unit_ids": [f"{PA}/baseline/0/1/idea/3", f"{PA}/candidates/0/0/idea/4"],
     "historical_ids": ["H1-SHA-001", "H2P-SHA-001"],
     "note": "Thunderhammer Thane and Thunderhead Conduit are the Elemental Devastation spell-crit to melee-crit weave. Not published."},
    {"dream_unit_ids": [f"{PA}/candidates/0/1/idea/4", f"{PA}/candidates/0/2/idea/3"],
     "historical_ids": ["H1-PAL-003", "H1-PRI-006"],
     "note": "Campfire Quartermaster and Philter Circuit apply the consumable-cadence healer to Shaman. Not published."},
    {"dream_unit_ids": [f"{PA}/baseline/0/0/idea/0", f"{PA}/baseline/0/1/idea/0", f"{PA}/baseline/0/0/idea/2", f"{PA}/candidates/0/2/idea/0", f"{PC}/baseline/0/0/idea/0"],
     "historical_ids": [],
     "note": "Tidecaller Warden/Bulwark, Riptide Relay Warden, Ironhorn Stormcleaver and Beastmark Stalker are conventional Riptide Resto or 2H Stormstrike Enhancement, which the user wants alternatives to. Not published."},
]
d["fragments"] = [
    {"source": f"{PA}/baseline/0/0/idea/4", "idea": "Totem Cartographer: relocate placed totems onto chokes at range.",
     "structural_reason": "Totemic Projection no longer exists; Totemic Call only teleports totems to the shaman. Earth Shield does not exist.",
     "legal_alternative": "C1-SHA-001"},
    {"source": f"{PA}/baseline/0/1/idea/2", "idea": "Ley-Line Warden: projection-based totem relocation with Recall refunds.",
     "structural_reason": "Same Projection dependency; several named talents do not exist.", "legal_alternative": "C1-SHA-001"},
    {"source": f"{PA}/candidates/0/0/idea/1", "idea": "Ley Surveyor: projection relocation economy for node control.",
     "structural_reason": "Projection gone; Earth Shield nonexistent.", "legal_alternative": "C1-SHA-001"},
    {"source": f"{PA}/candidates/0/1/idea/0", "idea": "Gearbreak Tinker: Earthbind plus Engineering nets and grenades as a lockdown zone.",
     "structural_reason": "Nature's Guidance and Shield Specialization are not Forever talents; the totem part needs no Projection, and its lockdown role is absorbed by Earthbound plus remote Fire Nova.",
     "legal_alternative": "C1-SHA-001"},
    {"source": f"{PA}/candidates/0/2/idea/1", "idea": "Wolfline Courier: project totems backwards while fleeing.",
     "structural_reason": "Totems cannot be projected; they can be dropped at your feet and later reeled to you with Totemic Call. Earth Shield and Shield Specialization do not exist.",
     "legal_alternative": "C1-SHA-006"},
    {"source": f"{PA}/candidates/0/0/idea/2", "idea": "Undertow Brawler: spend Maelstrom stacks on instant self-heals.",
     "structural_reason": "Maelstrom Weapon affects Lightning Bolt only.", "legal_alternative": "C1-SHA-005"},
    {"source": f"{PA}/candidates/0/1/idea/3", "idea": "Glacial Wayfarer: Frostbrand 2H slow-kite melee with Earth's Grasp Earthbind and Ghost Wolf.",
     "structural_reason": "Legal, but a meaningful variant of the H1-SHA-003 kiter without a distinct engine; not published.",
     "legal_alternative": "none"},
    {"source": f"{PC}/candidates/0/0/idea/3", "idea": "Root-Pulse Node Anchor: time fresh Earthbind casts as a root pulse on a node, Riptide as a triage tag.",
     "structural_reason": "Legal; folded in. The recast-timed Earthbound root is part of C1-SHA-001 and C1-SHA-006. Earthbind's cooldown is [Unknown].",
     "legal_alternative": "C1-SHA-001"},
    {"source": f"{PA}/candidates/0/1/idea/2", "idea": "Silencer's Bulwark with Elemental Mastery and Shield Specialization.",
     "structural_reason": "Neither talent exists in Forever; the denial engine survives through Reverberation, Purge, Grounding and Improved Stormstrike resets.",
     "legal_alternative": "C1-SHA-003"},
    {"source": "Earth Shield (several Phase A units)", "idea": "Earth Shield on the tank or self.",
     "structural_reason": "Earth Shield does not exist for Forever Shaman.", "legal_alternative": "none"},
]
d["active_character_notes"] = (
    "Howl Stray (Dwarf Shaman, US PvP realm). Top recommendation: C1-SHA-001 Reel-Line Kiln. It is the most mechanically new, plays "
    "nothing like conventional Enhancement, uses the reworked Totemic Call and the new totem-centred Fire Nova, and works for solo "
    "questing, grinding and world PvP; its one risky assumption (mobs following a called Stoneclaw) can be tested at level 22, and the "
    "Earthbound plus remote Fire Nova half works even if that fails. For dungeons and healing, pair it with a second spec: "
    "C1-SHA-005 Single-Ledger Field Medic if Howl Stray wants one gear set for leveling and healing, or C1-SHA-007 for a straighter "
    "dungeon healer. For battlegrounds, C1-SHA-003 is the strongest PvP idea if Earth Shock interrupts in Forever. "
    "Historical options judged fairly: H1-SHA-001, H1-SHA-003, H1-SHA-004 and H1-SHA-005 all depend on Totemic Projection (and H1-SHA-004 on "
    "Earth Shield) and are broken as written. H1-SHA-002's Maelstrom heals are invalid, but its Rockbiter shield plus Water Shield core is "
    "still legal and remains the best off-tank option. H2P-SHA-002's Water Shield crit battery is legal minus Projection and is the best "
    "conventional-adjacent Elemental/Restoration choice; several Claude dreams rediscovered it independently, which suggests it is robust.")

F.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
