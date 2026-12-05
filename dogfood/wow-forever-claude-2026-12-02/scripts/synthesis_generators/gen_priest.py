"""Generate synthesis/builds_priest.json for the Night Elf Priest stream."""
import json
import sys
from pathlib import Path

MISSION = Path(sys.argv[1])
DATA = json.loads((MISSION / "research/talents_priest.json").read_text())
IDX = {}
for tree, ts in DATA["trees"].items():
    for t in ts:
        if not t.get("superseded"):
            IDX[t["name"]] = (tree, t)

PA = "hd-20261203-035407-2a8488211977/candidates/0/{}/idea/{}"
PC = "hd-20261203-153441-8d2e83495b66/candidates/0/{}/idea/{}"
MODELS = ["claude-opus-5-5"]
SYN = "Claude Opus 5.5 synthesis dreamer (priest stream)"
SRC_TAL = "research/talents_priest.json (talentsforever.com export, client 1.60.1.70755, CC BY 4.0; cross-checked with timesaver.gg)"
SRC_SPELL = "research/raw/talentsforever/export_priest.json spell_desc and class_racials (game client 1.60.1.70755 spell text: Starshards, Elune's Grace, PW:S, VE, MC, Mana Burn, Shackle Undead, Holy Nova, PoM)"
SRC_RES = "research/FOREVER_TALENT_RESEARCH.md (spell schools, Penance, Shadowform)"
SRC_GROUND = "../wow-forever-2026-12-02/WOW_FOREVER_MECHANICS_GROUNDING.md (Night Elf racials, baseline Fear Ward/Devouring Plague/Divine Spirit/SW:Death, Prayer of Healing hits pets, profession camp features)"
NO_SEARCH = "Community: no search performed."
R = {"EX": "Exceptional potential", "ST": "Strong potential", "MO": "Moderate potential",
     "SI": "Situational potential", "LI": "Limited potential", "II": "Insufficient information",
     "NA": "Not applicable"}
KEYS = ["solo_leveling", "solo_elites", "sustained_grinding", "dungeons", "healing", "tanking",
        "world_pvp", "battlegrounds", "exploration", "resource_efficiency", "survivability",
        "equipment_accessibility"]


def T(name, rank, role, note):
    tree, t = IDX[name]
    return {"name": t["name"], "tree": tree, "row": t["row"], "rank": rank, "max_rank": t["max_rank"],
            "points_required": 5 * (t["row"] - 1), "role": role, "note": note}


def talents(lst, subs, leveling):
    split = {"Discipline": 0, "Holy": 0, "Shadow": 0}
    for t in lst:
        split[t["tree"]] += t["rank"]
    return {"split": split, "status": "complete_rank_verified", "status_note": "talent_check.py: OK",
            "talents": lst, "substitutions": subs,
            "leveling": [{"level": lv, "milestone": m} for lv, m in leveling]}


def eff(**kw):
    assert set(kw) == set(KEYS), set(KEYS) ^ set(kw)
    return {k: {"rating": R[v[0]], "reason": v[1]} for k, v in kw.items()}


def gen(units):
    return {"summary": "Claude Opus 5.5 via native HowlDream (Phase A blind + Phase C directed) + Claude Opus 5.5 synthesis agent",
            "dream_units": units, "models": MODELS, "synthesis_agent": SYN}


builds = []

# ---------------------------------------------------------------- 001 Soulclock Lantern
builds.append({
    "id": "C1-PRI-001",
    "name": "Soulclock Lantern",
    "race": "Night Elf", "class": "Priest",
    "archetype": "Weakened Soul compression shield healer with crit-to-absorb payload",
    "environments": ["five-player dungeons", "battlegrounds", "solo questing", "world PvP"],
    "objective": "Re-shield the same tank or flag carrier far more often than the 15 sec Weakened Soul lockout normally allows, and turn every crit heal in between into Divine Aegis absorbs and Inspiration armor.",
    "novelty": {
        "classification": "genuine_new_discovery",
        "related_ids": ["CA-PRI-AEGIS-CRIT", "H2P-PRI-003", "H2P-PRI-001"],
        "rationale": "Treats Weakened Soul as a timer the healer shortens on purpose: Soul Warding removes the shield cooldown entirely and Renewed Hope cuts 5 sec off Weakened Soul per qualifying heal.",
        "assessment": "H2P-PRI-003 also takes Divine Aegis but its engine is Eureka!/Litany cost alternation on a Gnome; H2P-PRI-001 is Power in Light offense plus Litany. Neither uses Renewed Hope, and none of the catalog notices that Soul Warding's -4 sec equals Power Word: Shield's 4 sec base cooldown. Merges Phase A Aegis Crit Lantern and Phase C Soulclock Warden and Overture Broker (Power Infusion handoff becomes a secondary tool)."
    },
    "generated_by": gen([PA.format(1, 1), PC.format(2, 1), PC.format(0, 1)]),
    "why_claude_chose_it": "The client text makes the arithmetic visible: Power Word: Shield has a 4 sec cooldown and a 15 sec Weakened Soul, Soul Warding reduces the cooldown by 4 sec, and Renewed Hope 5/5 reduces the remaining Weakened Soul by 5 sec per Flash Heal, Lesser Heal, Heal, Greater Heal or Penance on that target. Two qualifying heals bring the lockout from 15 to about 5 sec, so the shield becomes a repeatable spell instead of an opener. Every one of those heals also carries +10% crit from Renewed Hope, Holy Specialization adds crit to all Holy spells, and Elune's Light and Inner Focus stack on top; each non-periodic crit leaves a Divine Aegis absorb and Inspiration armor. The assumption challenged is that Weakened Soul is a fixed lockout. Divine Fury, Power in Light and Holy Specialization were kept so Smite, Penance and Holy Fire are still a real solo kit, and Night Elf Starshards gives a talent-free Arcane channel for solo damage.",
    "talents": talents([
        T("Power in Light", 2, "supporting", "Smite/Penance +4% on targets with Holy Fire or SW:P; keeps solo offense honest"),
        T("Twin Disciplines", 5, "required", "+5% to instant heals and shields, Renew, SW:P"),
        T("Silent Resolve", 3, "required", "-30% spell threat; the healer re-shielding a tank all pull needs it"),
        T("Mental Agility", 3, "required", "-10% cost on instants, including every re-shield"),
        T("Inner Focus", 1, "required", "free +25% crit heal into a Weakened Soul target"),
        T("Meditation", 3, "supporting", "50% regen while casting"),
        T("Improved Power Word: Shield", 3, "required", "+20% absorb; prerequisite for Soul Warding"),
        T("Soul Warding", 1, "required", "-4 sec cooldown removes PW:S's 4 sec cooldown; -15% cost"),
        T("Penance", 1, "required", "heal-mode Penance is a Renewed Hope trigger; damage mode for solo"),
        T("Renewed Hope", 5, "required", "+10% crit and -5 sec Weakened Soul per qualifying heal"),
        T("Divine Aegis", 3, "required", "crit heals leave a 15% absorb (cap 1,200, 12 sec)"),
        T("Power Infusion", 1, "supporting", "donate to the party mage or warlock on a hard pull, or self for burst"),
        T("Holy Specialization", 5, "required", "+5% crit on Holy spells, which feeds Divine Aegis and Inspiration and Smite"),
        T("Improved Renew", 2, "filler", "row gate; Renew on the tank between shields"),
        T("Divine Fury", 5, "supporting", "Smite, Holy Fire, Heal and Greater Heal 0.5 sec faster"),
        T("Inspiration", 3, "required", "crit heals give +25% armor for 15 sec"),
        T("Holy Nova", 1, "filler", "row gate and an emergency party top-up"),
        T("Improved Healing", 3, "required", "-15% cost on Heal, Greater Heal, Penance, PoM"),
        T("Holy Binding", 1, "supporting", "Flash Heal on the tank heals you for 50%, no threat"),
    ], [
        "Power Infusion -> Mental Strength 1 if you never give it away.",
        "Power in Light 2 -> Mental Strength 2 for a pure dungeon healer who does not solo.",
        "Holy Binding -> Improved Renew 3/3 if Flash Heal is rarely used on others."
    ], [
        (20, "Fear Ward and Devouring Plague are baseline; Twin Disciplines, Silent Resolve and Improved PW:S taken"),
        (24, "Soul Warding: shield is cooldown-free, Weakened Soul is the only limit"),
        (30, "Penance (21st Discipline point); Divine Spirit baseline"),
        (35, "Renewed Hope 5/5: the Weakened Soul compression loop is fully on"),
        (38, "Divine Aegis: crit heals start leaving absorbs"),
        (39, "Power Infusion"),
        (60, "Holy side complete: Holy Specialization, Divine Fury, Inspiration, Improved Healing, Holy Binding")
    ]),
    "engine": {
        "loop": "Dungeon: Power Word: Shield the tank (no cooldown with Soul Warding) -> Renew -> Flash Heal or heal-mode Penance on the tank while Weakened Soul is up (each cuts up to 5 sec from it and gets +10% crit) -> re-shield when Weakened Soul clears -> repeat. Crits leave Divine Aegis absorbs and Inspiration armor. On a hard pull: Elune's Light + Inner Focus into a Greater Heal on the Weakened Soul tank; Power Infusion goes to whoever's burst matters. Solo: SW:P or Holy Fire -> Starshards (racial Arcane channel, 30 sec cooldown) -> Smite / damage Penance with Power in Light -> wand; shield yourself whenever Weakened Soul allows.",
        "resource": "Mana is spent on cheap instants (Soul Warding -15%, Mental Agility -10% on shields and Renew) plus a few Renewed Hope heals per shield cycle. Improved Healing lowers Penance and Heal costs. Inner Focus is the free crit opener.",
        "reinforcement": "Renewed Hope both shortens the lockout and raises the crit chance of the heals that shorten it, and those crits are exactly what Divine Aegis and Inspiration need: shields create the Weakened Soul window, the window powers crits, the crits create absorbs on top of the shield. Elune's Light (+10% crit for 15 sec, racial) and Holy Specialization feed the same crit pool. Holy Binding refunds the healer while healing the tank. PW:S also stops spell pushback while it holds, so the self-shield protects Smite and Holy Fire solo.",
        "limits": "Renewed Hope only counts Flash Heal, Lesser Heal, Heal, Greater Heal and Penance (not Renew or PoM). Whether each Penance tick or only the cast reduces Weakened Soul is [Unknown]. Divine Aegis caps at 1,200 per shield. Shield spam on one target is threat; Silent Resolve helps but a fresh pull can still turn on you. Two-target healing breaks the cadence."
    },
    "advantage": "[Interpretation] More effective absorb per minute on a single focus target than a conventional Holy healer, because shields and crit absorbs are layered rather than alternated, and the absorb lands before damage. In battlegrounds the same loop keeps a flag carrier under near-continuous shields.",
    "tradeoffs": "No Spiritual Guidance or Spiritual Healing, so raw heal size is lower; group-wide healing relies on baseline Prayer of Healing. Solo damage is middling (Power in Light only 2/5, no Searing Light) but helped by Starshards. Interesting and probably strong on one target, weaker when damage is spread across the party.",
    "effectiveness": eff(
        solo_leveling=("MO", "Smite with Divine Fury, damage Penance, Starshards and a cooldown-free self shield; not a dedicated damage build"),
        solo_elites=("MO", "self shield every ~5-15 sec plus Divine Aegis on self crit heals gives staying power; damage is the bottleneck"),
        sustained_grinding=("MO", "cheap instants and Meditation; no Spirit Tap"),
        dungeons=("ST", "built for keeping one tank shielded continuously, with Power Infusion as group utility"),
        healing=("ST", "single-target layered absorbs; multi-target relies on Prayer of Healing"),
        tanking=("NA", "not a tank"),
        world_pvp=("MO", "self shield cadence and Divine Aegis help in duels; limited kill pressure"),
        battlegrounds=("ST", "flag-carrier shielding is the strongest PvP use"),
        exploration=("MO", "self-sufficient but not specialized"),
        resource_efficiency=("ST", "instant shields with stacked cost reductions; Inner Focus"),
        survivability=("ST", "frequent self shields plus Divine Aegis and Inspiration on self crit heals"),
        equipment_accessibility=("ST", "any +healing or Intellect cloth works; crit is a bonus not a requirement")
    ),
    "confidence": {
        "documented": "high: PW:S 4 sec cooldown and 15 sec Weakened Soul, Soul Warding, Renewed Hope, Divine Aegis and Inspiration all come from client text",
        "structural": "high: allocation passes talent_check; the loop needs no unverified spell",
        "speculative": "medium: Penance tick behavior with Renewed Hope and the real cadence under latency are untested"
    },
    "professions": [
        {"name": "Tailoring", "primary": True, "kind": "crafting_convenience", "benefit": "Cloak Embroidery (spell power or Stamina) on your own cloak and caster cloth sets; whether embroidery is tailor-only in Forever is [Unknown]."},
        {"name": "Enchanting", "primary": True, "kind": "profession_exclusive", "benefit": "Ring enchants. [Interpretation] by analogy with later expansions they are enchanter-only; Forever exclusivity is unverified."}
    ],
    "equipment": {
        "weapons": "One-hand mace or dagger with off-hand, plus a wand; a staff is fine while leveling.",
        "stats": "Intellect, +healing, Stamina, then spell crit (feeds Divine Aegis and Inspiration).",
        "essential": "Nothing rare; dungeon-blue healing cloth.",
        "optional": "Spell crit gear for a stronger Aegis layer.",
        "consumables": "Standard mana potions and drinks.",
        "affordable": "Quest and dungeon healing gear; crafted Tailoring cloth.",
        "aspirational": "Crit-heavy healing set pieces from five-player dungeons."
    },
    "blind_spot": {
        "conventional": "Holy 31 Spiritual Healing healer that shields once per pull and then casts Greater Heal.",
        "different": "The shield is the main heal, re-cast every few seconds by shortening Weakened Soul, and the in-between heals are chosen for their Renewed Hope crit.",
        "advantage_where": "One tank or one flag carrier taking steady damage; burst windows where absorbs before damage matter.",
        "conventional_better_where": "Spread party damage, large pulls with many hurt players.",
        "similar_exists": "Later-expansion Discipline play is shield-centric, but Forever's Renewed Hope plus Soul Warding is a different, Forever-specific rule set. No Forever guide was checked. " + NO_SEARCH,
        "why_overlooked": "Renewed Hope's Weakened Soul reduction looks like a minor rider on a crit talent, and Soul Warding's cooldown cut exactly cancelling the shield cooldown is only visible with the client spell text."
    },
    "recommendation": "Becomes distinct at 35 when Renewed Hope is full; worth playing as Howl Cipher's main dungeon and battleground healer spec. Try it first on a warrior tank in a normal five-player dungeon and count how often the shield goes back up.",
    "open_questions": [
        "Does each Penance tick or only the cast count for Renewed Hope's Weakened Soul reduction and crit?",
        "Do Divine Aegis and Inspiration both trigger from the same crit heal?",
        "Can Power Infusion be cast on other players (client text says 'the target', 30 yd range, suggesting yes)?",
        "Does Divine Aegis stack with itself or refresh?"
    ],
    "active_character": "Howl Cipher",
    "sources": [SRC_TAL, SRC_SPELL, SRC_RES, SRC_GROUND, NO_SEARCH]
})

