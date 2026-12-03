"""LedgerPriorArt reports the closest known concept, and only real containment (HDC-OBS-07).

Claude Opus WoW mission: the old rule (any two shared tokens, first passing entry) flagged
65 of 65 ideas as prior art, including all 13 an independent curator judged new, and 58 of
the 65 matches pointed at a concept of a different class.
"""

from howldream.prior_art import LedgerPriorArt

LEDGER = [
    {"id": "warlock-drain", "concept": "warlock drain life soul siphon affliction tank"},
    {"id": "priest-litany", "concept": "priest litany alternating heals mana refund"},
    {"id": "priest-shield", "concept": "priest shield absorb crit aegis lantern scheduling"},
]


def test_best_covered_entry_wins_over_first_passing_entry():
    idea = "IDEA: priest shield absorb crit aegis lantern scheduling with litany heals"
    match = LedgerPriorArt(LEDGER).research(idea)
    assert match is not None and match.title == "priest-shield"


def test_two_generic_shared_words_are_not_prior_art():
    idea = (
        "IDEA: priest mind control elite then spend its abilities on its allies while "
        "the party heals and the warlock drains"
    )
    # Shares tokens such as 'priest', 'heals', 'warlock' with entries but covers none of them.
    assert LedgerPriorArt(LEDGER).research(idea) is None


def test_single_shared_token_never_matches_a_multi_token_entry():
    ledger = [{"id": "short", "concept": "bloom totems"}]
    assert LedgerPriorArt(ledger).research("IDEA: bloom heals over time on expiry") is None


def test_one_token_catalog_entry_matches_when_named():
    ledger = [{"id": "redis", "title": "Redis"}]
    match = LedgerPriorArt(ledger).research("IDEA: Use Redis as a cache")
    assert match is not None and match.title == "redis"


def test_near_exact_long_entry_beats_short_generic_entry():
    ledger = [
        {"id": "generic", "concept": "warlock tank"},
        {"id": "long", "concept": "warlock drain life soul siphon affliction tank elite"},
    ]
    match = LedgerPriorArt(ledger).research("IDEA: warlock drain life soul siphon affliction tank")
    assert match is not None and match.title == "long"


def test_ties_resolve_to_the_first_entry():
    ledger = [
        {"id": "a", "concept": "mana ledger shield"},
        {"id": "b", "concept": "mana ledger shield"},
    ]
    match = LedgerPriorArt(ledger).research("IDEA: mana ledger shield rotation")
    assert match is not None and match.title == "a"


def test_best_match_is_taken_across_idea_lines():
    ledger = [
        {"id": "A", "concept": "alpha beta gamma delta"},
        {"id": "B", "concept": "zeta eta theta"},
    ]
    match = LedgerPriorArt(ledger).research("IDEA: alpha beta x\nIDEA: zeta eta theta")
    assert match is not None and match.title == "B"


def test_full_containment_still_matches():
    idea = "IDEA: warlock drain life soul siphon affliction tank for solo elites"
    match = LedgerPriorArt(LEDGER).research(idea)
    assert match is not None and match.title == "warlock-drain"
    assert set(match.matched_terms) >= {"drain", "siphon", "affliction"}
