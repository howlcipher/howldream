"""Generate synthesis/builds_broader.json (broader-classes stream)."""
import json
import sys
from pathlib import Path

MISSION = Path(sys.argv[1])
OUT = MISSION / "synthesis" / "builds_broader.json"

PA = "hd-20261203-035513-9a0a4350faee"
PC = "hd-20261203-155010-3d882776ae94"
MODEL = "claude-opus-5-5"
SYNTH = "Claude Opus 5.5 synthesis agent (broader stream)"


def talent_index(cls):
    data = json.loads((MISSION / "research" / f"talents_{cls.lower()}.json").read_text())
    idx = {}
    for tree, ts in data["trees"].items():
        for t in ts:
            if not t.get("superseded"):
                idx[t["name"]] = (tree, t)
    return idx, list(data["trees"].keys())


def talents(cls, rows):
    """rows: list of (name, rank, role, note)."""
    idx, trees = talent_index(cls)
    out, split = [], {t: 0 for t in trees}
    for name, rank, role, note in rows:
        tree, t = idx[name]
        out.append({"name": name, "tree": tree, "row": t["row"], "rank": rank,
                    "max_rank": t["max_rank"], "points_required": 5 * (t["row"] - 1),
                    "role": role, "note": note})
        split[tree] += rank
    return split, out


def eff(**kw):
    keys = ["solo_leveling", "solo_elites", "sustained_grinding", "dungeons", "healing", "tanking",
            "world_pvp", "battlegrounds", "exploration", "resource_efficiency", "survivability",
            "equipment_accessibility"]
    assert set(kw) == set(keys), set(keys) ^ set(kw)
    return {k: {"rating": kw[k][0], "reason": kw[k][1]} for k in keys}


EX, ST, MO, SI, LI, II, NA = ("Exceptional potential", "Strong potential", "Moderate potential",
                              "Situational potential", "Limited potential",
                              "Insufficient information", "Not applicable")


def gen(units):
    return {"summary": "Claude Opus 5.5 via native HowlDream (Phase A/C) + Claude Opus synthesis agent",
            "dream_units": units, "models": [MODEL], "synthesis_agent": SYNTH}


builds = []

# ---------------------------------------------------------------- ROGUE 1 (Dwarf)
split, tl = talents("Rogue", [
    ("Setup", 3, "required", "dodges during Ghostly Strike's +15% dodge window roll a 45% bonus combo point"),
    ("Opportunity", 5, "required", "+20% Ambush, Garrote and Backstab damage"),
    ("Improved Ambush", 3, "required", "+45% crit chance on the stealthless Ambush"),
    ("Dirty Deeds", 2, "required", "Garrote no longer needs the rear arc and costs 20 less, so a Ghostly Strike-unlocked Garrote works face to face"),
    ("Initiative", 3, "required", "+1 combo point on Ambush or Garrote"),
    ("Premeditation", 1, "supporting", "2 free combo points; also the 20th Subtlety point for Preparation"),
    ("Ghostly Strike", 1, "required", "engine: +15% dodge for 7s and unlocks one Ambush or Garrote without Stealth"),
    ("Elusiveness", 2, "supporting", "Vanish and Blind cooldowns -90s: the escape layer"),
    ("Preparation", 1, "required", "resets Ghostly Strike, Gouge, Vanish, Evasion for a second unlock cycle"),
    ("Lightning Reflexes", 5, "required", "+5% dodge feeds Setup outside the Ghostly window"),
    ("Deflection", 3, "required", "+6% parry; prerequisite for Riposte"),
    ("Puncturing Wounds", 3, "supporting", "Backstab +30% crit and 45% bonus combo point when the rear arc is available (dungeons, post-Gouge)"),
    ("Precision", 3, "supporting", "+3% hit; Ambush and Gouge misses break the loop"),
    ("Endurance", 2, "supporting", "Sprint and Evasion cooldowns -60%"),
    ("Riposte", 1, "required", "parry -> 150% weapon damage and 6s disarm: the second counter trigger"),
    ("Improved Gouge", 3, "required", "+1.5s Gouge: the window to step behind for the unlocked Ambush"),
    ("Malice", 5, "supporting", "+5% crit with attacks and poisons; prerequisite for Lethality"),
    ("Lethality", 2, "supporting", "+20% crit bonus on Gouge, Backstab, Ghostly Strike"),
    ("Remorseless Attacks", 2, "supporting", "after a kill, +40% crit on the next Ghostly Strike/Ambush/Backstab: chain-pull opener"),
    ("Ruthlessness", 1, "filler", "finishers have a chance to add a combo point"),
])
builds.append({
    "id": "C1-ROG-001",
    "name": "Ghoststep Counter-Ambusher",
    "race": "Dwarf", "class": "Rogue",
    "archetype": "open-ground ambush duelist with counterattack combo points",
    "environments": ["solo elites", "world PvP", "battlegrounds", "five-player dungeons", "solo questing"],
    "objective": "Turn Ghostly Strike into a repeatable in-combat stealth opener (Ambush or frontal Garrote without Stealth) while its dodge window and parries convert incoming melee into combo points and disarms.",
    "novelty": {
        "classification": "substantial_evolution",
        "related_ids": ["H1-ROG-003", "H1-ROG-009", "H2P-ROG-001", "H1-ROG-015"],
        "rationale": "Cross-model synthesis: Claude Phase C's Gouge-pivot positional loop fused with Hydrogen's Setup/Riposte counter-duelist (H1-ROG-003) through Ghostly Strike's Forever-only stealthless Ambush/Garrote unlock.",
        "assessment": "H1-ROG-003 and H2P-ROG-001 take Ghostly Strike only for its dodge bonus; H1-ROG-009 regains stealth openers through combat Shadowmeld (Night Elf only). No catalog entry uses the Forever text 'next Ambush or Garrote within 7 sec does not require Stealth', or Dirty Deeds' frontal Garrote as an in-combat bleed opener, or Gouge as a reposition into an unlocked Ambush. The Hydrogen avoidance engine is kept, but its dodge window now also arms a stealth opener."},
    "generated_by": gen([f"{PC}/baseline/0/0/idea/1", f"{PA}/baseline/0/1/idea/1", f"{PA}/candidates/0/0/idea/0"]),
    "why_claude_chose_it": "The Forever Ghostly Strike tooltip quietly makes a stealth opener available in the middle of a fight. Stealth openers are where Subtlety's best talents (Improved Ambush, Initiative, Opportunity) sit, so the usual 'one big hit per fight' becomes 'one per Ghostly Strike cooldown'. The same button raises dodge by 15% for 7s, which is exactly the window Setup (H1-ROG-003's engine) wants. Dwarf was chosen over Gnome on purpose: Artisan's Precision protects the two hits the loop cannot afford to miss (Gouge and Ambush), and Stoneform answers the bleed/poison mirror rogue this build fights in world PvP. Assumption challenged: that Subtlety's opener talents are spent once per engagement.",
    "talents": {
        "split": split, "status": "complete_rank_verified", "status_note": "talent_check.py: OK", "talents": tl,
        "substitutions": [
            "Ruthlessness 1 -> Improved Slice and Dice 1 if finishers are mostly Slice and Dice.",
            "Puncturing Wounds 3 -> Improved Sprint 2 + Ruthlessness 1 for pure world PvP where the rear arc is rare.",
            "Remorseless Attacks 2 -> Improved Slice and Dice for long dungeon fights where kills are rare."],
        "leveling": [
            
            {"level": 19, "milestone": "Opportunity, Improved Ambush, Dirty Deeds, Initiative in place; stealth openers are strong but still once per fight."},
            {"level": 24, "milestone": "Ghostly Strike (Subtlety row 4, 15 Subtlety points if Subtlety is filled first): the stealthless Ambush/Garrote unlock turns on and the engine starts."},
            {"level": 30, "milestone": "Preparation (21st Subtlety point): two unlock cycles per hard fight. Combat side (Deflection, Riposte) fills in afterward."},
            {"level": 60, "milestone": "Riposte and Lethality complete the counter layer; Remorseless Attacks makes chain pulls open with a primed crit."}]},
    "engine": {
        "loop": "Ghostly Strike (front, 1 CP, +15% dodge 7s) -> either (a) frontal Garrote via Dirty Deeds (+1 CP Initiative, bleed running) or (b) Gouge (lengthened) -> step behind -> Ambush (+45% crit, +1 CP Initiative, +20% Opportunity) -> finisher. Dodges inside the Ghostly window roll Setup combo points; parries light Riposte (disarm 6s), during which the next Gouge/Ambush cycle is safer. Preparation resets Ghostly Strike and Gouge for a second cycle.",
        "resource": "Energy plus combo points that come from three sources other than builders: Initiative on the unlocked opener, Setup on dodges, Premeditation. [Interpretation] This means fewer Sinister Strike-style builders per finisher.",
        "reinforcement": "Ghostly Strike is both the defensive window and the opener key, so Setup and the Ambush share one 7s clock. Riposte's disarm covers the Gouge reposition against melee. Artisan's Precision plus Precision lower the miss chance on Gouge and Ambush [Documented: +1% and +3% hit]. Stoneform is the reset against enemy rogues' bleeds and poisons. Remorseless Attacks primes the first Ghostly Strike or Ambush of the next pull after a kill.",
        "limits": "[Unknown] Ghostly Strike's cooldown and Gouge's cooldown in Forever are not in the talent data; the cycle rate depends on them. [Unknown] Whether the unlocked Ambush still requires the rear arc (assumed yes; the frontal Garrote route does not). Gouge-immune or stun-immune elites, targets that turn instantly, and ranged enemies (no parries or dodges to farm) weaken the counter half."},
    "advantage": "A conventional Subtlety rogue spends its opener talents once per fight and needs Vanish or Shadowmeld to reuse them. This build re-arms the opener every Ghostly Strike, and does it while gaining dodge, so the burst arrives during a defensive window instead of costing one.",
    "tradeoffs": "No Hemorrhage, Death Mark, Venom or Mutilate; sustained single-target damage between cycles is plain. Combat side gives up Hack and Slash and Adrenaline Rush. The loop is positional and execution-heavy; it is interesting but may be limited against casters and hunters, who give no parries or dodges.",
    "effectiveness": eff(
        solo_leveling=(ST, "Gouge -> unlocked Ambush ends most single quest mobs early; Remorseless Attacks chains pulls."),
        solo_elites=(ST, "Elites swing at you, feeding Setup and Riposte; Gouge provides the rear arc that solo Backstab rogues lack."),
        sustained_grinding=(MO, "Energy-efficient openers, but no self-heal; downtime is normal rogue eating."),
        dungeons=(MO, "Rear arc is free behind a tank so Puncturing Wounds Backstab works; the counter half rarely triggers when not tanked."),
        healing=(NA, "No healing."),
        tanking=(LI, "Avoidance and disarm can hold a loose add briefly; not a tank."),
        world_pvp=(ST, "Melee classes feed Setup and Riposte; a second opener mid-fight surprises players who expect stealth to be spent. Stoneform vs rogue mirrors."),
        battlegrounds=(MO, "Good duelist at nodes; casters and hunters starve the counter engine."),
        exploration=(MO, "Standard rogue stealth; Find Treasure for chests."),
        resource_efficiency=(ST, "Combo points from Initiative, Setup and Premeditation reduce builder spending [Interpretation]."),
        survivability=(MO, "+15% dodge window, Endurance Evasion, Elusiveness Vanish and Stoneform; no self-heal."),
        equipment_accessibility=(ST, "Any dagger main hand for Ambush/Backstab; no weapon-type talent or rare item.")),
    "confidence": {
        "documented": "high: every talent effect quoted is in the verified talent text, including Ghostly Strike's stealthless Ambush/Garrote clause.",
        "structural": "high: allocation checked; no conflicting capstones.",
        "speculative": "medium: cooldowns of Ghostly Strike and Gouge and the Ambush facing rule are not in the data."},
    "professions": [
        {"name": "Engineering", "primary": True, "kind": "profession_exclusive", "benefit": "[Interpretation] Engineer-only gadgets (nets, stun devices) as a third control layer when Gouge is on cooldown; Gnome-free, so Dwarf gets no racial skill bonus here."},
        {"name": "Mining", "primary": True, "kind": "economic", "benefit": "Feeds Engineering; Mining camp upgrade adds melee AP [Documented in grounding]."},
        {"name": "First Aid", "primary": False, "kind": "crafting_convenience", "benefit": "Curatives that clear bleeds/poisons extend Stoneform's role between its cooldowns."}],
    "equipment": {
        "weapons": "Dagger main hand (Ambush, Backstab, Ghostly Strike 180% with a main-hand dagger); any fast off-hand.",
        "stats": "Hit up to the cap first (Precision + Artisan's Precision cover part), then Agility (dodge and crit both feed the engine), then AP.",
        "essential": ["Main-hand dagger"],
        "optional": ["Avoidance-leaning leather (Agility)", "Engineering control gadgets"],
        "consumables": ["Instant and crippling poisons (vendor)", "Bandages/curatives"],
        "affordable": "Quest and dungeon daggers at every bracket.",
        "aspirational": "A fast high-damage dungeon dagger; nothing proc-dependent."},
    "blind_spot": {
        "conventional": "Subtlety openers are a once-per-fight stealth burst; Combat avoidance is a separate defensive build.",
        "different": "Ghostly Strike links the two: the same 7s window is a dodge window for Setup and an armed stealth opener.",
        "advantage_where": "Solo elites and melee world PvP, where the enemy keeps swinging and you have no tank to give you the rear arc.",
        "conventional_better_where": "Long dungeon boss fights and against ranged classes, where Hemorrhage/Mutilate sustained damage wins.",
        "similar_exists": "No search performed (rate limit). Catalog: Ghostly Strike appears only as a dodge cooldown.",
        "why_overlooked": "The stealthless clause is new in Forever and sits on a talent players already file under 'defensive'."},
    "recommendation": "Worth trying from level 30, when Ghostly Strike arrives: test one Ghostly Strike -> frontal Garrote cycle on a quest elite. If the Ambush facing rule turns out to be relaxed, the Gouge step becomes optional and the build gets much stronger.",
    "open_questions": [
        "Does the Ghostly Strike-unlocked Ambush still require being behind the target?",
        "Ghostly Strike and Gouge cooldowns in Forever.",
        "Does Preparation reset Ghostly Strike (it says 'other Rogue abilities', so likely yes)?"],
    "hidden_gem": {
        "interaction": "Ghostly Strike arms a stealthless Ambush or Garrote for 7s while raising dodge 15%, so Setup combo points and the Subtlety opener talents fire in the same window.",
        "why": "It turns once-per-fight opener talents into a per-cooldown resource without needing Vanish or a racial, on any rogue race.",
        "where_it_loses": "Against ranged opponents and in long tanked fights; and if Forever keeps the rear-arc rule, the Ambush half needs Gouge.",
        "how_to_try": "At level 30 respec into Ghostly Strike with Dirty Deeds and Initiative; open a quest elite face to face with Ghostly Strike -> Garrote and watch whether Garrote accepts without Stealth."},
    "sources": ["research/talents_rogue.json (Ghostly Strike, Dirty Deeds, Initiative, Improved Ambush, Setup, Riposte, Puncturing Wounds, Improved Gouge, Remorseless Attacks)",
                "../wow-forever-2026-12-02/WOW_FOREVER_MECHANICS_GROUNDING.md (Dwarf racials)",
                f"{PC}/baseline.jsonl (Gouge-Pivot Backstabber)", "historical/historical_catalog.json (H1-ROG-003)"]})