# ---------------------------------------------------------------- 002 Mending Detonator
builds.append({
    "id": "C1-PRI-002",
    "name": "Mending Detonator",
    "race": "Night Elf", "class": "Priest",
    "archetype": "stacked-pull group healer with Holy Nova as both damage and Prayer of Mending trigger",
    "environments": ["five-player dungeons", "solo questing", "sustained grinding", "battlegrounds"],
    "objective": "Fire Prayer of Mending when the party is stacked, by detonating it with a Holy Nova heal, so one spell becomes a guaranteed multi-target chain while the same Nova damages the pack.",
    "novelty": {
        "classification": "genuine_new_discovery",
        "related_ids": ["CA-PRI-HOLY-NOVA-MELEE", "CA-PRI-PREARMED-ESCORT", "H1-PRI-002", "H1-PRI-003"],
        "rationale": "Prayer of Mending fires on damage taken OR non-periodic healing received; Holy Nova is a non-periodic party heal, so the priest chooses when and where the chain starts.",
        "assessment": "H1-PRI-002 uses PoM inside a Litany alternation and H1-PRI-003 uses point-blank Holy Nova as damage; neither uses Nova's heal as the PoM trigger, and neither adds Inspiration crit armor through PoM and Prayer of Healing. Merges Phase C Mending Detonator, Bastion Chorus (Inspiration armor across a party including pets, since Forever's Prayer of Healing hits pets) and Kennel Chaplain (pet healing), and Phase A Corona Brawler (Searing Light Nova)."
    },
    "generated_by": gen([PC.format(1, 1), PC.format(0, 0), PC.format(1, 2), PA.format(1, 3)]),
    "why_claude_chose_it": "This answers the main request: a real five-player healer that is not slow solo. The healing core is Holy 31 with Prayer of Mending, Spiritual Healing and Inspiration. The solo core uses the same buttons: Holy Fire's ticks can make Holy Nova free (Searing Light), Holy Nova hits every enemy in a Holy Reach-enlarged radius with no threat, Divine Fury makes Smite 2.0 sec, and Power in Light adds damage to Smite after Holy Fire. Night Elf Starshards adds a large Arcane channel on a 30 sec cooldown for single targets. Wand Specialization covers the mana-free part of each fight. The assumption challenged is that Prayer of Mending is set-and-forget, with the enemy choosing when it fires.",
    "talents": talents([
        T("Power in Light", 3, "supporting", "Smite +6% after Holy Fire, which you cast anyway for Searing Light"),
        T("Twin Disciplines", 5, "required", "+5% to Holy Nova, PoM, Renew, SW:P"),
        T("Wand Specialization", 2, "supporting", "+25% wand damage for mana-free solo finishing"),
        T("Mental Agility", 3, "required", "-10% on Smite, Holy Fire and every instant (Nova, PoM, Renew)"),
        T("Inner Focus", 1, "required", "free full-cost Holy Nova or Prayer of Healing detonation"),
        T("Meditation", 3, "required", "50% regen while casting"),
        T("Improved Power Word: Shield", 3, "supporting", "stronger tank and self shield"),
        T("Holy Specialization", 5, "required", "+5% Holy crit: Inspiration triggers and Smite crits"),
        T("Twilight Focus", 1, "filler", "row gate; slight pushback protection"),
        T("Divine Fury", 5, "required", "Smite, Holy Fire, Heal, Greater Heal 0.5 sec faster; Searing Light prerequisite"),
        T("Holy Nova", 1, "required", "the detonator and the solo AoE"),
        T("Inspiration", 3, "required", "crit heals (Nova, PoM, PoH) give +25% armor for 15 sec"),
        T("Searing Light", 2, "required", "+5% Holy damage; Holy Fire ticks can make the next Nova free"),
        T("Holy Reach", 2, "required", "+20% Nova and Prayer of Healing radius; +20% Smite/Holy Fire range"),
        T("Improved Healing", 3, "required", "-15% on Heal, Greater Heal, Penance, PoM"),
        T("Spirit of Redemption", 1, "filler", "prerequisite for Prayer of Mending"),
        T("Spiritual Guidance", 4, "supporting", "Spirit adds healing and some spell damage"),
        T("Spiritual Healing", 3, "required", "+10% healing"),
        T("Prayer of Mending", 1, "required", "the charge being detonated"),
    ], [
        "Wand Specialization 2 -> Mental Strength 2 for a dungeon-only character.",
        "Holy Specialization 5 -> Blessed Recovery 3 + Twilight Focus 3 (dropping Inspiration's main feed) for battleground node fights where you get hit a lot.",
        "Power in Light 3 -> Silent Resolve 3 if Prayer of Healing threat pulls adds onto you."
    ], [
        (19, "First 10 Discipline points: Twin Disciplines, Wand Specialization, Power in Light for fast early solo; then Holy"),
        (29, "Holy Nova (Holy 10)"),
        (38, "Searing Light and Holy Reach: Holy Fire -> free Nova AoE solo loop is on"),
        (50, "Prayer of Mending (Holy 31 reached): detonation loop starts"),
        (60, "Discipline side completes: Mental Agility, Inner Focus, Meditation, Improved PW:S")
    ]),
    "engine": {
        "loop": "Dungeon: pre-pull Prayer of Mending on the tank -> pull -> when the melee and casters are stacked within the Holy Reach-enlarged Nova radius, Holy Nova: it damages the pack, heals the party (non-periodic), and triggers PoM on its holder, which jumps up to 5 times within 20 yd while everyone is close. Crits on Nova, PoM jumps or Prayer of Healing grant Inspiration armor. Holy Fire on the kill target keeps Searing Light procs coming. Prayer of Healing (hits pets in Forever) for heavy spread damage. Solo: Holy Fire -> Smite (Power in Light) -> Starshards on cooldown -> wand; on packs, round them up and Holy Nova (free when Searing Light procs).",
        "resource": "Holy Nova costs 750 mana at rank 6, so detonations are deliberate, not spam: Searing Light procs and Inner Focus provide free ones, Mental Agility discounts the rest, and PoM itself (390 mana, 10 sec cooldown) is cheap per healed target. Wand and Meditation cover solo downtime.",
        "reinforcement": "Holy Fire serves three roles: Power in Light enabler, Searing Light proc source and a damage-over-time. Holy Reach enlarges both the Nova damage radius and the heal radius, and Holy Specialization raises crit for Smite and for Inspiration triggers. Prayer of Mending is the only multi-target heal that keeps paying after cast, and the Nova makes it pay at the best moment. Elune's Light (+10% crit for 15 sec) layered onto a stacked-pull detonation spreads Inspiration armor widely.",
        "limits": "Holy Nova is point-blank 10 yd (+20%), so the priest stands in melee range of the pack; it heals only party members (not pets is [Unknown]). Whether a Nova-triggered PoM jumps immediately or is consumed is [Unknown]. Ranged-heavy pulls lose the stacking benefit. Nova breaks Shackle/Sap/Polymorph crowd control."
    },
    "advantage": "[Interpretation] Lets one Holy priest do group healing and pack damage in the same global cooldown on stacked pulls, while the solo spec is the same talents with no respec. Likely the least slow solo of the dedicated group healers.",
    "tradeoffs": "No Divine Aegis or Renewed Hope, so tank burst is handled by raw heals; standing in Nova range on dangerous pulls is risky. Mana-hungry if Nova is used without procs. Single-target solo damage is moderate, carried by Holy Fire, Smite and Starshards.",
    "effectiveness": eff(
        solo_leveling=("ST", "Holy Fire -> Smite with Power in Light, Starshards, free Novas on packs, wand finishing"),
        solo_elites=("MO", "single-target damage is moderate; Inspiration self crit heals help survive"),
        sustained_grinding=("ST", "pack pulls with Searing Light free Novas and no-threat AoE"),
        dungeons=("ST", "designed for stacked melee pulls; PoM chains plus Prayer of Healing"),
        healing=("ST", "Holy 31 with Spiritual Healing and two multi-target engines"),
        tanking=("NA", "not a tank"),
        world_pvp=("MO", "Nova reveals and damages nearby enemies; fragile in melee range"),
        battlegrounds=("ST", "node defense with clustered allies is a natural detonation spot"),
        exploration=("MO", "no specific exploration tools"),
        resource_efficiency=("MO", "Nova is expensive without procs; PoM and wand are efficient"),
        survivability=("MO", "Inspiration armor and shields; no Blessed Recovery"),
        equipment_accessibility=("ST", "Intellect, Spirit and +healing cloth from any source")
    ),
    "confidence": {
        "documented": "high: PoM's 'take damage or receive non-periodic healing' trigger, Holy Nova's party heal, Searing Light, Holy Reach are client text",
        "structural": "high: allocation passes talent_check",
        "speculative": "medium: Nova-triggered PoM jump timing and whether Nova counts as 'non-periodic healing' need one in-game test"
    },
    "professions": [
        {"name": "Alchemy", "primary": True, "kind": "profession_exclusive", "benefit": "Mixology (longer, stronger elixirs and flasks for the alchemist) and the upgradeable Philosopher's Stone with bonus potion healing; both are alchemist-side benefits per the grounding."},
        {"name": "Herbalism", "primary": True, "kind": "economic", "benefit": "Supplies Alchemy; gathering while solo questing."}
    ],
    "equipment": {
        "weapons": "Staff or one-hand mace with off-hand, plus a wand (Wand Specialization).",
        "stats": "Intellect, Spirit (Spiritual Guidance), +healing, spell crit.",
        "essential": "A decent wand for solo play.",
        "optional": "Spell damage pieces for solo Holy Fire/Smite.",
        "consumables": "Mana potions for Nova-heavy pulls.",
        "affordable": "Quest and dungeon cloth; any blue wand.",
        "aspirational": "Five-player dungeon healing sets."
    },
    "blind_spot": {
        "conventional": "Pre-place PoM on the tank and let enemy damage decide the bounces.",
        "different": "The healer pulls the PoM trigger at the moment the party is stacked, using the same Nova that damages the pack.",
        "advantage_where": "Melee-stacked trash packs in dungeons, battleground node fights with clustered defenders.",
        "conventional_better_where": "Spread-out fights, ranged pulls, crowd-control-heavy pulls.",
        "similar_exists": "Holy Nova AoE leveling is a known classic pattern; Nova as a PoM trigger was not found in the catalog. " + NO_SEARCH,
        "why_overlooked": "PoM did not exist alongside a Holy Nova of this kind in classic, and the trigger text 'or receive non-periodic healing' reads like a detail rather than a control input."
    },
    "recommendation": "Fun from level 34 as a Holy Fire/Nova AoE leveler; becomes the group healer at 40. The best answer for Howl Cipher if dungeon healing and solo questing must share one spec without respec.",
    "hidden_gem": {
        "interaction": "Holy Nova's non-periodic party heal satisfies Prayer of Mending's 'receive non-periodic healing' trigger, so the priest can start a 5-jump PoM chain on demand while the party is stacked, in the same GCD that damages the pack.",
        "why": "PoM's value depends on bouncing to nearby injured allies; choosing the moment of maximum clustering raises its effective value, and the Nova is a spell the build already casts for damage.",
        "where_it_loses": "Spread fights, CC-heavy pulls (Nova breaks CC), and mana-starved long pulls without Searing Light procs.",
        "how_to_try": "In a dungeon, place PoM on the tank, wait for the party to stack on a melee pack, Holy Nova, and watch the combat log for an immediate PoM heal and jump."
    },
    "open_questions": [
        "Does a Holy Nova heal on the PoM holder trigger PoM (non-periodic healing) and does the jump happen immediately?",
        "Does Holy Nova heal party pets the way Forever's Prayer of Healing does?",
        "Does Inspiration trigger from PoM heals (they are non-periodic)?"
    ],
    "active_character": "Howl Cipher",
    "sources": [SRC_TAL, SRC_SPELL, SRC_GROUND, NO_SEARCH]
})

