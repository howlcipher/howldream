"""Cluster merges record their basis; phrase-only merging is surfaced (HDC-OBS-07).

Claude Opus WoW Forever mission: native `cluster --external` put 20 mechanically distinct
priest builds in one cluster because each idea opened with the same structured header.
All 710 merged pairs in that batch were joined only by the leading-phrase link, and 660 of
them were judged different mechanisms by an independent curator. Clusters are unchanged
by this test's feature; it makes that failure visible.
"""

import pytest

from howldream.discovery import analyze_discovery, similarity, similarity_basis

HEADER = "Build {name}. Race: Night Elf. Class: Priest. Talents: {split}. Core loop: {loop}"
DISTINCT = [
    ("Lantern", "Discipline 31", "schedule crits into absorb shields before burst windows"),
    ("Puppet", "Shadow 31", "mind control an elite and spend its abilities on its allies"),
    ("Courier", "Holy 31", "carry the flag with levitate and instant renew while kiting"),
    ("Auditor", "Discipline 21", "strip enemy buffs with dispel and punish recasts"),
    ("Pilgrim", "Shadow 21", "wand kills outside the five second rule with spirit tap"),
    ("Metronome", "Holy 33", "alternate different heals every cast for litany refunds"),
    ("Broker", "Shadow 20", "shed threat with shadowmeld then retake aggro on cue"),
]


def _ideas(rows):
    return [
        {"id": f"c/{i}", "text": "IDEA: " + HEADER.format(name=n, split=s, loop=loop)}
        for i, (n, s, loop) in enumerate(rows)
    ]


def test_similarity_values_are_unchanged_and_basis_is_reported():
    a = "IDEA: Compare hallucination claims against a supplied source ledger."
    b = "IDEA: Compare hallucination claims against a supplied source ledger today."
    score, basis = similarity_basis(a, b)
    assert score == similarity(a, b) and score >= 0.5 and basis == "token_overlap"
    assert similarity_basis(a, "IDEA: Build a purple carousel.") == (0.0, "none")


def test_templated_headers_raise_phrase_link_warning():
    result = analyze_discovery(_ideas(DISTINCT), [], "priest builds", [], [], ())
    merged = [u for u in result["units"] if u["merge_basis"]]
    assert merged and {u["merge_basis"] for u in merged} == {"phrase_link"}
    assert result["phrase_only_merge_ratio"] == 1.0
    assert "CLUSTER_MERGES_PHRASE_LINK_ONLY" in result["warnings"]


def test_genuine_paraphrases_do_not_raise_the_warning():
    texts = ["IDEA: Verify answers against a supplied source ledger of cited claims number {}."] * 6
    ideas = [{"id": f"c/{i}", "text": t.format(i)} for i, t in enumerate(texts)]
    result = analyze_discovery(ideas, [], "verification", [], [], ())
    assert result["cluster_count"] == 1
    assert {u["merge_basis"] for u in result["units"][1:]} == {"token_overlap"}
    assert result["phrase_only_merge_ratio"] == 0.0
    assert "CLUSTER_MERGES_PHRASE_LINK_ONLY" not in result["warnings"]


@pytest.mark.parametrize("count", [0, 1])
def test_ratio_is_none_without_merges(count):
    ideas = _ideas(DISTINCT[:count])
    result = analyze_discovery(ideas, [], "priest builds", [], [], ())
    assert result["phrase_only_merge_ratio"] is None
    assert all(u["merge_basis"] is None for u in result["units"])


def test_token_overlap_wins_when_phrase_link_also_holds():
    """Basis order: a merge is phrase_link only if overlap and containment did not decide."""
    body = "mana ledger audits shield crit timing drain tap loops totem relay ward beacon"
    a = f"IDEA: {body} tonight."
    b = f"IDEA: {body} again."
    from howldream import discovery

    shared = discovery.concept_tokens(a) & discovery.concept_tokens(b)
    phrases = discovery.leading_phrases(a, 8) & discovery.leading_phrases(b, 8)
    phrase_words = {w for pair in phrases for w in pair}
    assert len(phrases) >= 2 and len(shared - phrase_words) >= 2  # phrase link also holds
    assert similarity_basis(a, b)[1] == "token_overlap"


def test_containment_basis_is_reported():
    score, basis = similarity_basis(
        "IDEA: priest shadow holy heal shield",
        "IDEA: priest shadow holy heal mana ledger source claim verify",
    )
    assert (score, basis) == (0.5, "containment")


def _batch(phrase_rows, overlap_rows):
    ideas = _ideas(phrase_rows)
    text = "IDEA: Verify answers against a supplied source ledger of cited claims number {}."
    ideas += [{"id": f"o/{i}", "text": text.format(i)} for i in range(overlap_rows)]
    return analyze_discovery(ideas, [], "priest builds", [], [], ())


def test_warning_needs_five_merges():
    result = _batch(DISTINCT[:5], 0)  # 5 units, 4 phrase-only merges
    assert result["phrase_only_merge_ratio"] == 1.0
    assert "CLUSTER_MERGES_PHRASE_LINK_ONLY" not in result["warnings"]
    assert "CLUSTER_MERGES_PHRASE_LINK_ONLY" in _batch(DISTINCT[:6], 0)["warnings"]


def test_warning_threshold_is_eighty_percent_inclusive():
    at = _batch(DISTINCT[:5], 2)  # 4 phrase-only + 1 overlap merge = 0.8
    assert at["phrase_only_merge_ratio"] == pytest.approx(0.8)
    assert "CLUSTER_MERGES_PHRASE_LINK_ONLY" in at["warnings"]
    below = _batch(DISTINCT[:4], 3)  # 3 phrase-only + 2 overlap merges = 0.6
    assert below["phrase_only_merge_ratio"] == pytest.approx(0.6)
    assert "CLUSTER_MERGES_PHRASE_LINK_ONLY" not in below["warnings"]
