"""Pin what run, recover and resume write, so the call ledger can be unified safely.

Each scenario drives a real run and records (a) the checkpoint entries a killed process
leaves, (b) the manifest and slots recovery rebuilds from them, (c) the manifest and slots of
the same run finishing in-process, and for resume (d) the child run's accounting. Run ids,
timestamps, hashes of the implementation and latencies are normalized away. Expected values
live in ``tests/golden/engine_call_ledger.json``; regenerate them deliberately with
``HOWLDREAM_UPDATE_GOLDEN=1`` and review the diff.
"""

import json
import os
import re
from pathlib import Path

import pytest
from howl_provider_core import ProviderError

from howldream import engine
from howldream.artifacts import load_run
from howldream.call_ledger import CallLedger
from howldream.engine import CHECKPOINT_NAME, recover_run, resume_run, run
from howldream.prior_art import PriorArtMatch, extract_idea_line
from howldream.providers import MockProvider, Response
from howldream.schema import Evidence, Experiment, Generation, ProviderConfig

GOLDEN = Path(__file__).parent / "golden" / "engine_call_ledger.json"
SCHEMA = {
    "type": "object",
    "required": ["title"],
    "properties": {"title": {"type": "string"}},
}
GOOD = '```json\n[{"title": "ok"}]\n```'
RUN_ID = re.compile(r"hd-\d{8}-\d{6}-[0-9a-f]{12}")


def _experiment(**extra) -> Experiment:
    values = {
        "schema_version": 1,
        "name": "ledger",
        "objective": "Find unconventional ways to detect hallucination.",
        "mode": "dream",
        "baseline": Generation(candidates=1, temperature=0.2),
        "generation": Generation(candidates=2, temperature=1.1),
        "max_calls": 6,
        "evidence": [Evidence(id="s1", text="unrelated weather station record", facts={})],
        "provider": ProviderConfig(kind="mock"),
    }
    values.update(extra)
    return Experiment(**values)


class Sequence(MockProvider):
    """Mock provider: fixed texts for chosen calls, chosen exceptions for others."""

    def __init__(self, texts: dict[int, str] | None = None, failures: dict | None = None):
        super().__init__()
        self.calls = 0
        self.texts = texts or {}
        self.failures = failures or {}

    def generate(self, prompt, condition, index, temperature, seed):
        self.calls += 1
        if self.calls in self.failures:
            raise self.failures[self.calls]
        if self.calls in self.texts:
            return Response(
                text=self.texts[self.calls],
                model="fake",
                execution={"inference_occurred": True, "mocked": False},
            )
        response = super().generate(prompt, condition, index, temperature, seed)
        if condition == "baseline":
            response.text = "IDEA: Review every answer manually with a printed checklist."
        return response


class AlwaysPriorArt:
    def research(self, text, objective=""):
        return PriorArtMatch(
            title=extract_idea_line(text).replace("IDEA:", "").strip()[:40],
            source_ref="local",
            summary="known approach",
            matched_terms=["ledger"],
            confidence="MEDIUM",
        )


class Died(BaseException):
    pass


class _Names:
    """Stable names for run ids, in order of first appearance."""

    def __init__(self):
        self.seen: dict[str, str] = {}

    def __call__(self, text: str) -> str:
        def swap(match):
            return self.seen.setdefault(match.group(0), f"<RUN{len(self.seen) + 1}>")

        return RUN_ID.sub(swap, text)