# ---------------------------------------------------------------- 003 Moonwake Sexton (Phase D)
builds.append({
    "id": "C1-PRI-003",
    "name": "Moonwake Sexton",
    "race": "Night Elf", "class": "Priest",
    "archetype": "form-free Spirit economy hybrid: shadow-lite solo, Holy healer in groups",
    "environments": ["five-player dungeons", "solo questing", "sustained grinding", "solo elites"],
    "objective": "Turn any party member's kill into the healer's Spirit Tap by keeping Vampiric Embrace on the next enemy to die, and convert that Spirit into healing through Spiritual Guidance while Dark Inspiration lifts the whole party's Spirit.",
    "novelty": {
        "classification": "substantial_evolution",
        "related_ids": ["H2P-PRI-002", "CA-PRI-PARTY-SPIRIT", "CA-PRI-WAND-SPIRITTAP"],
        "rationale": "Phase D cross-model synthesis: Claude's Grave Lantern Sexton engine (Vampiric Embrace death clause on Spirit Tap feeding Spiritual Guidance) combined with Hydrogen H2P-PRI-002's Dark Inspiration party-Spirit engine, with Shadowform removed so healing stays available.",
        "assessment": "H2P-PRI-002 is a Shadowform DPS (healing blocked) whose Spirit gift is a side effect of damage; Grave Lantern Sexton (Phase C) was Human and had no party Spirit. Here Dark Inspiration feeds both the party's regen and the priest's own Spiritual Guidance, and Spirit Tap fires on kills the priest did not land. Neither source explored a Spirit-scaled healer that gets its Spirit spikes from the group's kills."
    },
    "generated_by": gen([PC.format(0, 4), PA.format(1, 2), PA.format(3, 2), PA.format(0, 3)]),
    "why_claude_chose_it": "Forever's Spirit Tap text has a second trigger: 'or when an enemy afflicted by your Vampiric Embrace dies'. In a group the healer rarely lands killing blows, so classic Spirit Tap was useless for healers; this clause makes it a group-kill reward. Spiritual Guidance turns 25% of Spirit into healing and 8% into spell damage, so a +100% Spirit spike for 15 sec is a heal-power spike, and Spirit Tap also gives 50% casting regen. Dark Inspiration (+15% Spirit to you and the party for 10 sec on Mind Blast or a full Mind Flay) is H2P-PRI-002's engine; it now feeds the same Spiritual Guidance. Solo, the build plays like a light Shadow priest (SW:P, Mind Blast, Mind Flay slow, Starshards, wand) with Spirit Tap on its own kills and Vampiric Embrace's doubled self-healing. The assumption challenged is that Shadow investment ends in Shadowform and locks out healing.",
    "talents": talents([
        T("Spirit Tap", 5, "required", "+100% Spirit 15 sec on kills or when your VE target dies; 50% regen while casting"),
        T("Shadow Focus", 2, "filler", "row gate; slight Shadow hit"),
        T("Improved Shadow Word: Pain", 2, "supporting", "+6 sec SW:P for solo"),
        T("Improved Mind Blast", 3, "required", "shorter Mind Blast cooldown: more Dark Inspiration triggers"),
        T("Mind Flay", 1, "required", "full channel triggers Dark Inspiration; 50% slow solo"),
        T("Improved Mind Flay", 2, "supporting", "later ticks hit harder; solo damage"),
        T("Vampiric Embrace", 1, "required", "the Spirit Tap death trigger; party healing from Shadow damage"),
        T("Dark Inspiration", 5, "required", "+15% Spirit for you and the party for 10 sec"),
        T("Silence", 1, "supporting", "interrupt caster mobs; row 5 utility"),
        T("Twilight Focus", 3, "supporting", "heals keep cast time when hit"),
        T("Improved Renew", 3, "supporting", "+15% Renew"),
        T("Divine Fury", 5, "required", "Heal and Greater Heal 0.5 sec faster; the main Spirit-scaled heals"),
        T("Holy Nova", 1, "filler", "row gate; emergency party top-up"),
        T("Blessed Recovery", 3, "supporting", "solo-elite survival after big hits"),
        T("Improved Healing", 3, "required", "-15% on Heal, Greater Heal, PoM"),
        T("Holy Binding", 1, "supporting", "Flash Heal on others heals you for 50%"),
        T("Holy Reach", 1, "filler", "row gate; +10% Smite/Holy Fire range"),
        T("Spiritual Guidance", 5, "required", "25% of Spirit to healing, 8% to spell damage"),
        T("Spirit of Redemption", 1, "supporting", "post-death free heals to finish a wipe-saving pull"),
        T("Spiritual Healing", 3, "required", "+10% healing"),
    ], [
        "Silence -> Devouring Contagion 1 for more solo pack damage (Devouring Plague is baseline at 20).",
        "Holy Reach 1 -> Searing Light needs 2; instead consider Inspiration at row 3 by moving Blessed Recovery points if you mainly heal dungeons.",
        "Improved Shadow Word: Pain -> Shadow Reach 2 for battleground range."
    ], [
        (14, "Spirit Tap 5/5: classic-style kill regen solo"),
        (20, "Fear Ward and Devouring Plague baseline"),
        (24, "Mind Flay and Improved Mind Flay (Shadow-first order)"),
        (25, "Vampiric Embrace (Shadow 16th point): the group-kill Spirit Tap trigger is on"),
        (30, "Dark Inspiration 5/5: party Spirit engine on; Divine Spirit baseline"),
        (31, "Silence (Shadow 22 done); begin Holy"),
        (60, "Holy 29: Spiritual Guidance and Spiritual Healing convert the Spirit spikes into healing")
    ]),
    "engine": {
        "loop": "Dungeon: Vampiric Embrace (30 sec cooldown, 30 sec duration) on the kill target the tank is focusing -> Mind Blast once for Dark Inspiration (+15% party Spirit, 10 sec) -> heal with Renew, Heal, Greater Heal, Flash Heal -> when the VE target dies to anyone, Spirit Tap: +100% Spirit for 15 sec and 50% regen while casting -> spend that window on Greater Heals and Prayer of Healing, scaled by Spiritual Guidance -> re-apply VE to the next kill target when its cooldown returns. Solo: SW:P -> Mind Blast -> Starshards -> Mind Flay (slow) -> wand; VE on tough mobs for doubled self-healing; Spirit Tap after each kill carries regen into the next pull.",
        "resource": "Spirit is the resource. Spirit Tap doubles it after group or solo kills, Dark Inspiration adds 15%, Divine Spirit is baseline. High Spirit means both mana regen (with 50% while casting during Spirit Tap) and more healing through Spiritual Guidance.",
        "reinforcement": "VE does three jobs: party healing from your Shadow damage, the Spirit Tap trigger in groups and doubled self-healing solo. Mind Blast and Mind Flay are both the solo damage and the Dark Inspiration triggers. Spiritual Guidance makes Spirit a throughput stat, so every regen buff is also a healing buff. Elune's Light can be saved for a Spirit Tap window to stack crit on boosted heals.",
        "limits": "VE has a 30 sec cooldown, so only one Spirit Tap trigger per ~30 sec in groups (plus your own kills). Mind Blast causes high threat, so it should be cast early on the tank's target, not mid-pull. Dark Inspiration needs Mind Blast or a full Mind Flay channel, which is healing time lost. No shields talents, no Divine Aegis; tank burst relies on Greater Heal."
    },
    "advantage": "[Interpretation] The group's kills fund the healer's mana and heal size, and the party gets Spirit too, so dungeon runs need fewer drink breaks. Solo, it levels like a Shadow priest without Shadowform's healing lockout.",
    "tradeoffs": "Neither the strongest healer nor the strongest Shadow damage dealer: no Shadowform, no Darkness, no Divine Aegis. The engine requires judgment about which enemy dies next. Interesting and likely solid, not a ceiling build.",
    "effectiveness": eff(
        solo_leveling=("ST", "SW:P, Mind Blast, Mind Flay, Starshards and Spirit Tap kill regen; heals available any time"),
        solo_elites=("MO", "VE doubled self-healing and Blessed Recovery; damage is mid"),
        sustained_grinding=("ST", "Spirit Tap chains with VE healing keep downtime low"),
        dungeons=("ST", "healer whose mana and heal size scale with the party's kills; party Spirit gift"),
        healing=("MO", "Spiritual Guidance and Spiritual Healing, but no shield or absorb talents"),
        tanking=("NA", "not a tank"),
        world_pvp=("MO", "Silence, Mind Flay slow and heals; Spirit Tap on honorable kills"),
        battlegrounds=("MO", "VE party healing plus off-healing; no strong control kit"),
        exploration=("MO", "self-sufficient regen"),
        resource_efficiency=("ST", "two Spirit multipliers and casting regen during Spirit Tap"),
        survivability=("MO", "VE self-healing doubled, Blessed Recovery, Spirit of Redemption"),
        equipment_accessibility=("EX", "Spirit and Intellect cloth is the cheapest gear in the game")
    ),
    "confidence": {
        "documented": "high: Spirit Tap's VE death clause, VE 30 sec cooldown, Dark Inspiration, Spiritual Guidance are client text",
        "structural": "high: allocation passes talent_check; no Shadowform so heals stay available",
        "speculative": "medium: whether Spirit Tap's VE clause fires when another player lands the killing blow on an XP-less mob, and whether Spiritual Guidance updates dynamically"
    },
    "professions": [
        {"name": "Tailoring", "primary": True, "kind": "crafting_convenience", "benefit": "Cloth Scavenging (extra humanoid cloth) and Spirit/Intellect cloth crafting for your own gear; Cloak Embroidery. Exclusivity [Unknown]."},
        {"name": "Enchanting", "primary": True, "kind": "profession_exclusive", "benefit": "Disenchant scavenged-cloth crafts and ring enchants; ring enchant exclusivity [Interpretation]."}
    ],
    "equipment": {
        "weapons": "Staff (Spirit and Intellect) plus a wand.",
        "stats": "Spirit first, then Intellect and +healing.",
        "essential": "Nothing rare; Spirit cloth from quests.",
        "optional": "+healing pieces once Spiritual Guidance is up.",
        "consumables": "Spirit food is a natural fit.",
        "affordable": "Crafted Tailoring Spirit cloth.",
        "aspirational": "Dungeon healer cloth with Spirit."
    },
    "blind_spot": {
        "conventional": "Spirit Tap is a solo leveling talent dropped at 60; dungeon healers avoid Shadow.",
        "different": "Spirit Tap is a group talent through VE, and Dark Inspiration feeds a Holy healer's Spirit scaling.",
        "advantage_where": "Five-player dungeons with steady kills; long solo grinding sessions.",
        "conventional_better_where": "Hard single-target boss healing where shields and Divine Aegis matter more.",
        "similar_exists": "H2P-PRI-002 uses Dark Inspiration under Shadowform; the VE-death Spirit Tap clause is Forever-specific and not in the catalog. " + NO_SEARCH,
        "why_overlooked": "The VE clause sits at the end of a row-1 talent's tooltip that most players read as 'regen on killing blow'."
    },
    "recommendation": "Plays well from level 14 (Spirit Tap) and becomes the hybrid at 30 with Vampiric Embrace. Recommended if Howl Cipher wants one spec that quests like a Shadow priest and heals dungeons without Shadowform's lockout.",
    "hidden_gem": {
        "interaction": "Spirit Tap's Forever clause 'or when an enemy afflicted by your Vampiric Embrace dies' lets a healer gain +100% Spirit and 50% casting regen from kills other players land, and Spiritual Guidance turns that Spirit into healing.",
        "why": "It converts the party's damage into the healer's mana and heal size every 30 sec, at the cost of one 40-mana instant.",
        "where_it_loses": "Boss fights with no adds (one death), and fights where Mind Blast threat on the kill target is dangerous.",
        "how_to_try": "At 30+, in a dungeon, cast VE on the tank's kill target and watch for the Spirit Tap buff when it dies to someone else."
    },
    "open_questions": [
        "Does the VE death clause require the mob to be 'non-trivial' (grant XP), like the killing-blow clause?",
        "Can VE be on several enemies at once (30 sec duration equals the cooldown, so probably one at a time)?",
        "Does Spiritual Guidance read current Spirit dynamically during Spirit Tap?"
    ],
    "active_character": "Howl Cipher",
    "sources": [SRC_TAL, SRC_SPELL, "historical/historical_catalog.json (H2P-PRI-002)", SRC_GROUND, NO_SEARCH]
})