# ---------------------------------------------------------------- ROGUE 2 (Gnome)
split, tl = talents("Rogue", [
    ("Master of Deception", 3, "required", "stealth detection resistance for pack-edge scouting"),
    ("Opportunity", 5, "supporting", "opener damage once the pull is shaped"),
    ("Dirty Tricks", 2, "required", "Sap and Blind cost -50%; prerequisite for Quick Getaway"),
    ("Camouflage", 3, "supporting", "faster stealth movement and shorter Stealth cooldown between Saps"),
    ("Serrated Blades", 3, "supporting", "9% armor ignore, Rupture +30%; prerequisite for Hemorrhage"),
    ("Quick Getaway", 2, "required", "engine: two Sapped targets at once, +30% speed for 3s after each Sap"),
    ("Elusiveness", 2, "required", "Vanish and Blind cooldowns -90s: a third and fourth control slot per pull"),
    ("Ghostly Strike", 1, "supporting", "dodge window when the leftover add turns on the rogue"),
    ("Preparation", 1, "required", "resets Blind and Vanish for an emergency second control set"),
    ("Hemorrhage", 1, "supporting", "builder for the damage phase after control"),
    ("Efficient Strikes", 2, "supporting", "Hemorrhage costs 5 less"),
    ("Lightning Reflexes", 3, "supporting", "dodge"),
    ("Precision", 3, "supporting", "+3% hit"),
    ("Improved Sprint", 2, "supporting", "Sprint clears snares: exit after a failed Sap"),
    ("Endurance", 2, "supporting", "Sprint and Evasion -60% cooldown"),
    ("Deflection", 3, "filler", "parry while peeling"),
    ("Improved Gouge", 3, "required", "longer Gouge: the fifth control tool, usable on a loose add"),
    ("Malice", 5, "supporting", "crit"),
    ("Ruthlessness", 3, "filler", "combo point from finishers"),
    ("Lethality", 2, "filler", "Hemorrhage/Gouge crit damage"),
])
builds.append({
    "id": "C1-ROG-002",
    "name": "Twin-Sap Pull Architect",
    "race": "Gnome", "class": "Rogue",
    "archetype": "dungeon pull-shaper and stealth infiltrator",
    "environments": ["five-player dungeons", "exploration", "battlegrounds"],
    "objective": "Use the rogue's energy and cooldowns as a control budget that removes two pack members by Sap and a third by Blind or gadget before the tank pulls.",
    "novelty": {
        "classification": "meaningful_variant",
        "related_ids": ["H1-ROG-013", "H1-ROG-014", "H1-ROG-019", f"CA-ROG-SAP-CONTROL"],
        "rationale": "Phase A's Quiet Room (shortlisted) made concrete with Quick Getaway's two-target Sap, a talent no catalog build uses.",
        "assessment": "H1-ROG-013 spends Eureka! on debuff finishers, H1-ROG-014 pre-Saps one healer, H1-ROG-019 uses cheap Sap for farming. Here the second simultaneous Sap plus Elusiveness Blind and Preparation make a whole-pack control plan; Gnome Engineering adds a further gadget slot. Same family as historical control rogues, so it is a variant, not a new engine."},
    "generated_by": gen([f"{PA}/candidates/0/3/idea/1", f"{PA}/candidates/0/1/idea/0"]),
    "why_claude_chose_it": "The user wants Gnome Rogue and Engineering in a role that is about playing well rather than parsing. Quick Getaway's 'one more Sap target' is a small tooltip that changes how a five-player pack is handled: two of four mobs removed before anyone is hit. Gnome contributes Engineering Specialization for gadget control and Escape Artist for the exit; Eureka! is deliberately not the engine. Assumption challenged: that a dungeon rogue's value is damage.",
    "talents": {
        "split": split, "status": "complete_rank_verified", "status_note": "talent_check.py: OK", "talents": tl,
        "substitutions": ["Lethality 2 -> Remorseless Attacks 2 for solo questing.",
                          "Deflection 3 -> Riposte is not affordable without dropping Ghostly Strike; keep Deflection as filler."],
        "leveling": [
            {"level": 20, "milestone": "Dirty Tricks: Sap and Blind at half cost."},
            {"level": 30, "milestone": "Quick Getaway: two Saps at once. The engine turns on."},
            {"level": 40, "milestone": "Preparation: second Blind and Vanish per pull."}]},
    "engine": {
        "loop": "Scout in stealth (Master of Deception, Camouflage) -> Sap target 1, Quick Getaway speed to the far side -> Sap target 2 -> mark a third for Blind or an Engineering gadget -> tank pulls the rest -> Hemorrhage/finisher damage phase; Preparation resets Blind/Vanish if a Sap breaks early.",
        "resource": "Energy as control budget (Dirty Tricks halves Sap/Blind cost) and cooldowns (Elusiveness, Preparation).",
        "reinforcement": "Expansive Mind +5% energy pays for the control opener and still leaves energy for damage [Interpretation]. Engineering Specialization raises Engineering skill for gadget access [Documented racial]. Escape Artist frees the rogue if a patrol roots it.",
        "limits": "Sap needs humanoid-type targets (vanilla rule, [Unknown] in Forever) and out-of-combat targets; it breaks on damage, so group discipline matters. AoE tanks will break Saps."},
    "advantage": "Turns pulls that would need a mage's Polymorph or careful line-of-sight into routine pulls; this matters most in groups without a mage.",
    "tradeoffs": "Personal damage is low (no Mutilate, Adrenaline Rush, Death Mark). Depends on group cooperation; interesting but limited in solo play.",
    "effectiveness": eff(
        solo_leveling=(LI, "Control tools are wasted on single mobs; damage is mediocre."),
        solo_elites=(MO, "Two Saps split elite camps into single pulls."),
        sustained_grinding=(LI, "Low damage."),
        dungeons=(ST, "Removing two or three mobs from a pack before the pull is a direct group safety gain."),
        healing=(NA, "None."), tanking=(NA, "Not a tank."),
        world_pvp=(MO, "Two Saps on a pair of gatherers; then Blind and Escape."),
        battlegrounds=(MO, "Double-Sap node defenders before allies arrive."),
        exploration=(ST, "Quick Getaway's speed after each Sap moves through patrols."),
        resource_efficiency=(MO, "Half-cost Sap/Blind; damage phase is unremarkable."),
        survivability=(MO, "Vanish/Blind cooldowns -90s, Preparation, Sprint snare removal, Escape Artist."),
        equipment_accessibility=(EX, "No weapon-type dependence.")),
    "confidence": {"documented": "high: Quick Getaway, Dirty Tricks, Elusiveness, Preparation are in the verified text.",
                   "structural": "high: checker OK.",
                   "speculative": "medium: Sap target-type rules and gadget availability in Forever are unverified."},
    "professions": [
        {"name": "Engineering", "primary": True, "kind": "profession_exclusive", "benefit": "[Interpretation] Engineer-only control devices as a third control slot; Gnome Engineering Specialization raises skill."},
        {"name": "Mining", "primary": True, "kind": "economic", "benefit": "Feeds Engineering."}],
    "equipment": {"weapons": "Any one-hand pair; dagger main hand helps Hemorrhage (145%).", "stats": "Hit, then Agility.",
                  "essential": ["None rare"], "optional": ["Engineering control gadgets"],
                  "consumables": ["Vendor poisons"], "affordable": "Any quest weapons.", "aspirational": "None needed."},
    "blind_spot": {"conventional": "Rogue in dungeons = damage dealer who Saps once.",
                   "different": "Two simultaneous Saps and halved Blind cost make pull control the job.",
                   "advantage_where": "Groups without a mage or with a fragile healer.",
                   "conventional_better_where": "Easy AoE pulls and boss fights.",
                   "similar_exists": "No search performed. Catalog has single-Sap control rogues.",
                   "why_overlooked": "Quick Getaway sits next to damage talents players prefer."},
    "recommendation": "Worth trying at 30 in a dungeon-focused group; not a solo leveling spec.",
    "open_questions": ["Does Sap still only work on humanoids in Forever?", "Which Forever Engineering gadgets require the profession to use?"],
    "sources": ["research/talents_rogue.json (Quick Getaway, Dirty Tricks, Elusiveness)", f"{PA} Quiet Room unit"]})

