"""Generate Phase A (blind) HowlDream exploration requests for the Claude Opus mission.

Phase A deliberately withholds every historical build name and engine. It supplies only
documented WoW Forever mechanics (from the Mission I grounding reference and the
Hydrogen Mission II v2 grounding corrections) and the player's stated preferences.
"""

import json
import sys
from pathlib import Path

OUT = Path(sys.argv[1])

SCOPE = (
    "World of Warcraft: Forever, US PvP realm, Alliance (Human, Dwarf, Gnome, Night Elf), "
    "level 60 cap, 51 talent points with tier milestones at 11/16/21/31 points, dual spec at 40, "
    "max two primary professions plus all secondary skills. Skyborne is excluded entirely. "
    "Environments: solo questing, exploration, solo elites, five-player dungeons, battlegrounds, "
    "world PvP. NOT raids or parses."
)

SYSTEMS = (
    "Documented Forever systems: weapon-skill and resistance racials removed. Human: Will to "
    "Survive (stun break), Perception, Ruthless (+1% crit), The Human Spirit (+10% Spirit). Dwarf: "
    "Stoneform (cleanse bleed/poison/disease, -10% physical damage 8s), Find Treasure, Artisan's "
    "Precision (+1% hit), Big Game Hunter (+5% vs beasts). Gnome: Escape Artist, Eureka! (8s: "
    "non-periodic damage/heal abilities cost 10% less and do 10% more), Expansive Mind (+5% max "
    "mana/rage/energy), Engineering Specialization. Night Elf: Elune's Light (+10% crit 15s), "
    "Shadowmeld usable in combat to drop aggro, Quickness (+1% dodge, +2% move speed), Wisp Spirit. "
    "Stamina gives 15 HP per point above 20; food, bandage, potion healing and drink mana +25%. "
    "Collaborative camping: professions add campfire upgrades. Profession notes: First Aid makes "
    "basic healing potions and cleanse curatives; Alchemy Mixology and an upgradeable "
    "Philosopher's Stone; Enchanting ring enchants; Engineering tinkers and gadgets; Leatherworking "
    "temporary bracer kits and speed saddles; Tailoring cloak embroidery and Cloth Scavenging; "
    "Blacksmithing belt buckles and portable repair. Purchasable consumables usually do not "
    "require the crafting profession to use."
)

WARLOCK = (
    "Warlock (Human or Gnome): Banes (Bane of Agony, Bane of Doom, Bane of Havoc) occupy a slot "
    "separate from Curses (Elements, Recklessness, Weakness, Exhaustion, Tongues), so one Bane and "
    "one Curse coexist. Life Tap scales with Spirit. Dark Pact drains pet mana. Affliction: "
    "Suppression, Nightfall, Soul Siphon (Drain Life/Drain Soul/Wrack scale with active Corruption, "
    "Siphon Life, Bane of Agony), capstone Wrack (channel that accelerates active DoTs). "
    "Demonology: Demonic Energies (pet healed by a share of your spell damage; Life Tap mana also "
    "granted to the demon, exact value uncertain), Fel Domination, Master Summoner, Unholy Power, "
    "Demonic Sacrifice, Soul Link, Master Demonologist, Decimation (cheap fast Soul Fire under 35%), "
    "capstone Demonic Pact (reported to keep a Demonic Sacrifice buff while a different demon is "
    "summoned). Destruction: Conflagrate no longer needs Shadowburn; Conflagrate buffs Shadow "
    "damage +4% for 20s, Shadowburn buffs Fire damage +4% for 20s; Intensity works with "
    "Incinerate; capstone Incinerate/Shadow and Flame."
)

PRIEST = (
    "Priest (any Alliance race): Fear Ward and Devouring Plague baseline at 20, Divine Spirit "
    "baseline at 30, Shadow Word: Death baseline at 32, buffed Fade, Prayer of Healing hits party "
    "and pets. Night Elf priests keep Starshards (Arcane channel/DoT) and Elune's Grace. "
    "Discipline: Penance (channeled multi-hit heal or damage), Power in Light (Smite and Penance "
    "+10% damage vs targets with Holy Fire or Shadow Word: Pain), Twin Disciplines (instant spell "
    "damage and healing), Silent Resolve, Soul Warding, Divine Aegis. Holy: Litany of Light "
    "(healing spell refunds 5/10% base mana if the previous heal was a different spell), Holy "
    "Binding, Binding Heal, Prayer of Mending, Searing Light (Holy Nova synergy), Spirit of "
    "Redemption. Shadow: Shadowform (-50% Shadow spell mana cost, 200% crit damage including "
    "DoTs, allows non-healing utility), Dark Inspiration (Mind Blast and full Mind Flay grant party "
    "Spirit), Early Demise, Improved Mind Flay, Devouring Contagion, Shadow Focus."
)