# ---------------------------------------------------------------- 004 Counterspy Relay
builds.append({
    "id": "C1-PRI-004",
    "name": "Counterspy Relay",
    "race": "Night Elf", "class": "Priest",
    "archetype": "enemy-resource denial: strip buffs, burn mana, borrow bodies",
    "environments": ["battlegrounds", "world PvP", "five-player dungeons", "solo elites"],
    "objective": "Win fights by removing the enemy's resources (buffs, shields, mana, allies) rather than out-damaging or out-healing them, while keeping heals available because Shadowform is skipped.",
    "novelty": {
        "classification": "genuine_new_discovery",
        "related_ids": ["CA-PRI-DISPEL-DENIAL", "CA-PRI-MIND-CONTROL", "H1-PRI-004", "H2P-PRI-002"],
        "rationale": "Offensive Dispel Magic, Mana Burn, Silence and Mind Control are one engine aimed at the enemy's resource pool; none of the H1/H2P priest builds use any of them as the core.",
        "assessment": "H1-PRI-004 and H2P-PRI-002 are Shadowform crit-burst builds. This merges Phase A Ward Breaker Counterspy, Null Auditor and Puppet Relay with Phase C Fearproof Arbiter (pre-emptive Fear Ward, now baseline) and Blackout Bell (Blackout stun density, Martyrdom channel protection), because their talent allocations converge on the same Shadow 30 / Discipline 21 shell."
    },
    "generated_by": gen([PA.format(1, 4), PA.format(2, 1), PA.format(2, 0), PC.format(0, 3), PC.format(2, 0)]),
    "why_claude_chose_it": "The client text gives the levers: Dispel Magic rank 2 removes 2 beneficial spells from an enemy (instant, Holy school, so Mental Agility discounts it), Mana Burn is Shadow school with a 3 sec cast that Improved Mana Burn cuts to 2 sec, Silence silences for 5 sec, and Mind Control borrows a humanoid up to level 64 for up to a minute. Shadow Focus raises hit for the Shadow ones, Shadow Reach extends their range, Silent Resolve and Martyrdom keep the priest casting under pressure, and Blackout adds stun procs to all Shadow damage. Shadowform is skipped deliberately: at Shadow 30 the priest keeps every heal, so the build is also battleground support. Night Elf Shadowmeld gives the opener, Starshards is an Arcane channel that bypasses Shadow resistance, and Elune's Grace blunts melee that reaches you. The assumption challenged is that offensive dispel and Mind Control are filler.",
    "talents": talents([
        T("Blackout", 5, "required", "10% stun chance on Shadow damage; also gates Improved Psychic Scream"),
        T("Shadow Focus", 5, "required", "+5% hit on Mind Control, Silence, Mana Burn, SW:P"),
        T("Improved Shadow Word: Pain", 2, "supporting", "longer SW:P keeps Blackout rolling"),
        T("Shadow Reach", 2, "required", "+20% range on offensive Shadow spells: Silence, Mana Burn, Mind Control [Interpretation]"),
        T("Improved Mind Blast", 1, "filler", "row gate"),
        T("Mind Flay", 1, "required", "slow and Blackout rolls"),
        T("Improved Mind Flay", 2, "supporting", "ramp on Mind Flay ticks"),
        T("Vampiric Embrace", 1, "supporting", "party healing from Shadow damage in battlegrounds"),
        T("Shadow Weaving", 3, "supporting", "Shadow damage stacks; row 4 gate for Silence"),
        T("Silence", 1, "required", "5 sec silence on healers and casters"),
        T("Devouring Contagion", 2, "supporting", "half-cost Devouring Plague (baseline in Forever)"),
        T("Early Demise", 2, "supporting", "SW:Death +30% crit below 20%: the closer once the target is stripped"),
        T("Darkness", 3, "filler", "+6% Shadow damage"),
        T("Twin Disciplines", 5, "supporting", "+5% instants: SW:P, DP, SW:Death, shields, Renew"),
        T("Silent Resolve", 3, "required", "-15% stun, fear and silence duration; -30% threat"),
        T("Martyrdom", 2, "required", "crits taken give Focused Casting: no pushback on Mana Burn or Mind Control casts"),
        T("Mental Agility", 3, "required", "-10% on instants: Dispel Magic, Silence, SW:P, shields"),
        T("Inner Focus", 1, "supporting", "free Mind Control (750 mana) or free crit SW:Death"),
        T("Improved Power Word: Shield", 3, "supporting", "shield also stops spell interruption while it holds"),
        T("Meditation", 1, "filler", "row 4 gate"),
        T("Improved Mana Burn", 2, "required", "Mana Burn cast 1.0 sec faster"),
        T("Soul Warding", 1, "supporting", "cooldown-free shield, -15% cost"),
    ], [
        "Improved Mana Burn 2 -> Improved Inner Fire 2 if you mostly face melee, not casters.",
        "Darkness 3 -> Shadow Weaving is already 3/3; alternative is Spirit Tap 3 for solo regen (moves row-1 points; recheck gates).",
        "Blackout 5 and the stun theme can be traded for Spirit Tap 5 in PvE, but Improved Psychic Scream is not taken here."
    ], [
        (18, "Dispel Magic trained; Mind Control earlier; offensive dispel opener usable from Shadowmeld"),
        (20, "Fear Ward baseline: pre-ward against warlocks and priests"),
        (25, "Shadow Focus and Blackout complete"),
        (30, "Vampiric Embrace and Shadow Weaving"),
        (32, "Silence (Shadow 22) and Shadow Word: Death baseline"),
        (40, "Early Demise; Shadow side complete at 39"),
        (60, "Discipline 21: Martyrdom, Mental Agility, Improved Mana Burn, Soul Warding")
    ]),
    "engine": {
        "loop": "PvP: Fear Ward self -> Shadowmeld near the enemy healer -> Dispel Magic (strip 2 buffs: shield, Renew, Blessing) -> Silence -> SW:P and Devouring Plague (Blackout rolls) -> Mana Burn while Silence holds, protected by your shield and Martyrdom -> Starshards or Mind Flay -> SW:Death below 20% with Early Demise. Off-target support: Dispel Magic on allies, shield, Flash Heal. Dungeon: Mind Control a caster in a humanoid pack so its allies attack it, Dispel buffs off buffed casters, Silence the healer mob; release into Psychic Scream if needed. Solo elites: Mind Control one humanoid elite of a pair and let them fight.",
        "resource": "The tracked resource is the enemy's: their buffs, their mana and their allies. Your mana goes to cheap instants (Mental Agility) and a few 2 sec Mana Burns; Inner Focus covers a Mind Control.",
        "reinforcement": "Silence and Mana Burn compound (a silenced healer cannot spend mana to stop the burn). Dispel removes the shields and HoTs that would absorb the SW:Death closer. Shadow Focus and Shadow Reach improve all the denial spells at once. Martyrdom and PW:S both prevent cast interruption, protecting the cast-time pieces (Mana Burn, Mind Control).",
        "limits": "Mana Burn's damage (0.5 per mana) is weak against low-mana targets; useless against warriors and rogues. Mind Control is a 3 sec cast and leaves you defenceless while channeling. Without Shadowform, Shadow damage is moderate. Offensive dispel cost (18% of base mana) adds up."
    },
    "advantage": "[Interpretation] Against enemy healers and caster mobs, it removes the thing that would win the fight, which a pure damage build cannot do. In dungeons Mind Control turns caster packs into self-damaging packs.",
    "tradeoffs": "Weak against melee classes and against mobs that are not humanoid or not buffed. Lower raw damage than a Shadowform build. Interesting and strong in its niche (healer hunting, caster dungeons), limited outside it.",
    "effectiveness": eff(
        solo_leveling=("MO", "SW:P, Mind Flay, Starshards, Blackout stuns; Mind Control on humanoid pairs"),
        solo_elites=("SI", "strong against humanoid elite groups through Mind Control; poor against beasts"),
        sustained_grinding=("MO", "no Spirit Tap; Blackout helps"),
        dungeons=("MO", "caster-pack control and dispel; not a main healer or main DPS"),
        healing=("SI", "all heals available, no healing talents beyond shield ones"),
        tanking=("NA", "not a tank"),
        world_pvp=("ST", "Shadowmeld opener, dispel, Silence, Mana Burn, Fear Ward; built for healer and caster duels"),
        battlegrounds=("ST", "healer hunting, offensive dispel of enemy buffs, Mind Control off ledges"),
        exploration=("MO", "no specific tools"),
        resource_efficiency=("MO", "cheap instants, but Mana Burn and dispel are pricey"),
        survivability=("MO", "Silent Resolve, shields, Elune's Grace; cloth without Shadowform's -15% physical"),
        equipment_accessibility=("ST", "spell hit and Intellect cloth")
    ),
    "confidence": {
        "documented": "high: Dispel Magic rank 2 text, Mana Burn Shadow school, Silence, Mind Control limits and Improved Mana Burn are client text",
        "structural": "high: allocation passes talent_check",
        "speculative": "medium: Shadow Reach applying to Mind Control and Mana Burn as 'offensive Shadow spells' is [Interpretation]"
    },
    "professions": [
        {"name": "Engineering", "primary": True, "kind": "profession_exclusive", "benefit": "Engineer-only tinkers and gadgets per the grounding; in classic the Gnomish Mind Control Cap needs Engineering to use, giving a second Mind Control channel ([Community] classic behavior, Forever unverified). Fits the hacking/counterspy theme."},
        {"name": "Mining", "primary": True, "kind": "economic", "benefit": "Supplies Engineering parts."}
    ],
    "equipment": {
        "weapons": "Staff or dagger plus off-hand, wand for retreating targets.",
        "stats": "Spell hit (denial spells must land), Stamina, Intellect.",
        "essential": "Some spell hit gear for PvP.",
        "optional": "Engineering gadgets.",
        "consumables": "Mana potions for long healer fights.",
        "affordable": "Quest cloth with hit; battleground reward gear.",
        "aspirational": "Hit and Stamina PvP sets."
    },
    "blind_spot": {
        "conventional": "Shadowform Shadow priest that out-damages, or a Holy healer that out-heals.",
        "different": "Neither: the priest targets the opponent's buffs, mana and allies, and keeps heals by stopping before Shadowform.",
        "advantage_where": "Healer duels, caster-heavy battlegrounds, humanoid caster dungeons.",
        "conventional_better_where": "Against melee, beasts, elementals and undead (Mind Control is humanoid-only).",
        "similar_exists": "Mana Burn and offensive dispel are known classic PvP tools; as the core of a no-Shadowform build they are not in the catalog. " + NO_SEARCH,
        "why_overlooked": "Shadow points usually go to Shadowform, and offensive dispel is seen as a utility press rather than an engine."
    },
    "recommendation": "Starts to feel distinct around 32 with Silence and SW:Death. Worth playing as Howl Cipher's world PvP and battleground spec for a player who enjoys outplaying rather than out-numbering; pick a different spec for dungeon healing.",
    "open_questions": [
        "Does Shadow Reach extend Mind Control and Mana Burn range?",
        "Does Blackout roll on periodic SW:P and Devouring Plague ticks or only on direct damage?",
        "Is the Gnomish Mind Control Cap in Forever and is it engineer-only?"
    ],
    "active_character": "Howl Cipher",
    "sources": [SRC_TAL, SRC_SPELL, SRC_GROUND, NO_SEARCH]
})