# ---------------------------------------------------------------- MAGE 1 Spell-Sink
split, tl = talents("Mage", [
    ("Arcane Resilience", 3, "required", "armor = 75% of Intellect: melee mitigation also reads Intellect"),
    ("Wand Specialization", 2, "supporting", "+25% wand damage for mana-free finishing during five-second-rule gaps"),
    ("Magic Absorption", 2, "required", "engine: +10 all resistances; fully resisted spells restore 2% of total mana (max 1/s)"),
    ("Arcane Concentration", 5, "required", "clearcasts; prerequisite for Arcane Meditation"),
    ("Arcane Subtlety", 1, "filler", "-resistance on own spells"),
    ("Arcane Geometry", 2, "supporting", "+6 yd Arcane range for Counterspell [Assumption: Counterspell is Arcane]"),
    ("Arcane Shielding", 2, "required", "Mana Shield drains 33% less mana per damage; Mage Armor resistances +50%"),
    ("Improved Counterspell", 2, "required", "Counterspell silences 4s"),
    ("Arcane Meditation", 3, "required", "50% regen while casting"),
    ("Presence of Mind", 1, "supporting", "instant Polymorph or emergency cast"),
    ("Arcane Mind", 5, "required", "+10% Intellect: bigger pool for Mana Shield and Magic Absorption's 2%"),
    ("Arcane Instability", 3, "supporting", "+3% damage and crit"),
    ("Frost Warding", 2, "required", "Frost Ward 20% chance to negate the warded spell; Ice Barrier/Frost Ward absorb +20%"),
    ("Precision", 3, "supporting", "+6% spell hit"),
    ("Frostbite", 3, "supporting", "chill -> freeze for peel"),
    ("Improved Frost Nova", 2, "supporting", "Nova cooldown -4s"),
    ("Permafrost", 3, "supporting", "longer chills"),
    ("Ice Shards", 1, "filler", "frost crit damage"),
    ("Frost Channeling", 3, "supporting", "Frost spells -15% mana"),
    ("Ice Block", 1, "supporting", "last resort"),
    ("Arctic Reach", 2, "filler", "Frost Nova radius"),
])
builds.append({
    "id": "C1-MAG-001",
    "name": "Spell-Sink Warden",
    "race": "Gnome", "class": "Mage",
    "archetype": "anti-caster attrition mage",
    "environments": ["battlegrounds", "world PvP", "five-player dungeons"],
    "objective": "Make enemy spellcasting fund the mage: resisted spells refund mana, landed damage drains a cheaper Mana Shield, and Counterspell shuts the rest.",
    "novelty": {
        "classification": "substantial_evolution",
        "related_ids": ["H1-MAG-003", "H1-MAG-005"],
        "rationale": "Cross-model synthesis: Claude Phase C's Ward-Wall Spellbreaker (Magic Absorption resist-to-mana) closed into a loop with Hydrogen H1-MAG-003's mana-as-health Mana Shield.",
        "assessment": "H1-MAG-003 converts the gnome mana pool into health but refills it with Fire crit refunds. Here the refill comes from the opponent: every fully resisted spell returns 2% of total mana, and Arcane Shielding raises Mage Armor resistances by 50% while making Mana Shield 33% cheaper. Magic Absorption, Frost Ward negation and Improved Counterspell appear in no catalog build."},
    "generated_by": gen([f"{PC}/baseline/0/0/idea/2", f"{PA}/candidates/0/2/idea/0"]),
    "why_claude_chose_it": "Arcane Shielding has two halves; Hydrogen used only the Mana Shield half. The Mage Armor half (+50% resistances) pairs with Magic Absorption's resist refund, so one talent now feeds both the mana-health pool and its refill. Intellect becomes armor (Arcane Resilience), shield capacity (mana) and resist income (2% of a larger pool). Gnome adds Expansive Mind +5% mana and Escape Artist against the roots casters use to hold a mage. Assumption challenged: that a mage beats casters only by out-ranging them.",
    "talents": {
        "split": split, "status": "complete_rank_verified", "status_note": "talent_check.py: OK", "talents": tl,
        "substitutions": ["Arcane Geometry 2 -> Improved Channeling 2 if Counterspell turns out not to be Arcane-school for range purposes."],
        "leveling": [
            {"level": 20, "milestone": "Magic Absorption and Arcane Concentration."},
            {"level": 25, "milestone": "Arcane Shielding and Improved Counterspell (row 4): the loop turns on."},
            {"level": 40, "milestone": "Arcane Mind and Instability complete; Frost side (Frost Warding, Ice Block) fills 41-60."}]},
    "engine": {
        "loop": "Mage Armor (resistances x1.5) and Frost Ward up -> enemy caster opens; full resists refund 2% max mana each (1/s cap) -> landed hits drain Mana Shield at -33% mana per damage -> Counterspell (4s silence) the healer or main caster -> Polymorph a second -> wand or Frostbolt finish while Arcane Meditation regenerates.",
        "resource": "Mana is both health (Mana Shield) and ammunition, and part of its income is the opponent's casting.",
        "reinforcement": "Arcane Mind and Expansive Mind enlarge the pool, which enlarges both Mana Shield capacity and each 2% refund. Arcane Resilience makes the same Intellect into armor against melee.",
        "limits": "[Unknown] Full-resist frequency in Forever and whether Frost Ward negation counts as a full resist. Resist rolls only help against spells; physical damage drains the shield at the normal cheaper rate. 1/s cap on refunds."},
    "advantage": "Against caster-heavy groups the mage should last longer per mana than a burst mage, and denies healers with a 4s silence.",
    "tradeoffs": "Low burst; poor into rogues and warriors except for Frost peel. The resist refund is probabilistic. Interesting but likely situational.",
    "effectiveness": eff(
        solo_leveling=(MO, "Safe Frostbolt/wand leveling; nothing special."),
        solo_elites=(SI, "Strong only against caster elites."),
        sustained_grinding=(MO, "Arcane Meditation and wand finishes."),
        dungeons=(SI, "Counterspell duty on caster packs."),
        healing=(NA, "None."), tanking=(LI, "Can hold a caster mob on itself briefly."),
        world_pvp=(ST, "Caster duels: priests, warlocks, shamans feed the resist refund."),
        battlegrounds=(ST, "Healer silence plus a long-lasting shield on contested nodes."),
        exploration=(MO, "Standard mage mobility."),
        resource_efficiency=(ST, "Opponent-funded refunds plus 50% regen while casting [Interpretation]."),
        survivability=(ST, "Layered: resist, Mana Shield, Frost Ward, Ice Block, Nova, Escape Artist."),
        equipment_accessibility=(EX, "Intellect gear only; no rare items.")),
    "confidence": {"documented": "high: Magic Absorption, Arcane Shielding, Frost Warding texts verified.",
                   "structural": "high: checker OK.",
                   "speculative": "medium: resist frequency and Frost Ward interaction unknown."},
    "professions": [
        {"name": "Tailoring", "primary": True, "kind": "profession_exclusive", "benefit": "Cloak Embroidery (Stamina or spell power) on own cloak [Documented in grounding; exclusivity Interpretation]."},
        {"name": "Enchanting", "primary": True, "kind": "profession_exclusive", "benefit": "Self-only ring enchants (Intellect or Stamina) [Documented in grounding]."}],
    "equipment": {"weapons": "Staff or one-hand and off-hand; a wand.", "stats": "Intellect, Stamina, resistance gear where available.",
                  "essential": ["Wand"], "optional": ["Resistance gear for a specific enemy school"],
                  "consumables": ["Mana potions"], "affordable": "Quest cloth.", "aspirational": "None required."},
    "blind_spot": {"conventional": "Mage vs caster = burst first or kite.", "different": "Absorb and refund the enemy's spells instead.",
                   "advantage_where": "Long fights against casters and healers.", "conventional_better_where": "Against melee and in fast burst games.",
                   "similar_exists": "No search performed.", "why_overlooked": "Magic Absorption looks like a minor resistance talent."},
    "recommendation": "Try at 30 in battlegrounds against caster-heavy teams; measure how often 'Resist' appears before committing.",
    "open_questions": ["Does Frost Ward's negation trigger Magic Absorption?", "Is Mage Armor baseline in Forever at the same level?"],
    "sources": ["research/talents_mage.json", f"{PC}/baseline.jsonl (Ward-Wall Spellbreaker)", "historical/historical_catalog.json (H1-MAG-003)"]})