SHAMAN = (
    "Shaman (Dwarf only for Alliance): totems last 5 minutes with 1s GCD, Call of the Elements/"
    "Ancestors/Spirits at 20/30/40 drop four saved totems, Totemic Projection relocates totems 30 "
    "yards, Totemic Recall refunds mana; buff totems are raid-wide. Weapon imbues last 60 minutes "
    "and stack with sharpening stones and oils; personal Windfury stacks with Windfury Totem. "
    "Restoration: Water Shield (talent, about 10 points deep: globes restore 2% max mana when struck "
    "or when your spells crit), Earth Shield, Tidal Focus, Chain Heal, capstone Riptide (instant "
    "heal plus HoT that boosts the next Chain Heal 25%). Elemental: Call of Thunder, Lightning "
    "Overload, Lightning Mastery, Elemental Devastation (spell crits raise melee crit/attack "
    "speed), no Lava Burst. Enhancement: two-handers, Thundering Strikes, Toughness, Stormstrike, "
    "Spirit Weapons, Rage of the Farseer, Maelstrom Weapon (melee hits stack; reduces Lightning "
    "Bolt cast time and mana cost; exact affected spell list must be verified), Rockbiter shield "
    "off-tanking in dungeons. Shaman dual wield availability in Forever is unverified: do not rely "
    "on it."
)

OTHERS = (
    "Rogue (all four races): Shank baseline at 24 (off-hand 5-energy strike that cannot miss and "
    "refunds energy), poisons scale with attack power and can crit, one-hand axes usable, Sap does "
    "not break stealth. Talents named in sources: Venom, Blood Splatter, Vigor, Seal Fate, "
    "Mutilate, Efficient Strikes, Deflection/Riposte, Lightning Reflexes, Endurance, Hack and "
    "Slash, Flash of Steel, Adrenaline Rush, Setup, Dirty Tricks, Ghostly Strike, Boot Knife, "
    "Hemorrhage, Preparation, Death Mark (tree placement and mutual reachability of these must be "
    "verified). Mage (Human, Gnome): Comprehension secondary skill at level 6 deciphers scrolls "
    "into one-hour weapon imbues (Imbue Striking fires Arcane Missiles, Frost, Flame, Quickening), "
    "Imbue Blade weapon transformations (e.g. Coldflame Saber: spell power and +98 Fire on melee "
    "vs frozen targets), familiars; Frostfire Bolt baseline at 40; Wand Specialization, Arcane "
    "Concentration, Master of Elements, Arcane Blast stacks, Heating Up, Fingers of Frost (shares "
    "proc with Frostbite), Ice Lance, Shatter. Druid (Night Elf): potions, racials and door/NPC "
    "interaction work in forms; forms immune to disarm; weapon procs work in form; Eclipse, Moonkin, "
    "Insect Swarm at 16, Dreamstate, Overgrowth, Shifting Power, Primal Bite, Lacerate, Swiftmend, "
    "Wild Growth, Bloom. Paladin (Human, Dwarf): Holy Strike, Seal of Fury, Judgement does not "
    "consume seals, Consecration baseline, Holy Shock 21-point Holy, Shieldsworn blocks spells for "
    "mana, Champion of the Light, Judgement of Command triggers on-hit effects. Hunter (Human, Dwarf, "
    "Night Elf): Aimed Shot baseline, Summon Hawk, Lone Wolf, Survival melee/bleed/trap rework. "
    "Warrior: normalized rage, Victory Rush and Tactical Mastery baseline, Weaponmaster, Bloodthrill."
)

PREFS = (
    "Player values: mechanical depth, rare or unusual race/class pairs, meaningful solo play, "
    "five-player dungeons, healing and group utility, battlegrounds and world PvP, resource "
    "management, exploration, engineering/hacking flavor, accessible equipment. A character must "
    "be interesting to play, not just unusual on paper."
)