# ---------------------------------------------------------------- 005 Mooncourier
builds.append({
    "id": "C1-PRI-005",
    "name": "Mooncourier",
    "race": "Night Elf", "class": "Priest",
    "archetype": "self-shielding battleground flag carrier and bodyguard",
    "environments": ["battlegrounds", "world PvP", "solo elites", "exploration"],
    "objective": "Carry the flag or bodyguard the carrier by re-shielding yourself on a compressed Weakened Soul clock and turning every crit you take into pushback immunity and a heal-over-time.",
    "novelty": {
        "classification": "genuine_new_discovery",
        "related_ids": ["CA-PRI-FLAG-CARRIER", "CA-PRI-PREARMED-ESCORT", "C1-PRI-001"],
        "rationale": "A priest flag carrier is a role no catalog build covers; its engine is Elune's Grace, Inner Fire charges, Martyrdom and Blessed Recovery converting incoming hits into resources.",
        "assessment": "Phase A Mooncourier depended on an invented talent (Unbreakable Will); this legal version merges it with Phase C Flinch Ledger (crit-triggered Martyrdom plus Blessed Recovery bodyguard). It shares Renewed Hope and Soul Warding with C1-PRI-001, but there the shield target is a tank; here it is the priest, and the rest of the package (Martyrdom, Improved Inner Fire, Blessed Recovery, Spell Warding, Elune's Grace) is about absorbing hits rather than producing crit absorbs."
    },
    "generated_by": gen([PA.format(2, 4), PC.format(1, 0), PA.format(3, 0)]),
    "why_claude_chose_it": "Night Elf Elune's Grace (client text: 50% less chance to be hit by melee and ranged for 15 sec or until missed 3 times) and Quickness's +2% movement and +1% dodge make the Night Elf priest the most evasive cloth carrier. Inner Fire charges are spent only on hits, so misses from Elune's Grace preserve the 20 base charges plus 12 from Improved Inner Fire. PW:S has no cooldown with Soul Warding and stops spell interruption while it holds; healing yourself while Weakened Soul is up shortens it by 5 sec (Renewed Hope). Crits taken trigger Martyrdom (no pushback, +20% interrupt resistance) and Blessed Recovery (25% of the hit healed over 6 sec). Holy Binding lets a bodyguard Flash Heal the carrier and heal itself for half. The assumption challenged is that cloth priests cannot carry objectives.",
    "talents": talents([
        T("Twin Disciplines", 5, "required", "+5% to self Renew and shield"),
        T("Silent Resolve", 3, "required", "-15% stun, fear and silence duration"),
        T("Martyrdom", 2, "required", "crits taken: 6 sec no pushback, +20% interrupt resistance"),
        T("Improved Power Word: Shield", 3, "required", "+20% absorb; Soul Warding prerequisite"),
        T("Meditation", 3, "supporting", "regen while casting on long carries"),
        T("Inner Focus", 1, "supporting", "free crit Flash Heal on yourself in a pinch"),
        T("Mental Agility", 3, "required", "-10% on every instant you cast while running"),
        T("Soul Warding", 1, "required", "shield has no cooldown; Weakened Soul is the only limit"),
        T("Improved Inner Fire", 3, "required", "+45% Inner Fire armor and +12 charges"),
        T("Renewed Hope", 5, "required", "self heals cut your own Weakened Soul by 5 sec and gain +10% crit"),
        T("Penance", 1, "supporting", "instant-start heal on the move-stop; Renewed Hope trigger"),
        T("Twilight Focus", 3, "required", "70% chance not to lose cast time when hit"),
        T("Improved Renew", 3, "supporting", "+15% Renew while running"),
        T("Spell Warding", 5, "required", "-10% spell damage taken"),
        T("Blessed Recovery", 3, "required", "heals back 25% of big hits over 6 sec"),
        T("Holy Nova", 1, "supporting", "reveals and damages stealthed chasers; party top-up"),
        T("Improved Healing", 3, "supporting", "-15% on Penance and Heal"),
        T("Holy Binding", 1, "required", "bodyguard mode: Flash Heal the carrier, heal yourself 50%"),
        T("Holy Reach", 2, "filler", "row 4 completion; wider Nova radius"),
    ], [
        "Holy Reach 2 -> Inspiration 2 at row 3 for self armor on crit heals (keep Holy 15 before row 4).",
        "Meditation 3 -> Improved Mana Burn 2 + 1 elsewhere for carrier duels against healers."
    ], [
        (20, "Fear Ward baseline; Martyrdom and Silent Resolve"),
        (24, "Soul Warding: cooldown-free self shield"),
        (30, "Improved Inner Fire, Penance"),
        (39, "Renewed Hope 5/5: self shield cadence engine on"),
        (60, "Holy 21: Spell Warding, Blessed Recovery, Holy Binding")
    ]),
    "engine": {
        "loop": "Before contact: Inner Fire, Fear Ward, shield, Renew. Carrying: keep moving (Quickness), re-shield yourself whenever Weakened Soul ends; on a stop, Flash Heal or Penance yourself to cut Weakened Soul by 5 sec each and re-shield sooner. When melee catches you: Elune's Grace (misses do not eat Inner Fire charges), Psychic Scream, Levitate over drops. Crits taken give Martyrdom and Blessed Recovery automatically. Bodyguard mode: stay with the carrier, shield and Renew them, Flash Heal them (Holy Binding heals you), Holy Nova on stealthed chasers.",
        "resource": "Mana is spent on instants (Mental Agility, Soul Warding) while moving; incoming hits produce free value (Martyrdom, Blessed Recovery). Inner Fire charges are a visible durability clock.",
        "reinforcement": "Elune's Grace's misses protect Inner Fire charges; Inner Fire armor reduces what hits; shields stop cast interruption so self heals land; Renewed Hope turns those self heals into faster shields. Silent Resolve and Fear Ward cover crowd control that would otherwise end the carry.",
        "limits": "Battleground stealth or Shadowmeld likely drops a carried flag ([Community] classic behavior), so Shadowmeld is for bodyguard mode only. Damage output is low. Elune's Grace has a 5 min cooldown. Focused burst from several players still wins."
    },
    "advantage": "[Interpretation] More self-sustaining under melee pressure than a conventional healer carrier, because shields recur and hits generate healing and pushback immunity. Better bodyguard than a pure healer because Holy Binding heals two people per Flash Heal.",
    "tradeoffs": "Little offense; slow solo leveling. Niche outside objective PvP. Interesting and fun for battleground-focused play, limited elsewhere.",
    "effectiveness": eff(
        solo_leveling=("LI", "low damage talents; relies on Smite, wand and Starshards"),
        solo_elites=("MO", "very hard to kill, slow to kill"),
        sustained_grinding=("LI", "slow kills"),
        dungeons=("MO", "competent off-healer; self-sufficient"),
        healing=("MO", "shields and Holy Binding; no throughput talents"),
        tanking=("NA", "not a tank"),
        world_pvp=("MO", "hard to kill; can escort but not chase"),
        battlegrounds=("ST", "flag carrying and carrier bodyguarding are the design target"),
        exploration=("MO", "survives hostile zones; Levitate and Quickness"),
        resource_efficiency=("ST", "instants with stacked discounts; hits create free healing"),
        survivability=("EX", "cooldown-free self shield with compressed Weakened Soul, Inner Fire, Elune's Grace, Spell Warding, Blessed Recovery"),
        equipment_accessibility=("ST", "Stamina and Intellect cloth; battleground rewards")
    ),
    "confidence": {
        "documented": "high: Elune's Grace, Inner Fire charges, PW:S text, Martyrdom, Blessed Recovery, Renewed Hope from client text",
        "structural": "high: allocation passes talent_check",
        "speculative": "medium: real carry durability against coordinated teams is untested"
    },
    "professions": [
        {"name": "Leatherworking", "primary": True, "kind": "crafting_convenience", "benefit": "Speed saddles (mount speed for node rotation) and temporary bracer armor kits (Stamina); whether they are crafter-only is [Unknown]."},
        {"name": "Skinning", "primary": True, "kind": "economic", "benefit": "Feeds Leatherworking."}
    ],
    "equipment": {
        "weapons": "Staff (Stamina) or mace and off-hand; wand.",
        "stats": "Stamina, armor, Intellect.",
        "essential": "Stamina cloth.",
        "optional": "Bracer armor kits; battleground trinkets.",
        "consumables": "Healing potions (Alchemy not required).",
        "affordable": "Battleground reward and quest gear.",
        "aspirational": "PvP Stamina sets."
    },
    "blind_spot": {
        "conventional": "Druids and warriors carry flags; priests heal from behind.",
        "different": "The priest carries or bodyguards, using a self shield loop and hit-triggered talents.",
        "advantage_where": "Flag battlegrounds, objective escorts.",
        "conventional_better_where": "Anything needing speed bursts (no Sprint or Travel Form) or damage.",
        "similar_exists": "Priest flag carrying is an occasional community curiosity; no Forever build was checked. " + NO_SEARCH,
        "why_overlooked": "Elune's Grace and Renewed Hope's self-use are not obvious carrier tools."
    },
    "recommendation": "A battleground side spec for Howl Cipher rather than a main. Worth playing if battlegrounds become the main activity at 60.",
    "open_questions": [
        "Does Renewed Hope count heals the priest casts on itself?",
        "Does Elune's Grace's miss chance stack with Quickness dodge, and do dodges count toward its 3 misses?",
        "Does Shadowmeld or Levitate drop a carried flag in Forever?"
    ],
    "active_character": "Howl Cipher",
    "sources": [SRC_TAL, SRC_SPELL, SRC_GROUND, NO_SEARCH]
})