# ---------------------------------------------------------------- MAGE 2 Rime Detonator
split, tl = talents("Mage", [
    ("Improved Frostbolt", 5, "required", "faster Frostbolt: the stacking spell"),
    ("Precision", 3, "supporting", "+6% hit"),
    ("Frostbite", 3, "supporting", "15% chill -> 5s freeze"),
    ("Improved Frost Nova", 2, "supporting", "Nova cooldown -4s: freeze before detonation"),
    ("Ice Lance", 1, "required", "prerequisite for Fingers of Frost; empowered Lance adds Winter's Chill"),
    ("Frost Channeling", 3, "supporting", "Frost spells -15% mana"),
    ("Shatter", 3, "required", "+50% crit on Frozen targets: Nova -> Cone crits on the whole frozen pack"),
    ("Arctic Reach", 2, "required", "Cone of Cold and Frost Nova radius +20%"),
    ("Cold Snap", 1, "required", "second Nova + Cone cycle; prerequisite for Ice Barrier"),
    ("Fingers of Frost", 2, "required", "chill -> next 2 spells treat target as Frozen"),
    ("Improved Cone of Cold", 3, "required", "Cone of Cold +35% damage"),
    ("Winter's Chill", 5, "required", "engine: Frostbolt and FoF Ice Lance stack +20% Cone damage taken and +7% spell damage per stack, up to 5"),
    ("Ice Barrier", 1, "required", "absorb, +15/+5% Frost damage, no pushback: lets the mage stand point-blank"),
    ("Arcane Resilience", 3, "supporting", "Intellect -> armor for the point-blank phase"),
    ("Improved Channeling", 2, "filler", "row 1 point toward Arcane row 2"),
    ("Arcane Concentration", 5, "required", "clearcasts; prerequisite for Arcane Meditation"),
    ("Missile Barrage", 2, "supporting", "Frostbolt 20% -> free fast Arcane Missiles while stacks build"),
    ("Arcane Subtlety", 2, "filler", "row 2 points"),
    ("Magic Absorption", 1, "filler", "resistances"),
    ("Arcane Meditation", 2, "supporting", "regen while casting"),
])
builds.append({
    "id": "C1-MAG-002",
    "name": "Rime Detonator",
    "race": "Gnome", "class": "Mage",
    "archetype": "charge-and-detonate point-blank Frost mage",
    "environments": ["solo elites", "five-player dungeons", "world PvP", "solo questing"],
    "objective": "Charge Winter's Chill on a target with Frostbolts at range, then step into point-blank and detonate a Shatter-critting Cone of Cold under Ice Barrier.",
    "novelty": {
        "classification": "genuine_new_discovery",
        "related_ids": ["H1-MAG-001", "H1-MAG-004"],
        "rationale": "Winter's Chill (a stored Cone of Cold multiplier) is in no catalog build; historical Frost mages spend Frozen states on Ice Lance or melee imbues.",
        "assessment": "H1-MAG-001 uses Shatter/Frozen for Coldflame Saber melee and Ice Lance; H1-MAG-004 fishes procs with Frostfire. Here Fingers of Frost is spent to add Winter's Chill stacks, the payoff is Cone of Cold (a spell no catalog build centers), and Ice Barrier's no-pushback clause makes the point-blank phase stable."},
    "generated_by": gen([f"{PC}/baseline/0/0/idea/4", f"{PA}/baseline/0/1/idea/2"]),
    "why_claude_chose_it": "Winter's Chill is a battery: each Frostbolt stores damage for the next Cone. That gives Frost a charge/discharge rhythm. Shatter makes the discharge better when Frost Nova has frozen the pack, so a single Cone is both the stored single-target payoff and a pack-wide crit. Gnome: Eureka! amplifies the non-periodic Cone (+10%) and discounts it; Escape Artist breaks the roots that would stop the step-in. It touches the user's caster/melee-range interest without relying on Coldflame Saber.",
    "talents": {
        "split": split, "status": "complete_rank_verified", "status_note": "talent_check.py: OK", "talents": tl,
        "substitutions": ["Improved Channeling 2 -> Wand Specialization 2 for wand finishing.",
                          "Magic Absorption 1 -> another Arcane row 1-2 rank; any keeps the row-4 gate."],
        "leveling": [
            {"level": 15, "milestone": "Frostbite, Improved Frost Nova: Nova + Cone leveling."},
            {"level": 25, "milestone": "Shatter, Arctic Reach, Ice Lance."},
            {"level": 30, "milestone": "Fingers of Frost, Improved Cone of Cold, Cold Snap (Frost row 5)."},
            {"level": 35, "milestone": "Winter's Chill (Frost row 6, if Frost is filled first): the stored detonation turns on."},
            {"level": 40, "milestone": "Ice Barrier (31st Frost point): stable point-blank phase; Arcane points follow."}]},
    "engine": {
        "loop": "Ice Barrier -> Frostbolt x3-5 as the target approaches (each adds a Winter's Chill stack; Fingers of Frost procs -> Ice Lance also adds stacks) -> Frost Nova when in range (Shatter armed on everything) -> Eureka! -> Cone of Cold detonation -> Cold Snap for a second Nova + Cone if needed.",
        "resource": "Stored stacks on the target (up to 5) and mana; Missile Barrage gives free Arcane Missiles on Frostbolt procs.",
        "reinforcement": "Fingers of Frost serves two payoffs (Ice Lance damage and an extra stack). Permafrost is not needed because Frostbite + Nova provide the freeze. Ice Barrier's +20% Frost damage while shielded also lifts the Cone.",
        "limits": "[Unknown] Whether Winter's Chill per-stack values are additive. Only the stacked target receives the bonus; other targets get Shatter but not stacks. Requires a target that comes to you or a freeze to walk into."},
    "advantage": "Front-loads damage into one Cone instead of relying on Ice Lance shatter windows, and that Cone also hits a frozen pack.",
    "tradeoffs": "Long setup (up to 5 Frostbolts). Engine only from level 35. No Comprehension melee payoff.",
    "effectiveness": eff(
        solo_leveling=(MO, "Engine arrives mid-leveling; before 35 it is a normal Nova/Cone frost mage."),
        solo_elites=(ST, "Elites come to you during the Frostbolt charge; one stored Cone ends the fight."),
        sustained_grinding=(ST, "Pack pulls: Nova + Shatter Cone on all, stacked target dies first."),
        dungeons=(MO, "Good on packs; threat risk from burst [Interpretation]."),
        healing=(NA, "None."), tanking=(NA, "None."),
        world_pvp=(ST, "Opponents closing on a mage take a stored detonation; Escape Artist protects the step-in."),
        battlegrounds=(MO, "Node defense against melee rushes."),
        exploration=(MO, "Standard."),
        resource_efficiency=(MO, "Frost Channeling, Missile Barrage free missiles, clearcasts."),
        survivability=(ST, "Ice Barrier with Cold Snap, Ice Block, Nova, Arcane Resilience armor."),
        equipment_accessibility=(EX, "Any caster gear.")),
    "confidence": {"documented": "high: Winter's Chill, Improved Cone of Cold, Ice Barrier texts verified.",
                   "structural": "high: checker OK; Fingers of Frost has Ice Lance.",
                   "speculative": "medium: stack math and Frozen-state interaction with Cone untested."},
    "professions": [
        {"name": "Engineering", "primary": True, "kind": "profession_exclusive", "benefit": "[Interpretation] Engineer-only gadgets as a non-mana root/stun when Nova and Cold Snap are both down; Gnome skill bonus."},
        {"name": "Tailoring", "primary": True, "kind": "profession_exclusive", "benefit": "Cloak Embroidery on own cloak; Cloth Scavenging supplies."}],
    "equipment": {"weapons": "Staff or one-hand + off-hand.", "stats": "Spell damage, Intellect, Stamina.",
                  "essential": [], "optional": ["Comprehension imbues (any)"], "consumables": ["Mana potions"],
                  "affordable": "Quest cloth.", "aspirational": "None required."},
    "blind_spot": {"conventional": "Frost mages kite and spend Frozen on Ice Lance.", "different": "Store damage for a point-blank Cone.",
                   "advantage_where": "Approaching melee and packs.", "conventional_better_where": "Pure kiting against ranged.",
                   "similar_exists": "No search performed.", "why_overlooked": "Cone of Cold is viewed as a leveling spell."},
    "recommendation": "Commit at 35 when Winter's Chill arrives; before then level as Nova/Cone frost.",
    "open_questions": ["Are Winter's Chill stacks consumed by any Cone or only one that hits the stacked target?",
                       "Does Eureka! multiply with Winter's Chill?"],
    "sources": ["research/talents_mage.json", f"{PC}/baseline.jsonl (Rime Bulwark)"]})