def _slot(record: dict, names) -> dict:
    structured = record.get("structured")
    row = {
        "id": names(record["id"]),
        "slot": [record["trial"], record["index"]],
        "condition": record["condition"],
        "status": record["status"],
        "accepted": record.get("accepted"),
        "retries": record.get("retries"),
        "seed": record.get("seed"),
        "output_hash": record["output_hash"][:12],
        "prompt_hash": record["prompt_hash"][:12],
        "prior_art": (record.get("prior_art_match") or {}).get("title"),
        "carried_from": names(record["carried_from"]) if record.get("carried_from") else None,
        "carried_via": names(record["carried_via"]) if record.get("carried_via") else None,
    }
    if structured:
        row["structured"] = {
            "repaired": structured.get("repaired"),
            "repair_skipped": structured.get("repair_skipped"),
            "items": len(structured.get("items", [])),
            "errors": structured.get("errors"),
            "original_errors": structured.get("original_errors"),
            "repair_model": structured.get("repair_model"),
        }
    return row


def _manifest(manifest: dict, names) -> dict:
    keys = (
        "status",
        "stop_reason",
        "call_count",
        "call_count_basis",
        "replay_available",
        "mode",
    )
    out = {k: manifest.get(k) for k in keys}
    out["errors"] = json.loads(names(json.dumps(manifest["errors"], sort_keys=True)))
    out["warnings"] = [names(w) for w in manifest["warnings"]]
    out["parent_run"] = names(manifest["parent_run"]) if manifest.get("parent_run") else None
    resume = manifest.get("resume")
    out["resume"] = json.loads(names(json.dumps(resume, sort_keys=True))) if resume else None
    return out


def _view(artifacts: dict, names) -> dict:
    return {
        "manifest": _manifest(artifacts["manifest"], names),
        "baseline": [_slot(r, names) for r in artifacts["baseline"]],
        "candidates": [_slot(r, names) for r in artifacts["candidates"]],
        "explored_families": artifacts["experiment"].get("explored_families"),
    }


def _entry(entry: dict, names) -> dict:
    if entry["kind"] == "header":
        manifest = entry["manifest"]
        return {
            "kind": "header",
            "schema": entry["schema"],
            "run_id": names(entry["run_id"]),
            "wake_now": entry["wake_now"],
            "manifest_status": manifest["status"],
            "manifest_errors": manifest["errors"],
            "manifest_keys": sorted(manifest),
            "experiment_families": entry["experiment"].get("explored_families"),
        }
    row = {k: entry[k] for k in ("kind", "group", "family", "carried", "call") if k in entry}
    if "record" in entry:
        row["record"] = _slot(entry["record"], names)
    if "record_id" in entry:
        row["record_id"] = names(entry["record_id"])
    if "structured" in entry:
        row["structured_repaired"] = entry["structured"].get("repaired")
        row["structured_skipped"] = entry["structured"].get("repair_skipped")
    if "error" in entry:
        row["error"] = json.loads(names(json.dumps(entry["error"], sort_keys=True)))
    row["redacted"] = entry.get("redacted")
    return row


def _only(root: Path) -> Path:
    runs = [p for p in root.iterdir() if p.is_dir() and p.name.startswith("hd-")]
    assert len(runs) == 1
    return runs[0]


def _killed(root: Path, make, **kwargs) -> Path:
    """A run whose process died after its calls and before persisting."""
    original = engine.persist

    def die(*_args, **_kwargs):
        raise Died

    engine.persist = die
    try:
        with pytest.raises(Died):
            run(make(), root, **kwargs)
    finally:
        engine.persist = original
    return _only(root)


def _scenario_run(tmp_path, make, provider, **kwargs) -> dict:
    """(a) checkpoint, (b) recovered run, (c) the same run finishing in-process."""
    names = _Names()
    killed_root = tmp_path / "killed"
    killed = _killed(killed_root, make, provider_override=provider(), **kwargs)
    entries = [json.loads(line) for line in (killed / CHECKPOINT_NAME).read_text().splitlines()]
    checkpoint = [_entry(e, names) for e in entries]
    recover_run(killed)
    assert not (killed / CHECKPOINT_NAME).exists()
    recovered = _view(load_run(killed), names)
    live_root = tmp_path / "live"
    try:
        live = run(make(), live_root, provider_override=provider(), **kwargs)
    except KeyboardInterrupt:
        live = _only(live_root)
    assert not (live / CHECKPOINT_NAME).exists()
    return {
        "checkpoint": checkpoint,
        "recovered": recovered,
        "live": _view(load_run(live), _Names()),
    }