# ---------------------------------------------------------------- 006 Ossuary Ledger
builds.append({
    "id": "C1-PRI-006",
    "name": "Ossuary Ledger",
    "race": "Night Elf", "class": "Priest",
    "archetype": "hit-tuned Holy damage priest with Shackle Undead lockdown",
    "environments": ["solo questing", "solo elites", "five-player dungeons", "exploration"],
    "objective": "Make Shackle Undead reliable enough to be the center of undead fights (Holy Precision hit, Inner Focus re-shackles) and kill the other target with Holy Fire and Smite from extended range.",
    "novelty": {
        "classification": "meaningful_variant",
        "related_ids": ["H2P-PRI-001", "H1-PRI-002", "CA-PRI-DISC-SMITE", "CA-PRI-MIND-CONTROL"],
        "rationale": "The Smite/Holy Fire offense converges with the historical Power in Light families, but the Shackle Undead control layer (Holy school, so Holy Precision applies) is new.",
        "assessment": "H2P-PRI-001 and H1-PRI-002 use Power in Light offense with Penance and Litany; this one has no Penance, no Litany, adds Holy Precision for Shackle reliability and Holy Reach range kiting. Merges Phase C Ossuary Ledger and Quarantine Chaplain. Classified as a variant, not a new discovery, because the damage loop is familiar."
    },
    "generated_by": gen([PC.format(2, 2), PC.format(1, 3), PA.format(0, 0)]),
    "why_claude_chose_it": "Shackle Undead is Holy school (client), 1.5 sec cast, up to 50 sec, broken by any damage, one target at a time. Holy Precision (+18% Holy hit at 3/3 per the sheet) raises the chance a shackle lands on a higher-level elite. The same talent raises Smite and Holy Fire hit, which also gets Divine Fury cast reduction, Searing Light and Power in Light damage, Holy Specialization crit and Holy Reach range. Undead-heavy Forever content (Plaguelands, Scholomance, Stratholme, Duskwood) is where this matters. Night Elf Starshards is Arcane, so it is the burst that undead with Holy resistance do not resist. The Holy 31 side still includes Spiritual Healing and Spirit of Redemption, so the build can back up a dungeon healer.",
    "talents": talents([
        T("Power in Light", 5, "required", "Smite +10% on targets with Holy Fire or SW:P"),
        T("Holy Precision", 3, "required", "Holy hit for Shackle Undead, Smite and Holy Fire"),
        T("Silent Resolve", 3, "supporting", "-30% threat; shorter stuns and fears from elites"),
        T("Martyrdom", 2, "supporting", "crits taken: no pushback on re-shackle casts"),
        T("Mental Strength", 3, "filler", "+6% Intellect"),
        T("Mental Agility", 3, "required", "-10% Smite, Holy Fire and instants"),
        T("Inner Focus", 1, "required", "free re-shackle or free crit Holy Fire"),
        T("Twilight Focus", 3, "required", "cast time protection for Shackle and Smite"),
        T("Holy Specialization", 5, "required", "+5% Holy crit"),
        T("Divine Fury", 5, "required", "Smite 2.0 sec, Holy Fire 3.0 sec"),
        T("Spell Warding", 2, "filler", "-4% spell damage taken; row gate"),
        T("Blessed Recovery", 3, "supporting", "solo elite survival"),
        T("Searing Light", 2, "required", "+5% Holy damage"),
        T("Holy Reach", 2, "required", "+20% Smite and Holy Fire range"),
        T("Spiritual Guidance", 5, "supporting", "Spirit to healing and some spell damage"),
        T("Spirit of Redemption", 1, "supporting", "dungeon insurance"),
        T("Spiritual Healing", 3, "supporting", "+10% healing for backup healing"),
    ], [
        "Mental Strength 3 -> Wand Specialization 2 + Twin Disciplines 1 for more solo uptime.",
        "Spell Warding 2 -> Holy Nova 1 + Inspiration 1, accepting that Nova breaks shackles (use only when no shackle is up)."
    ], [
        (14, "Shackle Undead learned earlier; Power in Light and Holy Precision taken first"),
        (20, "Mental Agility and Inner Focus (Discipline 10)"),
        (30, "Holy: Divine Fury, Holy Specialization"),
        (40, "Searing Light and Holy Reach: ranged Holy damage loop complete"),
        (60, "Spiritual Guidance, Spirit of Redemption, Spiritual Healing")
    ]),
    "engine": {
        "loop": "Pair of undead: Shackle the more dangerous one (Inner Focus if mana is short) -> Holy Fire the other from Holy Reach range -> Smite (Power in Light) -> Starshards -> SW:P and wand at low health; never AoE while a shackle is up. When the shackle breaks or resists, re-shackle under Martyrdom/Twilight Focus protection. Non-undead: the same Holy Fire -> Smite -> Starshards loop. Dungeon: assigned Shackle on undead pulls, backup heals with Spiritual Healing.",
        "resource": "Hit chance is treated as mana: each resisted Shackle is 150 mana and a dangerous add loose, so Holy Precision is spent on reliability. Mental Agility discounts Smite and Holy Fire.",
        "reinforcement": "Holy Precision, Holy Specialization, Searing Light, Divine Fury and Holy Reach all apply to the same Holy spells, so the control talent also powers the damage. Starshards fills the 30 sec burst slot independent of Holy resistance.",
        "limits": "Only one shackle at a time; any damage breaks it, including group AoE. Undead focus makes it situational; outside undead content it is a familiar Smite priest. Forsaken players are probably not valid targets ([Interpretation])."
    },
    "advantage": "[Interpretation] Turns undead elite pairs and undead dungeon pulls into one-at-a-time fights for a solo priest, with damage talents that double as control reliability.",
    "tradeoffs": "Situational by design; the Smite loop itself converges with existing builds. Not a strong main healer (no Improved Healing, PoM or Divine Aegis). Interesting but limited outside undead content.",
    "effectiveness": eff(
        solo_leveling=("ST", "Holy Fire -> Smite with full Power in Light, Divine Fury and Starshards"),
        solo_elites=("SI", "strong against undead elite pairs via Shackle; ordinary otherwise"),
        sustained_grinding=("MO", "no Spirit Tap or AoE"),
        dungeons=("SI", "valued crowd control in undead dungeons; backup healer elsewhere"),
        healing=("MO", "Spiritual Healing and Guidance, but no efficiency or group-heal talents"),
        tanking=("NA", "not a tank"),
        world_pvp=("LI", "Shackle does not affect Alliance-side enemies; only Holy damage remains"),
        battlegrounds=("LI", "control layer unused against players"),
        exploration=("SI", "useful in undead-infested zones"),
        resource_efficiency=("MO", "discounted Smite and Holy Fire; fewer wasted Shackle casts"),
        survivability=("MO", "Blessed Recovery, Martyrdom, Spirit of Redemption"),
        equipment_accessibility=("ST", "spell damage and hit cloth")
    ),
    "confidence": {
        "documented": "high: Shackle Undead is Holy school, 50 sec, one target, broken by damage (client); Holy Precision affects Holy spells",
        "structural": "high: allocation passes talent_check",
        "speculative": "medium: the share of Forever content that is undead is not measured"
    },
    "professions": [
        {"name": "Blacksmithing", "primary": True, "kind": "profession_exclusive", "benefit": "Portable Repair All on long undead dungeon and Plaguelands trips, and belt socket buckles; per the grounding these are Blacksmithing utilities. Whether others can use a portable repair is [Unknown]."},
        {"name": "Mining", "primary": True, "kind": "economic", "benefit": "Supplies Blacksmithing; Plaguelands nodes."}
    ],
    "equipment": {
        "weapons": "One-hand mace and off-hand, wand.",
        "stats": "Spell damage, spell hit, Intellect.",
        "essential": "Nothing rare.",
        "optional": "Spell hit gear reduces resisted shackles further.",
        "consumables": "Standard.",
        "affordable": "Quest cloth with spell damage.",
        "aspirational": "Dungeon spell damage cloth."
    },
    "blind_spot": {
        "conventional": "Shackle Undead is a dungeon assignment button.",
        "different": "Hit talents are bought to make Shackle the center of solo undead play.",
        "advantage_where": "Plaguelands, Scholomance, Stratholme, undead elite quests.",
        "conventional_better_where": "Every non-undead situation.",
        "similar_exists": "Shackle use in dungeons is standard; as a solo build focus it was not found. " + NO_SEARCH,
        "why_overlooked": "Hit is not usually considered a Holy priest stat."
    },
    "recommendation": "A situational spec for undead-heavy leveling (late 50s Plaguelands) and Scholomance/Stratholme runs. Interesting but limited; Mending Detonator is the better general choice.",
    "open_questions": [
        "Does Holy Precision affect Shackle Undead's chance to land?",
        "Does Shackle Undead work on Forsaken player characters in Forever?"
    ],
    "active_character": "Howl Cipher",
    "sources": [SRC_TAL, SRC_SPELL, SRC_RES, NO_SEARCH]
})