# ---------------------------------------------------------------- MAGE 3 Reservoir
split, tl = talents("Mage", [
    ("Improved Channeling", 5, "supporting", "Arcane Blast and Arcane Wrath 70% pushback protection"),
    ("Arcane Concentration", 5, "required", "clearcast on the most expensive stacked Blast"),
    ("Missile Barrage", 2, "required", "Arcane Blast 40% -> free fast Arcane Missiles"),
    ("Arcane Subtlety", 1, "filler", "spell resistance reduction"),
    ("Arcane Blast", 1, "required", "engine: each cast +12% Intellect as spell damage, cost +100%, 4 stacks, 18s"),
    ("Arcane Impact", 3, "supporting", "+6% Arcane crit"),
    ("Arcane Wrath", 1, "required", "payoff: +5% of maximum mana as spell damage"),
    ("Arcane Meditation", 3, "supporting", "50% regen while casting"),
    ("Presence of Mind", 1, "supporting", "instant Wrath or Blast; prerequisite for Arcane Power"),
    ("Arcane Mind", 5, "required", "+10% Intellect, +100% Arcane crit bonus"),
    ("Arcane Instability", 3, "supporting", "+3% damage and crit"),
    ("Arcane Power", 1, "supporting", "15s +30% damage, +30% cost: the short-fight opener"),
    ("Accelerant", 5, "required", "Arcane Wrath cast time -0.5s"),
    ("Incineration", 5, "supporting", "Arcane Blast +10% crit"),
    ("Precision", 3, "supporting", "+6% hit"),
    ("Frost Warding", 2, "filler", "Ice Barrier/Frost Ward absorb, armor"),
    ("Improved Frost Nova", 2, "supporting", "peel"),
    ("Permafrost", 3, "filler", "longer chills"),
])
builds.append({
    "id": "C1-MAG-003",
    "name": "Reservoir Capacitor",
    "race": "Gnome", "class": "Mage",
    "archetype": "maximum-mana burst caster",
    "environments": ["solo elites", "five-player dungeons", "exploration", "solo questing"],
    "objective": "Treat maximum mana and Intellect as damage stats: charge Arcane Blast stacks (Intellect as spell damage) inside Eureka!, then discharge with Arcane Wrath (5% of maximum mana as spell damage) and free Missile Barrage missiles.",
    "novelty": {
        "classification": "genuine_new_discovery",
        "related_ids": ["H1-MAG-003", "H1-MAG-005", f"CA-MAG-ARCANE-BLAST-CYCLE"],
        "rationale": "Merges Phase B's shortlisted Capacitor Arcanist (Arcane Blast charged in Eureka!) with Phase C's Arcane Wrath max-mana payoff; the catalog lists Arcane Blast stacking only as a fragment and has no Arcane Wrath.",
        "assessment": "H1-MAG-003 uses the larger gnome pool as health; here the same pool is a damage stat (Arcane Wrath) while current mana is the cost. Arcane Blast stacks convert Intellect to spell damage. Neither talent appears in any historical build."},
    "generated_by": gen([f"{PA}/candidates/0/2/idea/0", f"{PC}/baseline/0/0/idea/3", f"{PA}/candidates/0/3/idea/2"]),
    "why_claude_chose_it": "Gnome Expansive Mind (+5% max mana) is normally sustain. Arcane Wrath reads maximum, not current, mana, so a gnome's racial becomes damage, and spending mana does not weaken the payoff. Arcane Blast stacks read Intellect. Eureka! (-10% cost, +10% non-periodic damage) lands on the most expensive part of the cycle, the 3rd and 4th stacked Blasts. Comprehension Familiars (+Intellect companions per grounding) would add to both scalers [Interpretation].",
    "talents": {
        "split": split, "status": "complete_rank_verified", "status_note": "talent_check.py: OK", "talents": tl,
        "substitutions": ["Permafrost 3 -> Frostbite 3 for freeze peel."],
        "leveling": [
            {"level": 20, "milestone": "Arcane Blast (Arcane row 3)."},
            {"level": 25, "milestone": "Arcane Wrath (row 4): charge/discharge turns on."},
            {"level": 31, "milestone": "Arcane Mind (row 5); Arcane Power at the 31st Arcane point (level 40)."}]},
    "engine": {
        "loop": "Eureka! -> Arcane Blast x2-3 (stacks of 12% Int spell damage; Missile Barrage procs) -> Arcane Wrath (Accelerant-shortened; +5% max mana spell damage plus stacked Int bonus [Assumption: stack bonus applies to other spells]) -> free Arcane Missiles -> let stacks expire (18s) before cost spirals -> wand or Frost peel while mana recovers.",
        "resource": "Maximum mana (damage) vs current mana (cost) separated; Arcane Blast's +100% per stack is the throttle.",
        "reinforcement": "Expansive Mind and Arcane Mind raise both scalers; Arcane Concentration clearcasts are best spent on a 3-4 stack Blast.",
        "limits": "[Unknown] Whether Arcane Blast's spell damage buff applies to Arcane Wrath and Missiles. Stacked Blast cost spirals quickly; long fights are poor."},
    "advantage": "Short fights (solo elites, PvP burst) get a large stored burst that scales with stats gnome mages already stack.",
    "tradeoffs": "Weak sustain; deep Arcane leaves only 20 points of utility. Interesting but limited in long dungeon fights.",
    "effectiveness": eff(
        solo_leveling=(MO, "Fine burst per pull, mana-hungry."), solo_elites=(ST, "Short, decisive fights fit the charge cycle."),
        sustained_grinding=(LI, "Cost spiral."), dungeons=(MO, "Burst on pulls; threat risk."),
        healing=(NA, "None."), tanking=(NA, "None."),
        world_pvp=(MO, "Presence of Mind + Arcane Power opener; pushback protection."),
        battlegrounds=(MO, "Burst caster."), exploration=(MO, "Standard."),
        resource_efficiency=(LI, "Deliberately expensive cycle."), survivability=(LI, "Little defense beyond Nova."),
        equipment_accessibility=(EX, "Intellect gear only.")),
    "confidence": {"documented": "high: Arcane Blast, Arcane Wrath, Missile Barrage verified.", "structural": "high: checker OK.",
                   "speculative": "medium: cross-spell application of the Blast buff unknown."},
    "professions": [
        {"name": "Enchanting", "primary": True, "kind": "profession_exclusive", "benefit": "Self-only Intellect ring enchants raise both scalers."},
        {"name": "Tailoring", "primary": True, "kind": "profession_exclusive", "benefit": "Cloak Embroidery; Cloth Scavenging."}],
    "equipment": {"weapons": "Staff.", "stats": "Intellect first (unusual for a damage mage), then spell damage.", "essential": [],
                  "optional": ["Comprehension Familiar"], "consumables": ["Mana potions", "Intellect elixirs"],
                  "affordable": "Intellect quest cloth.", "aspirational": "None required."},
    "blind_spot": {"conventional": "Intellect is a mana stat.", "different": "Intellect and max mana are the damage stats.",
                   "advantage_where": "Short fights.", "conventional_better_where": "Long fights.",
                   "similar_exists": "No search performed.", "why_overlooked": "Arcane Blast is assumed to be a raid mana sink."},
    "recommendation": "Testable from 25; worth playing if Arcane Blast's buff carries to Wrath.",
    "open_questions": ["Does Arcane Blast's Intellect spell damage apply to Arcane Wrath?", "Do Comprehension Familiars' Intellect count for Arcane Wrath?"],
    "sources": ["research/talents_mage.json", f"{PA} Capacitor Arcanist", f"{PC}/baseline.jsonl (Reservoir Wrathcaller)"]})

