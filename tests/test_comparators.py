"""Pluggable discovery comparison (backlog #9)."""

import json
from pathlib import Path

import pytest

from howldream.catalog import Discovery, DiscoveryCatalog, Origin, parse_discoveries
from howldream.comparators import (
    CLASSIFICATIONS,
    Comparison,
    LexicalComparator,
    ProviderComparator,
    StructuredComparator,
    compare_to_catalog,
)
from howldream.providers import Response

ROOT = Path(__file__).resolve().parents[1]
BENCH = json.loads((ROOT / "src/howldream/fixtures/comparebench_v0_1_0.json").read_text())
ITEMS = {i["id"]: Discovery.model_validate(i) for i in BENCH["items"]}
SW = StructuredComparator(scope_keys=("system",))


def test_bench_labels_and_split_are_well_formed():
    labels = {p["label"] for p in BENCH["pairs"]}
    assert labels <= set(CLASSIFICATIONS)
    assert set(BENCH["splits"]["held_out"]) == {"engineering", "education"}
    assert all(p["a"] in ITEMS and p["b"] in ITEMS for p in BENCH["pairs"])


def test_structured_never_merges_a_template_trap():
    """Same title template and vocabulary, different mechanism (the priest failure mode)."""
    assert SW.compare(ITEMS["sw-trap"], ITEMS["sw-a"]).classification not in {
        "conceptual_duplicate",
        "independent_rediscovery",
        "exact_duplicate",
    }


def test_structured_refuses_equivalence_across_scope():
    """Same mechanism text, different system (the wrong-class failure mode)."""
    result = SW.compare(ITEMS["sw-scope"], ITEMS["sw-a"])
    assert result.classification == "related_but_distinct"
    assert result.basis == "scope_mismatch"
    assert any("system" in d for d in result.distinguishing)


def test_structured_preserves_variants():
    """Development-split threshold choice (0.55): the variant scored 0.50 and was merged at 0.45."""
    result = SW.compare(ITEMS["sw-a-var"], ITEMS["sw-a"])
    assert result.classification in {"meaningful_variant", "related_but_distinct"}


def test_origin_separates_duplicate_from_rediscovery():
    a = Discovery(
        id="a",
        title="t",
        mechanism="alpha beta gamma delta",
        entities=["x"],
        origin=Origin(component="claude-code", observed_model="m1"),
    )
    same = a.model_copy(update={"id": "b", "title": "u"})
    other = same.model_copy(
        update={"id": "c", "origin": Origin(component="agy", observed_model="m2")}
    )
    assert SW.compare(same, a).classification == "conceptual_duplicate"
    assert SW.compare(other, a).classification == "independent_rediscovery"


def test_exact_and_insufficient():
    a = ITEMS["sw-c"]
    assert SW.compare(a.model_copy(update={"id": "copy"}), a).classification == "exact_duplicate"
    empty = Discovery(id="e", title="t", origin=Origin(component="x"))
    assert SW.compare(empty, a).classification == "insufficient_information"


def test_lexical_baseline_still_available():
    assert LexicalComparator().compare(ITEMS["sw-a"], ITEMS["sw-c"]).comparator["name"] == "lexical"


def test_comparison_rejects_unknown_labels():
    with pytest.raises(ValueError):
        Comparison("a", "b", "probably_same", 0.5, "x", "low", "", {})


class FakeProvider:
    def __init__(self, text):
        self.text, self.prompts = text, []

    def generate(self, prompt, condition, index, temperature, seed):
        self.prompts.append(prompt)
        return Response(text=self.text, model="fake-judge", latency_seconds=0.0)


def test_provider_comparator_validates_and_maps_origin():
    verdict = {
        "classification": "conceptual_duplicate",
        "confidence": "high",
        "rationale": "same",
        "shared": ["x"],
    }
    fake = FakeProvider("Sure:\n" + json.dumps(verdict))
    result = ProviderComparator(fake, ("system",)).compare(ITEMS["sw-a-redisc"], ITEMS["sw-a"])
    assert result.classification == "independent_rediscovery"  # different origin
    assert result.comparator["model"] == "fake-judge"
    assert "untrusted data" in fake.prompts[0]


@pytest.mark.parametrize("text", ["not json", '{"classification": "maybe"}', ""])
def test_provider_comparator_never_guesses_on_bad_output(text):
    result = ProviderComparator(FakeProvider(text)).compare(ITEMS["sw-a"], ITEMS["sw-c"])
    assert result.classification == "insufficient_information"


def test_compare_to_catalog_prefilters_and_stays_in_domain():
    fake = FakeProvider(json.dumps({"classification": "new_discovery"}))
    priors = [ITEMS[i] for i in ("sw-a", "sw-c", "sw-d", "pr-a")]
    results = compare_to_catalog(
        ITEMS["sw-a-para"], priors, ProviderComparator(fake), top_k=2, prefilter=SW
    )
    assert len(fake.prompts) == 2  # only the prefilter's top two reach the provider
    assert all(r.match_id != "pr-a" for r in results)


def test_catalog_compare_records_proposals_and_keeps_candidates(tmp_path):
    from argparse import Namespace

    from howldream.catalog import _compare_cli

    catalog = DiscoveryCatalog.create(tmp_path / "c", "ws")
    catalog.add([ITEMS["sw-a"], ITEMS["sw-c"]], "t")
    file = tmp_path / "cand.json"
    file.write_text(
        json.dumps(
            [
                json.loads(ITEMS["sw-scope"].model_dump_json()),
                json.loads(ITEMS["sw-a"].model_copy(update={"id": "dup"}).model_dump_json()),
            ]
        )
    )
    args = Namespace(
        file=file,
        run=None,
        domain="software",
        comparator="structured",
        scope_key=["system"],
        top_k=3,
        record=True,
        actor="t",
        provider_command_config=None,
        allow_remote=False,
    )
    out = _compare_cli(catalog, args)
    assert set(out["recorded"]["added"]) == {"sw-scope", "dup"}  # duplicates are kept, not dropped
    rels = catalog.relationships_of("sw-a")
    assert {r["review_state"] for r in rels} == {"proposed"}
    assert any(r["source"] == "dup" and r["type"] == "equivalent_to" for r in rels)
    assert any(r["source"] == "sw-scope" and r["type"] == "related_but_distinct" for r in rels)


def test_parse_keeps_fixture_items_valid():
    assert parse_discoveries([json.loads(ITEMS["sw-a"].model_dump_json())])[0].id == "sw-a"