OUTPUT_RULES = (
    "Each IDEA line must name: a short build name, race, class, talent split as tree points "
    "summing to exactly 51 (or say 'allocation unverified'), the three to five defining talents, "
    "the core combat loop, the resource engine, the racial contribution, two primary professions "
    "with the specific profession-only advantage, weapon style, intended environment, and the "
    "conventional assumption it challenges. Follow each IDEA with ASSUMPTION lines for unverified "
    "mechanics, interactions, and trade-offs. Never invent damage numbers, DPS, or win rates."
)

BASE_CONSTRAINTS = [
    "Alliance only: Human, Dwarf, Gnome, Night Elf, with documented race/class legality",
    "Skyborne strictly excluded",
    "Max level 60, exactly 51 talent points, max 2 primary professions",
    "Respect talent tiers and prerequisites; mark uncertain talents as assumptions",
    "No combat simulation, invented statistics, DPS numbers or win rates",
    "Do not rely on Shaman dual wield unless verified",
]

WORKSTREAMS = {
    "a1_human_warlock": (
        "Human Warlock (character Howl Haze). Investigate resource conversion, health/mana "
        "sustainability, The Human Spirit, Life Tap and Dark Pact, Bane and Curse interactions, "
        "demon choice, petless play, Demonic Sacrifice, Demonic Pact, Soul Link, defensive offense, "
        "direct damage alternatives, unusual Affliction interactions, solo elites, dungeon "
        "support, profession integration. ",
        WARLOCK,
    ),
    "a2_night_elf_priest": (
        "Night Elf Priest (character Howl Cipher). Investigate offensive Discipline, Holy damage, "
        "Penance, Power in Light, Litany of Light, Starshards, Shadow/Arcane interaction, "
        "Shadowform, wand combat, resource efficiency, defensive casting, Shadowmeld, Elune's "
        "Light, healing while keeping real offense, battleground support, dungeon healing that "
        "does not make solo play slow, unusual professions. ",
        PRIEST,
    ),
    "a3_dwarf_shaman": (
        "Dwarf Shaman (character Howl Stray). Investigate Elemental/Restoration hybrids, Totemic "
        "Projection and Recall, Water Shield, mana sustainability, offensive healing, terrain "
        "control, weapon imbues, one-hand plus shield, two-handers, alternative melee/caster "
        "interactions, emergency group support, dungeon healing, battleground utility, solo "
        "elites, professions. Seek alternatives to repetitive conventional Enhancement. ",
        SHAMAN,
    ),
    "a4_broader": (
        "Broader classes: Dwarf Rogue, Gnome Rogue, Gnome Mage first (poison/bleed, defensive "
        "counterattacks, energy manipulation, shinobi-style play, Engineering, Comprehension, wand "
        "combat, magical weapon transformations, caster/melee interaction), then any other legal "
        "pair (Gnome Priest, Gnome Warlock, Dwarf Paladin, Night Elf Druid, Human Hunter, Warriors) "
        "where a real mechanical opportunity exists. ",
        OTHERS,
    ),
}


def request(key: str, focus: str, mechanics: str) -> dict:
    objective = (
        f"{SCOPE} Focus: {focus}Discover four to five materially distinct, mechanically "
        f"grounded, unconventional build concepts per response; each must differ in its core "
        f"engine, not just its name or profession. {SYSTEMS} {mechanics} {PREFS} {OUTPUT_RULES}"
    )
    return {
        "schema_version": "howl.exploration/v1",
        "request_id": f"wow-forever-claude-{key}",
        "objective": objective,
        "originating_component": "howldream-dogfood-claude-mission",
        "requested_mode": "dream",
        "purpose": "discovery",
        "diversity_memory": True,
        "ranking_criteria": ["novelty", "objective_fit"],
        "constraints": BASE_CONSTRAINTS,
        "explored_families": [],
        "budget": {
            "max_calls": 6,
            "max_candidates": 4,
            "max_trials": 1,
            "max_tokens": 4096,
            "max_duration_seconds": 600,
            "provider_allowlist": ["command"],
            "local_only": False,
            "forbid_local_inference": True,
        },
        "evidence_refs": [],
    }


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for key, (focus, mech) in WORKSTREAMS.items():
        (OUT / f"{key}.json").write_text(json.dumps(request(key, focus, mech), indent=2) + "\n")
        print(key)