# ---------------------------------------------------------------- DRUID
split, tl = talents("Druid", [
    ("Furor", 5, "required", "engine: entering Cat restores last Cat energy +10 energy per second spent outside Bear, up to 100; +10 rage on Bear shift"),
    ("Feral Swiftness", 2, "supporting", "Cat speed and dodge"),
    ("Thick Hide", 3, "supporting", "form armor"),
    ("Sharpened Claws", 2, "required", "+6% form crit; prerequisite for Blood Frenzy"),
    ("Savage Fury", 2, "supporting", "+10% Claw/Rake/Shred"),
    ("Shredding Attacks", 1, "filler", "cheaper Shred"),
    ("Blood Frenzy", 2, "required", "Cat combo-point crits add a combo point: the 100-energy dump converts fast"),
    ("Predatory Strikes", 3, "supporting", "form AP"),
    ("Natural Instinct", 2, "required", "spell healing +25% of Intellect: the caster half scales"),
    ("Heart of the Wild", 5, "supporting", "+10% Intellect; Cat Strength"),
    ("Natural Shapeshifter", 3, "required", "shapeshift mana -30%: each swap is cheap"),
    ("Reflection", 3, "supporting", "regen while casting"),
    ("Bloom", 1, "required", "expiring Rejuvenation/Regrowth heals 100% Spirit: heals land while in Cat"),
    ("Gift of Nature", 5, "supporting", "+10% healing"),
    ("Improved Rejuvenation", 3, "supporting", "Rejuvenation +15%"),
    ("Swiftmend", 1, "required", "instant consume of a HoT during the caster window"),
    ("Living Spirit", 3, "supporting", "+15% Spirit: bigger Bloom"),
    ("Genesis", 5, "supporting", "+10% periodic healing and damage"),
])
builds.append({
    "id": "C1-DRU-901",
    "name": "Furor Battery Warden",
    "race": "Night Elf", "class": "Druid",
    "archetype": "caster-time-charges-cat hybrid off-healer",
    "environments": ["five-player dungeons", "solo elites", "world PvP", "battlegrounds", "solo questing"],
    "objective": "Make every second spent healing in caster form charge Cat energy (Furor's 10 per second), so the druid alternates full-energy Cat bursts with HoT/Bloom windows and wastes neither.",
    "novelty": {
        "classification": "substantial_evolution",
        "related_ids": ["H1-DRU-001", "H1-DRU-002", "CA-DRU-MELD-FORMSWAP"],
        "rationale": "Cross-model synthesis: Claude's shortlisted Moonshadow Switchblade form-swap (combat Shadowmeld as the aggro bridge) with Hydrogen's Bloom pre-HoT escort (H1-DRU-002), powered by Forever Furor's time-outside-form energy, which no catalog build uses.",
        "assessment": "H1-DRU-001 weaves without powershifting by spending mana for energy (Shifting Power). Furor instead converts time spent outside Cat (casting, healing) into energy, so the caster phase is itself the cat resource and costs no mana. H1-DRU-002's Bloom keeps healing while the druid is in Cat."},
    "generated_by": gen([f"{PA}/candidates/0/0/idea/3", f"{PA}/baseline/0/1/idea/4"]),
    "why_claude_chose_it": "Forever's Furor text is a battery: 'restores 100% of the Energy you had when last in Cat Form, plus 10 Energy per second spent outside Bear Form, up to 100'. Ten seconds of caster healing is a full Cat bar. Bloom and Genesis make the HoTs placed in that window keep working in Cat. Natural Instinct (+25% Intellect as healing) and Natural Shapeshifter (-30% shift cost) make both halves cheap. Night Elf: Shadowmeld in combat drops aggro when shifting out to heal (Moonshadow's idea), Elune's Light lines up with the 100-energy dump.",
    "talents": {
        "split": split, "status": "complete_rank_verified", "status_note": "talent_check.py: OK", "talents": tl,
        "substitutions": ["Genesis 5 -> Starlight Wrath for more caster damage while charging.",
                          "Living Spirit 3 -> Tranquil Spirit for cheaper Healing Touch."],
        "leveling": [
            {"level": 10, "milestone": "Furor: the battery works from the first talent points."},
            {"level": 20, "milestone": "Cat Form available; caster-to-Cat at full energy."},
            {"level": 30, "milestone": "Bloom and Natural Shapeshifter (Restoration rows 2-3)."},
            {"level": 45, "milestone": "Swiftmend and Living Spirit; Feral side (Blood Frenzy) completes by 60."}]},
    "engine": {
        "loop": "Caster: Rejuvenation + Regrowth on self/ally (Bloom primed), Wrath or Moonfire while energy charges (10/s) -> Cat at up to 100 energy -> Rake/Claw/Shred burst with Blood Frenzy extra combo points -> finisher -> when energy is low or someone needs healing: Shadowmeld (drop aggro) or just shift -> Swiftmend/refresh HoTs (Furor recharges) -> repeat. Bear shift gives +10 rage when an add needs holding.",
        "resource": "Time out of form converts to energy; mana pays only for spells and discounted shifts.",
        "reinforcement": "HoTs and Bloom keep healing during the Cat phase; Furor makes the caster phase recharge Cat; Blood Frenzy spends the 100 energy efficiently; Natural Instinct scales the heals off Intellect gear the Cat half does not need [Interpretation].",
        "limits": "[Unknown] Whether Furor's 'energy per second outside Bear' accrues in combat and during travel form. Shift global cooldowns cost time. Shapeshift mana still matters on long fights."},
    "advantage": "Unlike a pure Feral, idle healing time is not wasted energy; unlike a Shifting Power weaver, energy costs no mana.",
    "tradeoffs": "Neither half is top-tier; no Wild Growth, Lacerate, Leader of the Pack. Best as a dungeon off-healer/DPS, not a main healer.",
    "effectiveness": eff(
        solo_leveling=(ST, "HoT, fight in Cat, Bloom heals mid-fight; low downtime."),
        solo_elites=(MO, "Alternation plus Shadowmeld resets."),
        sustained_grinding=(ST, "Mana-light cycle with self-HoTs."),
        dungeons=(MO, "Off-healer who contributes Cat damage between heals."),
        healing=(MO, "HoTs, Bloom, Swiftmend; no deep Resto capstone."),
        tanking=(LI, "Emergency Bear with Furor rage."),
        world_pvp=(MO, "Heal-in-caster, burst-in-Cat; Moonkin-free."),
        battlegrounds=(MO, "Flexible support."),
        exploration=(MO, "Cat stealth, Feral Swiftness."),
        resource_efficiency=(ST, "Energy from time rather than mana."),
        survivability=(MO, "Self-HoTs and Shadowmeld."),
        equipment_accessibility=(ST, "Leather with Agility and Intellect; any weapon.")),
    "confidence": {"documented": "high: Furor, Bloom, Natural Instinct verified.", "structural": "high: checker OK.",
                   "speculative": "medium: Furor accrual details untested."},
    "professions": [
        {"name": "Leatherworking", "primary": True, "kind": "profession_exclusive", "benefit": "Temporary bracer kits (AP or spell power), swap by role."},
        {"name": "Skinning", "primary": True, "kind": "economic", "benefit": "Supply; Skinning camp crit buff."}],
    "equipment": {"weapons": "Staff or two-hand (weapon procs work in form).", "stats": "Agility and Intellect, then Spirit for Bloom.",
                  "essential": [], "optional": ["Crusader-style proc enchant"], "consumables": ["Mana potions (usable in form)"],
                  "affordable": "Leather quest gear.", "aspirational": "None."},
    "blind_spot": {"conventional": "Druids pick a form and stay.", "different": "Caster time is cat fuel.",
                   "advantage_where": "Dungeons with light healing needs, solo questing.", "conventional_better_where": "Hard healing or tanking.",
                   "similar_exists": "No search performed.", "why_overlooked": "Furor reads like a minor shift bonus."},
    "recommendation": "Try from 20 (Cat Form); stick with it if Furor accrues in combat as written.",
    "open_questions": ["Does Furor accrue during combat and in Travel/Aquatic form?", "Does entering Cat cancel the restore if shifted from Bear?"],
    "sources": ["research/talents_druid.json (Furor, Bloom)", f"{PA} Moonshadow Switchblade", "historical/historical_catalog.json (H1-DRU-001, H1-DRU-002)"]})

