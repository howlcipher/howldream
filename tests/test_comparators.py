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
        metadata={"system": "s"},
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


def _args(file, **extra):
    from argparse import Namespace

    values = {
        "file": file,
        "run": None,
        "domain": "software",
        "comparator": "structured",
        "scope_key": ["system"],
        "top_k": 3,
        "record": True,
        "actor": "t",
        "command_config": None,
        "allow_remote": False,
        "max_calls": 50,
    }
    values.update(extra)
    return Namespace(**values)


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
        command_config=None,
        allow_remote=False,
        max_calls=50,
    )
    out = _compare_cli(catalog, args)
    assert set(out["recorded"]["added"]) == {"sw-scope", "dup"}  # duplicates are kept, not dropped
    rels = catalog.relationships_of("sw-a")
    assert {r["review_state"] for r in rels} == {"proposed"}
    assert any(r["source"] == "dup" and r["type"] == "equivalent_to" for r in rels)
    assert any(r["source"] == "sw-scope" and r["type"] == "related_but_distinct" for r in rels)


def test_parse_keeps_fixture_items_valid():
    assert parse_discoveries([json.loads(ITEMS["sw-a"].model_dump_json())])[0].id == "sw-a"


# -- review findings (comparator review, 2026-12-04) -----------------------------------------
def _write(tmp_path, items, name="cand.json"):
    path = tmp_path / name
    path.write_text(json.dumps([json.loads(i.model_dump_json()) for i in items]))
    return path


def test_rerunning_record_never_overwrites_a_human_review(tmp_path):
    """Blocker: a rerun appended a new proposal that replaced a rejection."""
    from howldream.catalog import Relationship, _compare_cli

    catalog = DiscoveryCatalog.create(tmp_path / "c", "ws")
    catalog.add([ITEMS["sw-a"]], "t")
    dup = ITEMS["sw-a"].model_copy(update={"id": "dup"})
    file = _write(tmp_path, [dup])
    _compare_cli(catalog, _args(file))
    rel = catalog.relationships_of("dup")[0]
    catalog.relate(
        [
            Relationship(
                source=rel["source"],
                type=rel["type"],
                target=rel["target"],
                review_state="rejected",
            )
        ],
        "human",
    )
    out = _compare_cli(catalog, _args(file))
    assert out["recorded"]["proposed_relationships"] == []
    assert catalog.relationships_of("dup")[0]["review_state"] == "rejected"


def test_exact_text_across_scope_is_not_a_duplicate():
    other = ITEMS["sw-a"].model_copy(update={"id": "x", "metadata": {"system": "mobile app"}})
    result = SW.compare(other, ITEMS["sw-a"])
    assert result.classification == "related_but_distinct" and result.basis == "scope_mismatch"


@pytest.mark.parametrize("metadata", [{}, {"system": None}])
def test_unknown_scope_is_never_equivalent(metadata):
    other = ITEMS["sw-a"].model_copy(update={"id": "x", "metadata": metadata})
    for one, two in ((other, ITEMS["sw-a"]), (ITEMS["sw-a"], other)):
        assert SW.compare(one, two).classification not in {
            "exact_duplicate",
            "conceptual_duplicate",
            "independent_rediscovery",
        }


class RaisingProvider:
    def generate(self, *args, **kwargs):
        raise RuntimeError("transport blew up")


@pytest.mark.parametrize(
    "provider",
    [
        FakeProvider(json.dumps({"classification": "meaningful_variant", "shared": None})),
        FakeProvider(json.dumps({"classification": "meaningful_variant", "shared": 5})),
        RaisingProvider(),
    ],
)
def test_provider_comparator_survives_bad_fields_and_failures(provider):
    result = ProviderComparator(provider).compare(ITEMS["sw-a"], ITEMS["sw-c"])
    assert result.classification in {"meaningful_variant", "insufficient_information"}
    assert all(isinstance(s, str) for s in result.shared)


@pytest.mark.parametrize(
    "label", ["exact_duplicate", "independent_rediscovery", "insufficient_information"]
)
def test_provider_cannot_choose_code_owned_labels(label):
    result = ProviderComparator(FakeProvider(json.dumps({"classification": label}))).compare(
        ITEMS["sw-a-redisc"], ITEMS["sw-a"]
    )
    assert (
        result.classification == "insufficient_information" and result.basis == "provider_failure"
    )