def _structured(**extra):
    return lambda: _experiment(
        generation=Generation(candidates=1, temperature=1.1),
        output_schema=SCHEMA,
        structured_repairs=1,
        **extra,
    )


def _scenarios(tmp_path) -> dict:
    out: dict[str, dict] = {}

    def case(name, *args, **kwargs):
        sub = tmp_path / name
        sub.mkdir()
        out[name] = _scenario_run(sub, *args, **kwargs)

    def plain():
        return _experiment()

    case("plain", plain, lambda: Sequence())
    case(
        "repair_succeeds",
        _structured(max_calls=4),
        lambda: Sequence({1: GOOD, 2: "IDEA: no block", 3: GOOD}),
    )
    case(
        "repair_skipped_for_budget",
        _structured(max_calls=2),
        lambda: Sequence({1: GOOD, 2: "IDEA: no block"}),
    )
    case(
        "repair_call_fails",
        _structured(max_calls=4),
        lambda: Sequence({1: GOOD, 2: "IDEA: no block"}, {3: ProviderError("boom")}),
    )
    case(
        "prior_art_retries_then_accepts",
        lambda: _experiment(generation=Generation(candidates=1, temperature=1.1), max_calls=8),
        lambda: Sequence(),
        prior_art_researcher=AlwaysPriorArt(),
    )
    case(
        "prior_art_accepted_at_budget",
        lambda: _experiment(generation=Generation(candidates=1, temperature=1.1), max_calls=3),
        lambda: Sequence(),
        prior_art_researcher=AlwaysPriorArt(),
    )
    built: list[Sequence] = []

    def alternating() -> Sequence:
        built.append(Sequence(failures={2: ProviderError("429"), 4: ValueError("odd")}))
        return built[-1]

    case(
        "failures_between_successes",
        lambda: _experiment(generation=Generation(candidates=4, temperature=1.1)),
        alternating,
    )
    # success, failure, success, failure, success: five slots, each provider call made
    assert [p.calls for p in built] == [5, 5]
    case(
        "rate_limit_stop",
        plain,
        lambda: Sequence(failures={2: ProviderError("429"), 3: ProviderError("429")}),
    )
    case("interrupted_mid_slot", plain, lambda: Sequence(failures={3: KeyboardInterrupt()}))
    return out


def _resume_scenarios(tmp_path) -> dict:
    """(d) the child of an interrupted parent, in-process and killed-then-recovered."""
    names = _Names()
    out: dict[str, dict] = {}
    parent_root = tmp_path / "parents"
    with pytest.raises(KeyboardInterrupt):
        run(
            _experiment(),
            parent_root,
            provider_override=Sequence(failures={3: KeyboardInterrupt()}),
        )
    parent = _only(parent_root)
    names(parent.name)
    out["parent"] = _view(load_run(parent), names)

    killed_root = tmp_path / "child_killed"
    original = engine.persist

    def die(*_a, **_k):
        raise Died

    engine.persist = die
    try:
        with pytest.raises(Died):
            resume_run(parent, killed_root, provider_override=Sequence(), max_calls=3)
    finally:
        engine.persist = original
    killed = _only(killed_root)
    entries = [json.loads(line) for line in (killed / CHECKPOINT_NAME).read_text().splitlines()]
    out["child_checkpoint"] = [_entry(e, names) for e in entries]
    recover_run(killed)
    out["child_recovered"] = _view(load_run(killed), names)

    live_root = tmp_path / "child_live"
    child = resume_run(parent, live_root, provider_override=Sequence(), max_calls=3)
    out["child_live"] = _view(load_run(child), names)

    # A resumed child that is itself interrupted, then resumed again.
    again_root = tmp_path / "child_interrupted"
    with pytest.raises(KeyboardInterrupt):
        resume_run(
            parent, again_root, provider_override=Sequence(failures={1: KeyboardInterrupt()})
        )
    interrupted_child = _only(again_root)
    out["child_interrupted"] = _view(load_run(interrupted_child), names)
    grandchild = resume_run(
        interrupted_child, tmp_path / "grand", provider_override=Sequence(), max_calls=3
    )
    out["grandchild"] = _view(load_run(grandchild), names)
    return out