# ---------------------------------------------------------------- PALADIN
split, tl = talents("Paladin", [
    ("Divine Strength", 5, "supporting", "+10% Strength"),
    ("Improved Seals", 5, "required", "+15% seal and judgement damage"),
    ("Holy Conduit", 1, "filler", "cheaper Consecration/Exorcism/Hammer of Wrath"),
    ("Divine Intellect", 5, "filler", "mana pool for double judgements"),
    ("Precision", 3, "supporting", "+3% hit"),
    ("Sacred Duty", 2, "supporting", "Templar's Bulwark and Divine Shield cooldowns -60s"),
    ("Templar's Bulwark", 1, "required", "absorb = 100% max health; prerequisite for Swift Judgement"),
    ("Improved Hammer of Justice", 3, "required", "HoJ cooldown -15s: more stun windows"),
    ("Toughness", 1, "filler", "armor"),
    ("Swift Judgement", 1, "required", "engine: a second Judgement that does not consume the Seal and does not share Judgement's cooldown"),
    ("Benediction", 5, "supporting", "instant spells -10% mana"),
    ("Improved Judgement", 2, "supporting", "Judgement cooldown -2s"),
    ("Sanctified Judgement", 3, "required", "Judgement returns 60% of the seal's mana"),
    ("Conviction", 3, "supporting", "+6% crit feeds Vengeance"),
    ("Seal of Command", 1, "required", "engine: judgement deals 137-145 instead of 68-73 to stunned or incapacitated targets"),
    ("Pursuit of Justice", 1, "filler", "speed"),
    ("Sacred Arbiter", 1, "supporting", "Holy Strike +20% and refreshes Judgement effects"),
    ("Two-Handed Weapon Specialization", 3, "supporting", "+6% Physical and Holy damage with 2H"),
    ("Eye for an Eye", 1, "filler", "crit reflection"),
    ("Repentance", 1, "required", "second incapacitate window (humanoids)"),
    ("Vengeance", 3, "supporting", "+3% per crit stack, up to 5"),
])
builds.append({
    "id": "C1-PAL-901",
    "name": "Verdict Lock Arbiter",
    "race": "Dwarf", "class": "Paladin",
    "archetype": "stun-window double-judgement striker",
    "environments": ["solo elites", "world PvP", "battlegrounds", "five-player dungeons", "solo questing"],
    "objective": "Fit two empowered Seal of Command judgements (Judgement plus Swift Judgement) into every stun or incapacitate the paladin or the group applies.",
    "novelty": {
        "classification": "genuine_new_discovery",
        "related_ids": ["H1-PAL-001", "H1-PAL-002", "H2P-PAL-001"],
        "rationale": "The catalog explicitly lists Judgement of Command interactions as unexplored; no build uses Seal of Command's doubled judgement on stunned targets or Swift Judgement's independent cooldown.",
        "assessment": "H1-PAL-001 is Shieldsworn spell-block, H1-PAL-002 Intellect-to-spell-power Holy Shock, H2P-PAL-001 Reckoning swings. This build takes a Protection-tree talent (Swift Judgement) purely as a second offensive judgement and times both inside Hammer of Justice and Repentance windows."},
    "generated_by": gen([f"{PA}/baseline/0/1/idea/3"]),
    "why_claude_chose_it": "Phase A's Bulwark Verdict named 'Judgement of Command' but spent it on a Shieldsworn tank. Read literally, Seal of Command's judgement roughly doubles (68-73 -> 137-145) on a stunned or incapacitated target, and Swift Judgement is a second judgement off a separate cooldown that does not consume the Seal. Every stun becomes a two-judgement window. Improved Hammer of Justice and Repentance supply windows; rogues' and warriors' stuns in a group supply more. Dwarf: Artisan's Precision for hit, Stoneform for bleeds/poisons. Assumption challenged: that judgements are a fixed-rotation filler.",
    "talents": {
        "split": split, "status": "complete_rank_verified", "status_note": "talent_check.py: OK", "talents": tl,
        "substitutions": ["Divine Intellect 5 -> Redoubt 5 is pointless with a 2H; keep or swap for Spiritual Focus (Holy row 1) for Flash of Light pushback.",
                          "Eye for an Eye 1 -> Vindication 1."],
        "leveling": [
            {"level": 20, "milestone": "Seal of Command (Retribution row 3, 11th point)."},
            {"level": 30, "milestone": "Repentance and Vengeance (Retribution row 5)."},
            {"level": 46, "milestone": "Templar's Bulwark -> Swift Judgement (16 Protection points after 24 Retribution): double judgement windows begin. Taking Protection earlier delays Repentance."}]},
    "engine": {
        "loop": "Seal of Command up -> Hammer of Justice (stun) -> Judgement + Swift Judgement both on the stunned target (empowered values) -> Holy Strike (Sacred Arbiter) -> Repentance on a humanoid when HoJ is down -> Judgement (the damage wakes it; first hit lands on an incapacitated target [Interpretation]) -> Vengeance crit stacks carry the damage. Sanctified Judgement returns 60% of the seal cost each judgement.",
        "resource": "Stun windows (HoJ, Repentance, allies' stuns) and two independent judgement cooldowns; mana is mostly refunded.",
        "reinforcement": "Conviction crits build Vengeance; Improved Seals boosts both judgements and seal procs; Templar's Bulwark (needed for Swift Judgement) doubles as a defensive cooldown, shortened by Sacred Duty.",
        "limits": "[Unknown] Seal of Command's baseline judgement cooldown and HoJ/Repentance cooldowns in Forever. Stun-immune targets (many bosses) remove the bonus. Repentance only works on humanoids and breaks on damage, so only the first judgement benefits."},
    "advantage": "In groups with stuns (rogues, warriors, Impact mages) the paladin gets frequent double-value judgements without its own cooldowns.",
    "tradeoffs": "No Holy Shock, no Champion of the Light, no Unsealed Wrath; limited healing. Damage depends on stun availability.",
    "effectiveness": eff(
        solo_leveling=(ST, "HoJ + double judgement opener ends many quest mobs."),
        solo_elites=(ST, "Elites are usually stunnable; two windows per minute plus Templar's Bulwark."),
        sustained_grinding=(MO, "Sanctified Judgement keeps mana manageable."),
        dungeons=(MO, "Trash stuns from the group; bosses often immune."),
        healing=(LI, "Baseline Flash of Light only."), tanking=(LI, "Templar's Bulwark helps, not a tank build."),
        world_pvp=(ST, "Stun into two empowered judgements is a burst that players do not expect from a Retribution paladin."),
        battlegrounds=(ST, "Pairs with teammates' stuns; Repentance on humanoid healers."),
        exploration=(MO, "Pursuit of Justice speed."),
        resource_efficiency=(ST, "60% seal mana refund per judgement."),
        survivability=(ST, "Plate, Templar's Bulwark with shorter cooldown, Divine Shield, Stoneform."),
        equipment_accessibility=(ST, "Any 2H weapon; Seal of Command scales with weapon damage.")),
    "confidence": {"documented": "high: Seal of Command and Swift Judgement texts verified.", "structural": "high: checker OK.",
                   "speculative": "medium: cooldown values and Repentance/judgement timing unverified."},
    "professions": [
        {"name": "Blacksmithing", "primary": True, "kind": "profession_exclusive", "benefit": "Belt socket buckles; portable Repair All for long solo routes [Documented in grounding]."},
        {"name": "Mining", "primary": True, "kind": "economic", "benefit": "Feeds Blacksmithing."}],
    "equipment": {"weapons": "Slow two-handed weapon (Seal of Command scales on weapon damage).", "stats": "Strength, crit, hit.",
                  "essential": ["Two-handed weapon"], "optional": [], "consumables": ["Vendor sharpening stones"],
                  "affordable": "Quest two-handers.", "aspirational": "Slow dungeon two-hander."},
    "blind_spot": {"conventional": "Retribution judges on cooldown in a fixed rotation.", "different": "Judgements are saved for stun windows, and there are two of them.",
                   "advantage_where": "Group play with stuns; PvP.", "conventional_better_where": "Stun-immune bosses.",
                   "similar_exists": "No search performed.", "why_overlooked": "Swift Judgement sits in the Protection tree and reads like a tank tool."},
    "recommendation": "Starts at 20 with Seal of Command; fully online around 46 with Swift Judgement. Worth playing if Forever's Seal of Command judgement cooldown is short.",
    "open_questions": ["Seal of Command judgement and Swift Judgement cooldowns.", "Does a Repentance-incapacitated target still count as incapacitated for the judgement that breaks it?"],
    "hidden_gem": {
        "interaction": "Seal of Command's judgement roughly doubles on stunned/incapacitated targets, and Swift Judgement adds a second, independent judgement without consuming the Seal.",
        "why": "It turns every stun (own or group) into two empowered hits, a burst pattern unusual for paladins.",
        "where_it_loses": "Stun-immune bosses and if cooldowns are long.",
        "how_to_try": "At 20, compare Seal of Command judgement damage on a Hammer of Justice-stunned mob vs an unstunned one."},
    "sources": ["research/talents_paladin.json (Seal of Command, Swift Judgement, Sanctified Judgement)", f"{PA} Bulwark Verdict"]})

