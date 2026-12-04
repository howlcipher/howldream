# Active characters: cumulative recommendations

Covers Howl Haze (Human Warlock), Howl Cipher (Night Elf Priest) and Howl Stray (Dwarf
Shaman), weighing this mission's builds (`C1-*`) against earlier Hydrogen concepts (`H1-*`,
`H2P-*`) on the same terms. All ratings are reasoned forecasts, not measurements. Every `C1`
allocation passed `scripts/talent_check.py` at level 60; leveling milestones are guidance and
are **not** structurally verified (see the shared reference in
`WOW_FOREVER_CLAUDE_DISCOVERIES.md`). Full specs: `WOW_FOREVER_CLAUDE_DISCOVERIES.md`;
filterable view: `WOW_FOREVER_BUILD_EXPLORER.html`.

What changed since Mission I: verified talent data shows **Dark Pact, Binding Heal and Earth
Shield do not exist in Forever 1.60.1, and Totemic Projection is now Totemic Call** (pulls
totems to you). Several Mission I recommendations depended on these, so some historical picks
below need a stated repair.

## Howl Haze: Human Warlock

| Slot | Recommendation | Split (Aff/Demo/Destro) | Professions |
| --- | --- | --- | --- |
| Primary (solo, leveling, exploration) | **C1-WLK-006 Tap Mill** | 29/11/11 | Tailoring + Skinning |
| Secondary (groups, escorts) | **C1-WLK-001 Waylight Shepherd** | 19/32/0 | Tailoring + Enchanting |
| Alternative secondary (regular dungeons) | C1-WLK-005 Pact Quartermaster | 20/31/0 | Alchemy + Herbalism |
| Strongest historical | H1-WLK-001 bane/curse dual-slot Affliction, **minus its Dark Pact line** | per catalog | per catalog |

**Why Tap Mill.** With Dark Pact gone, the question for any Life Tap engine is where the
health comes from. Sacrificing the Felhunter gives 3% of total health every 4 sec for 2 hours
**[Documented]**, and Improved Life Tap turns it into mana **[Documented]**. Demonic Embrace
raises the pool that 3% is taken from. Health becomes income, not savings: less drinking,
no cast time spent on Drain Life refills. The Human Spirit increases Life Tap's conversion,
but the coefficient is unpublished **[Unknown]**.

**Milestones.** Level 20: Demonic Sacrifice (Voidwalker sacrifice for mana until the
Felhunter quest). Level 30: Felhunter, the health-to-mana mill turns on. Level 40: Nightfall
kiting and dual spec, when Waylight Shepherd becomes the group spec.

**Potential advantages.** Very low downtime on long exploration trips; a petless caster that
still has a sustained resource engine. Waylight Shepherd answers a problem warlocks rarely
solve: escorts and protecting a fragile ally, by redirecting threat to the Voidwalker with
Demonic Brand and healing it with zero-threat Health Funnel.

**Trade-offs.** Tap Mill gives up the Imp sacrifice's +15% Shadow damage and has no pet for
control. Summoning any demon cancels the aura (no Demonic Pact in this spec).

**Repairing historical picks.** H1-WLK-002's Dark Pact resource line can be replaced
directly by Tap Mill's Felhunter sacrifice or Pact Quartermaster's Voidwalker sacrifice.

## Howl Cipher: Night Elf Priest

| Slot | Recommendation | Split (Disc/Holy/Shadow) | Professions |
| --- | --- | --- | --- |
| Primary (dungeon healer that levels fast) | **C1-PRI-002 Mending Detonator** | 20/31/0 | Alchemy + Herbalism |
| Secondary (quest like Shadow, still heal) | **C1-PRI-003 Moonwake Sexton** | 0/29/22 | Tailoring + Enchanting |
| Alternative (tank or flag-carrier healing) | C1-PRI-001 Soulclock Lantern | 31/20/0 | Tailoring + Enchanting |
| Battlegrounds and world PvP | C1-PRI-004 Counterspy Relay | 21/0/30 | per build |
| Strongest historical | H2P-PRI-001 Elune Arcane-Light Battle-Mender; H1-PRI-002 Litany hybrid **without Binding Heal** | per catalog | per catalog |