convergence = [
    {"dream_unit_ids": [PA.format(0, 1)], "historical_ids": ["H1-PRI-002", "H2P-PRI-003"],
     "note": "Litany Metronome is the Litany of Light alternating-heal engine already explored (and uses removed Binding Heal). Not published."},
    {"dream_unit_ids": [PA.format(0, 0), PA.format(3, 3)], "historical_ids": ["H2P-PRI-001", "H1-PRI-001"],
     "note": "Lightbrand Cycler and Moonshadow Alpha are Holy Fire -> Power in Light Smite/Penance offensive Discipline with Elune's Light, matching the historical Power in Light families."},
    {"dream_unit_ids": [PA.format(0, 2), PA.format(3, 2)], "historical_ids": ["H1-PRI-004", "H2P-PRI-002"],
     "note": "Eclipse Shard (Shadowform crit with Elune's Light and Starshards) and Spirit Battery (Shadowform Dark Inspiration) rediscover H1-PRI-004 and H2P-PRI-002. Dark Inspiration is reused without Shadowform in C1-PRI-003."},
    {"dream_unit_ids": [PA.format(1, 0)], "historical_ids": ["H2P-PRI-002"],
     "note": "Umbral Aggro Broker's combat Shadowmeld aggro drop is part of H2P-PRI-002; Shadowmeld's 2 min in-combat cooldown also makes 'aggro as a repeating resource' too slow to be a loop."}
]