doc = {
    "stream": "broader",
    "agent_model": MODEL,
    "builds": builds,
    "convergence": [
        {"dream_unit_ids": [f"{PA}/baseline/0/0/idea/0", f"{PA}/baseline/0/1/idea/0", f"{PA}/candidates/0/1/idea/1", f"{PA}/candidates/0/2/idea/1"],
         "historical_ids": ["H1-ROG-001", "H1-ROG-009"], "note": "Venom/Shank AP-poison rogues (Dwarf, Gnome, Night Elf) are independent rediscoveries."},
        {"dream_unit_ids": [f"{PA}/baseline/0/0/idea/1", f"{PA}/baseline/0/1/idea/1", f"{PA}/candidates/0/0/idea/0"],
         "historical_ids": ["H1-ROG-003", "H2P-ROG-001"], "note": "Parry/Riposte counter-duelist; its avoidance half is reused only inside C1-ROG-001."},
        {"dream_unit_ids": [f"{PC}/baseline/0/0/idea/0"], "historical_ids": ["H1-ROG-013", "H1-ROG-005"],
         "note": "Perpetual Tally (Ruthlessness + Relentless Strikes + Improved Expose Armor combo-point refunds) uses the same finisher-refund talents as H1-ROG-013; a self-sustaining framing, not a new engine."},
        {"dream_unit_ids": [f"{PA}/baseline/0/0/idea/2", f"{PA}/baseline/0/1/idea/2", f"{PA}/candidates/0/0/idea/2"], "historical_ids": ["H1-MAG-001", "H1-MAG-002"],
         "note": "Coldflame Saber freeze-melee mage."},
        {"dream_unit_ids": [f"{PA}/baseline/0/0/idea/4", f"{PA}/baseline/0/1/idea/3", f"{PA}/candidates/0/0/idea/4", f"{PA}/candidates/0/2/idea/2"], "historical_ids": ["H1-PAL-001"],
         "note": "Shieldsworn spell-block paladin, found by every Paladin unit."},
        {"dream_unit_ids": [f"{PA}/candidates/0/2/idea/3"], "historical_ids": ["H1-WAR-001"], "note": "Gnome rage bank in Eureka!."},
        {"dream_unit_ids": [f"{PA}/candidates/0/3/idea/4"], "historical_ids": ["H1-WAR-004"], "note": "Human Victory Rush kill-chain."},
        {"dream_unit_ids": [f"{PA}/candidates/0/3/idea/3"], "historical_ids": ["H1-HUN-003"], "note": "Petless Shadowmeld sniper."},
        {"dream_unit_ids": [f"{PA}/candidates/0/1/idea/4"], "historical_ids": ["H1-HUN-001", "H1-HUN-004"], "note": "Survival trap-melee anchor."}],
    "fragments": [
        {"source": f"{PA}/candidates/0/2/idea/2", "idea": "Shieldsworn spell blocks funding Holy Shock", "structural_reason": "Shieldsworn (Protection row 7) plus Holy Shock (Holy row 5) needs 52 points.", "legal_alternative": "none"},
        {"source": f"{PA}/candidates/0/1/idea/3", "idea": "Ledger Warlock: health as mana bank refilled by +25% consumables", "structural_reason": "No allocation; relies on universal consumable and Stamina mechanics, not an exclusive engine.", "legal_alternative": "none"},
        {"source": f"{PA}/candidates/0/2/idea/4", "idea": "Triage Tinker: Gnome priest wand regen + Eureka! emergency heals + gadget triage", "structural_reason": "Allocation unverified; Eureka! heal windows overlap H2P-PRI-003 and H1-PRI-001.", "legal_alternative": "none"},
        {"source": f"{PA}/candidates/0/1/idea/2", "idea": "Sapper Pyromancer: Engineering explosives as an off-GCD burst layer", "structural_reason": "Forever explosive scaling and GCD behavior unverified; talent core is H1-MAG-003/004 Fire.", "legal_alternative": "none"},
        {"source": f"{PA}/candidates/0/3/idea/0", "idea": "Gorehound Pathfinder: bleed rogue routing beast zones for Big Game Hunter", "structural_reason": "Talent core is H1-ROG-001/004; the zone choice is not an engine.", "legal_alternative": "none"},
        {"source": f"{PC} candidates (3 dream calls)", "idea": "Directed-novelty dreams for Rogue/Mage", "structural_reason": "All three dream calls failed with provider RATE_LIMIT (dogfood evidence); only the baseline call produced units. Not evidence of a lack of ideas.", "legal_alternative": "C1-ROG-001, C1-MAG-001, C1-MAG-002, C1-MAG-003 descend from that run's baseline units"},
        {"source": "synthesis-agent idea (no dream unit)", "idea": "Dwarf Hunter Intellect sustain: Careful Aim (AP = Int) + Rapid Recuperation regen while casting, pet kept active (Marksmanship without Lone Wolf)", "structural_reason": "Not dreamt by any unit; whether Rapid Recuperation and Bestial Discipline/Resourcefulness regen stack is unknown. Left unpublished to keep builds traceable to dream units.", "legal_alternative": "none"}],
    "active_character_notes": "None of the broader-stream builds is written for Howl Haze (Human Warlock), Howl Cipher (Night Elf Priest) or Howl Stray (Dwarf Shaman); the stream covers classes the player is curious about. For those curious picks: the Dwarf Rogue Ghoststep Counter-Ambusher (C1-ROG-001) and the Dwarf Paladin Verdict Lock Arbiter (C1-PAL-901) are the strongest new options; for Gnome Mage, the historical H1-MAG-001 Coldflame battlemage remains the best-documented melee-caster option, and C1-MAG-002 Rime Detonator is the best new one. For the active characters, the best historical options judged on documentation: Howl Haze, H1-WLK-001 (Bane/Curse dual slot) as the reliable base; Howl Cipher, H1-PRI-002 (Litany alternating heals) with the caveat that Binding Heal was removed, so its alternation needs Flash Heal/Prayer of Mending; Howl Stray, H1-SHA-002 (Rockbiter shield off-tank) is the most structurally sound, since H1-SHA-001/003/004/005 rely on Totemic Projection, which no longer relocates totems."}

OUT.parent.mkdir(exist_ok=True)
OUT.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
print("wrote", OUT, len(builds))