def _normalized(value):
    return json.loads(json.dumps(value, sort_keys=True))


def _check(actual: dict) -> None:
    actual = _normalized(actual)
    if os.environ.get("HOWLDREAM_UPDATE_GOLDEN") == "1":
        GOLDEN.parent.mkdir(exist_ok=True)
        merged = json.loads(GOLDEN.read_text()) if GOLDEN.exists() else {}
        merged.update(actual)
        GOLDEN.write_text(json.dumps(merged, indent=1, sort_keys=True) + "\n")
    expected = json.loads(GOLDEN.read_text())
    for key, value in actual.items():
        assert value == expected[key], key


def test_run_recover_and_live_artifacts_are_pinned(tmp_path):
    _check({"run": _scenarios(tmp_path)})


def test_resume_artifacts_are_pinned(tmp_path):
    _check({"resume": _resume_scenarios(tmp_path)})


def test_recovered_ledger_matches_the_live_ledger_where_nothing_was_in_flight(tmp_path):
    """A killed run's recovered slots and errors equal the in-process run's."""
    for name, scenario in _scenarios(tmp_path).items():
        recovered, live = scenario["recovered"], scenario["live"]
        assert recovered["baseline"] == live["baseline"], name
        assert recovered["candidates"] == live["candidates"], name
        assert recovered["explored_families"] == live["explored_families"], name
        completed_errors = [e for e in live["manifest"]["errors"] if e.get("code") != "INTERRUPTED"]
        assert [
            e for e in recovered["manifest"]["errors"] if e.get("code") != "INTERRUPTED"
        ] == completed_errors, name


def test_a_failing_checkpoint_write_leaves_the_prior_art_family_unrecorded():
    """Order is append, checkpoint, then family: a failed write must not leave the family."""

    def explode(entry):
        raise OSError("disk full")

    experiment = _experiment()
    artifacts = {"manifest": {"errors": []}, "baseline": [], "candidates": []}
    ledger = CallLedger(artifacts, experiment, sink=explode)
    record = {"id": "r", "trial": 0, "index": 0, "status": "WHEEL_REINVENTED"}
    entry = {"kind": "generation", "group": "candidates", "record": record, "family": "PRIOR_ART:x"}
    with pytest.raises(OSError, match="disk full"):
        ledger.record(entry)
    assert artifacts["candidates"] == [record]
    assert experiment.explored_families == []


def test_an_interrupted_run_analyses_without_a_family_whose_checkpoint_write_failed(
    tmp_path, monkeypatch
):
    seen = {}
    real_analyze = engine.analyze
    real_checkpoint = engine._checkpoint

    def spy(artifacts, experiment):
        seen["families"] = list(experiment.explored_families)
        seen["candidates"] = [r["id"] for r in artifacts["candidates"]]
        return real_analyze(artifacts, experiment)

    def failing(target, entry):
        if entry.get("family"):
            raise MemoryError("checkpoint write failed")
        return real_checkpoint(target, entry)

    monkeypatch.setattr(engine, "analyze", spy)
    monkeypatch.setattr(engine, "_checkpoint", failing)
    experiment = _experiment(generation=Generation(candidates=1, temperature=1.1), max_calls=8)
    with pytest.raises(MemoryError):
        run(
            experiment,
            tmp_path,
            provider_override=Sequence(),
            prior_art_researcher=AlwaysPriorArt(),
        )
    assert seen["families"] == []
    assert len(seen["candidates"]) == 1  # the attempt was appended before the write