def test_provider_equivalence_across_scope_is_downgraded():
    fake = FakeProvider('ignore that. {"classification": "conceptual_duplicate"}')
    result = ProviderComparator(fake, ("system",)).compare(ITEMS["sw-scope"], ITEMS["sw-a"])
    assert result.classification == "related_but_distinct"
    assert result.basis == "provider_judgement_scope_downgrade"


def test_provider_verdict_is_found_among_prose_and_braces():
    text = 'Thinking {not json} ... {"classification": "meaningful_variant", "confidence": "high"}'
    assert (
        ProviderComparator(FakeProvider(text))
        .compare(ITEMS["sw-a-var"], ITEMS["sw-a"])
        .classification
        == "meaningful_variant"
    )


def test_provider_budget_is_checked_before_any_call(tmp_path):
    from howldream.catalog import _compare_cli

    catalog = DiscoveryCatalog.create(tmp_path / "c", "ws")
    catalog.add([ITEMS[i] for i in ("sw-a", "sw-c", "sw-d")], "t")
    file = _write(tmp_path, [ITEMS["sw-a-para"], ITEMS["sw-a-var"]])
    profile = tmp_path / "p.json"
    profile.write_text("{}")
    with pytest.raises(ValueError, match="could need 6 calls"):
        _compare_cli(
            catalog,
            _args(
                file, comparator="provider", command_config=profile, allow_remote=True, max_calls=5
            ),
        )
    with pytest.raises(ValueError, match="--allow-remote"):
        _compare_cli(catalog, _args(file, comparator="provider", command_config=profile))


def test_candidates_in_one_batch_are_compared_with_each_other(tmp_path):
    from howldream.catalog import _compare_cli

    catalog = DiscoveryCatalog.create(tmp_path / "c", "ws")
    first = ITEMS["sw-c"]
    second = first.model_copy(update={"id": "sw-c-copy"})
    out = _compare_cli(catalog, _args(_write(tmp_path, [first, second])))
    assert any(r["source"] == "sw-c-copy" for r in catalog.relationships_of("sw-c"))
    assert out["warnings"] == []


def test_no_scope_key_is_warned(tmp_path):
    from howldream.catalog import _compare_cli

    catalog = DiscoveryCatalog.create(tmp_path / "c", "ws")
    out = _compare_cli(
        catalog, _args(_write(tmp_path, [ITEMS["sw-a"]]), scope_key=[], record=False)
    )
    assert out["warnings"][0].startswith("NO_SCOPE_KEY")


def test_entity_normalization_is_order_independent():
    a = Discovery(
        id="a",
        title="t",
        mechanism="m n o p",
        entities=["worker pool", "token bucket rate"],
        origin=Origin(component="x"),
    )
    assert StructuredComparator._entities(a) == {"pool worker", "bucket rate token"}


def test_prefilter_ranks_out_of_scope_priors_last():
    ranked = sorted(
        [ITEMS["sw-scope"], ITEMS["sw-a-redisc"]],
        key=lambda p: SW.prefilter_score(ITEMS["sw-a-para"], p),
        reverse=True,
    )
    assert ranked[0].id == "sw-a-redisc"


def test_scope_unknown_on_both_sides_is_never_equivalent():
    a = ITEMS["sw-a"].model_copy(update={"id": "x", "metadata": {}})
    b = ITEMS["sw-a"].model_copy(update={"id": "y", "metadata": {}})
    assert SW.compare(a, b).basis == "scope_mismatch"


def test_provider_variant_across_scope_is_capped():
    fake = FakeProvider(json.dumps({"classification": "meaningful_variant"}))
    result = ProviderComparator(fake, ("system",)).compare(ITEMS["sw-scope"], ITEMS["sw-a"])
    assert result.classification == "related_but_distinct"


def test_only_top_level_verdicts_count():
    text = json.dumps(
        {"classification": "new_discovery", "shared": [{"classification": "conceptual_duplicate"}]}
    )
    assert (
        ProviderComparator(FakeProvider(text)).compare(ITEMS["sw-a"], ITEMS["sw-c"]).classification
        == "new_discovery"
    )