**Why Mending Detonator.** It is a full Holy 31 healer whose solo loop uses the same buttons:
Holy Fire, then Smite with Power in Light and Divine Fury, free Searing Light Holy Novas on
packs, Starshards and the wand. In a dungeon, Holy Nova's party heal is meant to set off
Prayer of Mending on demand while the pack takes damage **[Speculative: that Holy Nova's
heal triggers Prayer of Mending is the key open question]**. This directly targets "healing
without making solo play slow".

**Night Elf factor.** Starshards is a talent-free Arcane racial spell (1,800 damage over 6
sec, 30 sec cooldown, per the client data **[Documented]**), so Night Elf healer specs lose
less solo speed than other races' healers.

**Milestones.** Level 29: Holy Nova. Level 38: Searing Light, when the Holy Fire into free
Nova loop starts. Level 40: dual spec (add Moonwake Sexton). Level 50: Prayer of Mending, the
detonation loop.

**Trade-offs.** Holy Nova threat on stacked pulls; Prayer of Mending arrives late; single-
target throughput is below Soulclock Lantern.

## Howl Stray: Dwarf Shaman

| Slot | Recommendation | Split (Ele/Enh/Resto) | Professions |
| --- | --- | --- | --- |
| Primary (solo, grinding, world PvP) | **C1-SHA-001 Reel-Line Kiln** | 22/9/20 | Engineering + Mining |
| Secondary (one gear set, melee healer) | **C1-SHA-005 Single-Ledger Field Medic** | 0/25/26 | Tailoring + Enchanting |
| Alternative secondary (straight dungeon healer) | C1-SHA-007 Totem Caravan Warden | 0/16/35 | Alchemy + Herbalism |
| Battlegrounds | C1-SHA-003 Parry-Current Auditor (if Earth Shock interrupts in Forever) | 20/25/6 | per build |
| Strongest historical | H1-SHA-002 Rockbiter shield off-tank (**minus Maelstrom heals**); H2P-SHA-002 Water Shield crit battery | per catalog | per catalog |

**Why Reel-Line Kiln.** Two facts from the client data make it possible: Fire Nova is now an
instant spell that detonates around any of your Fire totems from range, and Totemic Call
pulls all your totems to you on a 30 sec cooldown **[Documented]**. Drop a Fire totem as a
mine, detonate it from range, then call Stoneclaw, Earthbind and Healing Stream back to you
and root the pack with a fresh Earthbind (Earthbound). It plays nothing like conventional
Enhancement and brings back totem terrain control that Projection-based ideas lost.

**Milestones.** Level 20: Call of the Elements, Totemic Recall. Level 22: Totemic Call, the
reel turns on. Level 30: Earthbound. Level 32: Fire Nova rank 3 and Trial by Fire. Level 40:
dual spec.

**Open question to test early.** Whether mobs follow a called Stoneclaw totem
**[Unknown]**. Testable at level 22; the remote Fire Nova plus Earthbound root half works
regardless.

**Why Engineering here.** Engineering gadgets add crowd control and disruption that stack
with totem control and fit the hacking flavor; Mining supplies it. The Dwarf racials matter
directly: Stoneform cleanses poisons and bleeds during melee pressure, and Artisan's
Precision protects the shocks that carry the damage.

**Historical repairs.** H1-SHA-001, 003, 004 and 005 depend on Totemic Projection relocation
(and H1-SHA-004 on Earth Shield), so they are broken as written. H1-SHA-002's core is still
legal without its Maelstrom heals.

## If you start something new

Curiosity picks from the broader stream: **C1-ROG-001 Ghoststep Counter-Ambusher** (Dwarf
Rogue; Ghostly Strike's Forever clause lets the next Ambush or Garrote skip Stealth) and
**C1-PAL-901 Verdict Lock Arbiter** (Dwarf Paladin; Seal of Command judgement doubles on
stunned targets, with Swift Judgement giving two judgements per stun window). For Gnome Mage,
H1-MAG-001 Coldflame battlemage remains the best-documented melee caster; C1-MAG-002 Rime
Detonator is the best new one.