fragments = [
    {"source": PA.format(2, 4), "idea": "Mooncourier with Unbreakable Will", "structural_reason": "Unbreakable Will does not exist in Forever's Priest trees.", "legal_alternative": "C1-PRI-005"},
    {"source": PA.format(1, 1), "idea": "Aegis Crit Lantern with Binding Heal", "structural_reason": "Binding Heal was removed (2 Nov notes); Holy Binding took its slot.", "legal_alternative": "C1-PRI-001"},
    {"source": PA.format(3, 0), "idea": "Tripwire Escort: pre-armed PoM/shield escort with Binding Heal", "structural_reason": "Binding Heal removed; the pre-arming idea survives as part of C1-PRI-002 and C1-PRI-005.", "legal_alternative": "C1-PRI-005"},
    {"source": PA.format(1, 2), "idea": "Plague Chorus Warden: Shadowform with heals as needed", "structural_reason": "Shadowform blocks healing spells and Binding Heal is removed; dropping out of form to heal is costly.", "legal_alternative": "C1-PRI-003"},
    {"source": PA.format(3, 4), "idea": "Canopy Prospector: non-combat traversal with Mind Vision, Mind Soothe, Levitate, Shadowmeld", "structural_reason": "The engine uses baseline spells and racials; talents barely matter, so it is a play style any spec can use rather than a build.", "legal_alternative": "none"},
    {"source": PC.format(0, 2), "idea": "Perimeter Hex: Psychic Scream fear-path zoning around objectives", "structural_reason": "Depends on steering fear paths by caster position, which is unverified and probably not controllable.", "legal_alternative": "none"},
    {"source": PC.format(2, 3), "idea": "Belfry Overwatch: Holy Reach plus Shadow Reach range defense from perches", "structural_reason": "Legal, but the advantage is +20% range on a few spells and depends on map geometry; too thin to stand as a build.", "legal_alternative": "none"},
    {"source": PC.format(2, 4), "idea": "Ironvow Reliquary: Dwarf melee-contact armor priest", "structural_reason": "Dwarf, not the active character; its Night Elf analog is C1-PRI-005.", "legal_alternative": "C1-PRI-005"},
    {"source": PC.format(0, 3), "idea": "Fearproof Arbiter: Dwarf 0-Shadow Mana Burn duelist", "structural_reason": "Fear Ward is now baseline for every race, so the Dwarf hook is gone; merged into the Night Elf denial build.", "legal_alternative": "C1-PRI-004"},
    {"source": PA.format(2, 3), "idea": "Scavenger Triage: self-healing only from bandages and potions", "structural_reason": "Bandages reportedly need First Aid skill (weakly sourced); the +25% consumable rule is universal, so this is not a build engine.", "legal_alternative": "none"},
    {"source": PA.format(3, 1), "idea": "Clockwork Shepherd: Engineering construct as tank", "structural_reason": "No verified Forever engineering construct that holds aggro.", "legal_alternative": "none"},
    {"source": PA.format(2, 2), "idea": "Last Rites: Spirit of Redemption objective dives", "structural_reason": "Spirit of Redemption ends in death (client text) and cannot move; useful only as an add-on, not an engine.", "legal_alternative": "none"},
    {"source": PC.format(1, 2), "idea": "Kennel Chaplain: heal a partner's pet as the tank", "structural_reason": "Valid play pattern (Prayer of Healing hits pets in Forever) but needs a pet-class partner; folded into C1-PRI-002.", "legal_alternative": "C1-PRI-002"},
    {"source": PA.format(0, 3), "idea": "Ironwand Pilgrim: wand + Spirit Tap leveling", "structural_reason": "A classic leveling pattern; its Spirit Tap part is evolved in C1-PRI-003 and wand specialization in C1-PRI-002.", "legal_alternative": "C1-PRI-003"}
]

notes = (
    "Howl Cipher top recommendation: C1-PRI-002 Mending Detonator. It is the one spec that heals five-player groups fully (Holy 31 with Prayer of Mending, Spiritual Healing, Inspiration) "
    "and levels quickly with the same buttons (Holy Fire -> Smite with Power in Light and Divine Fury, free Searing Light Holy Novas on packs, Starshards, wand). "
    "If the priority is the strongest single-target dungeon and battleground healing, C1-PRI-001 Soulclock Lantern is stronger on a tank or flag carrier but slower solo. "
    "C1-PRI-003 Moonwake Sexton is the best choice if Howl Cipher wants to quest like a Shadow priest and still heal dungeons without Shadowform's lockout; it is also the Phase D cross-model build. "
    "C1-PRI-004 Counterspy Relay is the world PvP and battleground spec. C1-PRI-005 and C1-PRI-006 are situational side specs. "
    "Night Elf-specific point that applies to every healer here: Starshards (1,800 Arcane damage over 6 sec, 30 sec cooldown, no talents needed) is a large, talent-free damage source, so Night Elf healer specs lose less solo speed than other races' healers. "
    "Historical options judged fairly: H2P-PRI-001 Elune Arcane-Light Battle-Mender remains a good offensive Discipline plus Litany healer for Howl Cipher and is the strongest historical pick; "
    "H1-PRI-002 (Litany/Starshards hybrid) is still a good concept but must swap out Binding Heal; H1-PRI-004 and H2P-PRI-002 are strong Shadowform damage specs but cannot heal while in form."
)

out = {"stream": "priest", "agent_model": "claude-opus-5-5", "builds": builds,
       "convergence": convergence, "fragments": fragments, "active_character_notes": notes}
(MISSION / "synthesis").mkdir(exist_ok=True)
(MISSION / "synthesis/builds_priest.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
print("wrote", len(builds), "builds")
