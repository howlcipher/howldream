"""Novelty-directed dreaming policies and novelty feedback across cycles."""

import json
import os
import subprocess
import sys

import pytest

from howldream.catalog import DiscoveryCatalog, parse_discoveries
from howldream.contracts import ExplorationRequest
from howldream.novelty import (
    MAX_FAMILIES,
    apply_policy,
    cycle_summary,
    directives,
    families,
    gaps,
    parse_dimensions,
    trend,
)

ORIGIN = {"component": "claude-code", "observed_model": "claude-opus-5-5"}


def _catalog(tmp_path, n=3):
    catalog = DiscoveryCatalog.create(tmp_path / "cat", "ws")
    items = [
        {
            "id": f"d{i}",
            "title": f"Idea {i}",
            "mechanism": f"mechanism number {i} " + "x" * 400,
            "domain": "wow",
            "metadata": {"class": "Warlock" if i % 2 else "Priest"},
            "open_questions": [f"Does {i} stack?"],
        }
        for i in range(n)
    ]
    catalog.add(parse_discoveries(items, ORIGIN), "t")
    return catalog


def test_families_are_compact_recent_first_and_exclude_retired(tmp_path):
    catalog = _catalog(tmp_path)
    catalog.set_status("d0", "retired", "superseded", "t")
    out = families(catalog, "wow")
    assert len(out) == 2 and out[0].startswith("Idea 2:")
    assert all(len(f) <= 220 for f in out)
    assert families(catalog, "other") == []


def test_gaps_rank_thin_regions_first_and_collect_questions(tmp_path):
    catalog = _catalog(tmp_path, n=3)  # Priest x2, Warlock x1, Shaman x0
    report = gaps(catalog, "wow", parse_dimensions(["class=Warlock,Priest,Shaman"]))
    assert [r["value"] for r in report["coverage"]["class"]] == ["Shaman", "Warlock", "Priest"]
    assert len(report["open_questions"]) == 3
    lines = directives(report)
    assert lines[0].startswith("Prefer ideas where class is Shaman or Warlock")


@pytest.mark.parametrize("bad", ["class", "class=", "=a,b"])
def test_dimensions_must_be_declared_explicitly(bad):
    with pytest.raises(ValueError):
        parse_dimensions([bad])


def test_independent_policy_injects_nothing(tmp_path):
    request = ExplorationRequest(request_id="r", objective="o")
    injected = apply_policy(request, _catalog(tmp_path), "independent")
    assert injected == {"policy": "independent", "families": 0, "directives": []}
    assert request.explored_families == [] and request.constraints == []


def test_catalog_aware_and_gap_directed_respect_request_limits(tmp_path):
    catalog = _catalog(tmp_path, n=MAX_FAMILIES + 10)
    request = ExplorationRequest(request_id="r", objective="o", explored_families=["mine"] * 30)
    injected = apply_policy(request, catalog, "gap-directed", "wow", {"class": ["Shaman"]})
    assert len(request.explored_families) == 100  # never exceeds the contract limit
    assert injected["families"] == 70
    assert request.constraints and injected["directives"]
    ExplorationRequest.model_validate(request.model_dump())


def test_unknown_policy_is_rejected(tmp_path):
    with pytest.raises(ValueError):
        apply_policy(
            ExplorationRequest(request_id="r", objective="o"), _catalog(tmp_path), "random"
        )


def test_cycle_summary_uses_each_candidates_best_match():
    results = [
        {
            "comparisons": [
                {"classification": "related_but_distinct"},
                {"classification": "conceptual_duplicate"},
            ]
        },
        {"comparisons": [{"classification": "meaningful_variant"}]},
        {"comparisons": []},
    ]
    summary = cycle_summary(results)
    assert summary["by_classification"] == {
        "conceptual_duplicate": 1,
        "meaningful_variant": 1,
        "new_discovery": 1,
    }
    assert summary["new_share"] == pytest.approx(0.333)
    assert summary["fresh_share"] == pytest.approx(0.667)


def test_trend_flags_diminishing_returns():
    cycles = [{"summary": {"new_share": s}} for s in (0.8, 0.6, 0.4)]
    assert (
        trend(cycles)["diminishing_returns"] is True
        and "change perspective" in trend(cycles)["advice"]
    )
    assert (
        trend([{"summary": {"new_share": s}} for s in (0.5, 0.7, 0.6)])["diminishing_returns"]
        is False
    )


def _cli(*args):
    env = {
        **os.environ,
        "PYTHONPATH": os.pathsep.join(sys.path),
        "HOWL_FORBID_LOCAL_INFERENCE": "1",
    }
    return subprocess.run(
        [sys.executable, "-m", "howldream.cli", *args],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


def test_explore_with_catalog_records_the_policy_and_injected_families(tmp_path):
    _catalog(tmp_path)
    request = tmp_path / "req.json"
    request.write_text(
        ExplorationRequest(request_id="r1", objective="new warlock engines").model_dump_json()
    )
    out = _cli(
        "explore",
        str(request),
        "--output",
        str(tmp_path / "runs"),
        "--catalog",
        str(tmp_path / "cat"),
        "--novelty-policy",
        "gap-directed",
        "--catalog-domain",
        "wow",
        "--dimension",
        "class=Warlock,Priest,Shaman",
    )
    assert out.returncode == 0, out.stderr
    run_dir = next((tmp_path / "runs").iterdir())
    experiment = json.loads((run_dir / "experiment.json").read_text())
    assert any(f.startswith("Idea 2:") for f in experiment["explored_families"])
    assert any("Shaman" in c for c in experiment["constraints"])
    envelope = json.loads((run_dir / "exploration_envelope.json").read_text())
    novelty = envelope["provenance"]["request_provenance"]["novelty"]
    assert (
        novelty["policy"] == "gap-directed" and novelty["families"] == 3 and novelty["directives"]
    )


def test_compare_cycles_are_recorded_and_reported(tmp_path):
    _catalog(tmp_path)
    cand = tmp_path / "c.json"
    cand.write_text(
        json.dumps(
            [
                {
                    "id": "n1",
                    "title": "brand new",
                    "mechanism": "totally unrelated approach here",
                    "domain": "wow",
                    "metadata": {"class": "Shaman"},
                    "origin": ORIGIN,
                }
            ]
        )
    )
    for label in ("cycle-1", "cycle-2"):
        assert (
            _cli(
                "catalog",
                "compare",
                str(tmp_path / "cat"),
                "--file",
                str(cand),
                "--scope-key",
                "class",
                "--cycle",
                label,
            ).returncode
            == 0
        )
    report = json.loads(_cli("catalog", "cycles", str(tmp_path / "cat")).stdout)
    assert [c["label"] for c in report["cycles"]] == ["cycle-1", "cycle-2"]
    assert report["new_share_by_cycle"] == [1.0, 1.0]
    families_out = json.loads(
        _cli("catalog", "families", str(tmp_path / "cat"), "--domain", "wow").stdout
    )
    assert families_out[0].startswith("Idea 2:")
