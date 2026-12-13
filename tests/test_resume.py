"""Resume a PARTIAL run in a child run without replaying completed calls (backlog #14)."""

import os
import sys

import pytest
from howl_provider_core import CommandConfig, ProviderError

from howldream import engine
from howldream.artifacts import load_run
from howldream.engine import _recorded_timeout_cap, recover_run, replay, resume_run, run
from howldream.providers import MockProvider, RemoteCommandProvider
from howldream.schema import Evidence, Experiment, Generation, ProviderConfig

try:
    import fcntl
except ImportError:  # pragma: no cover
    fcntl = None


def _experiment(**extra) -> Experiment:
    values = {
        "schema_version": 1,
        "name": "resume",
        "objective": "Find unconventional ways to detect hallucination.",
        "mode": "dream",
        "baseline": Generation(candidates=1, temperature=0.2),
        "generation": Generation(candidates=3, temperature=1.1),
        "max_calls": 4,
        "evidence": [Evidence(id="s1", text="ledger", facts={})],
        "provider": ProviderConfig(kind="mock"),
    }
    values.update(extra)
    return Experiment(**values)


class Counting(MockProvider):
    def __init__(self, fail_on: dict | None = None):
        super().__init__()
        self.calls = 0
        self.fail_on = fail_on or {}

    def generate(self, *args, **kwargs):
        self.calls += 1
        if self.calls in self.fail_on:
            raise self.fail_on[self.calls]
        return super().generate(*args, **kwargs)


def _run_in(root):
    """The run directory under an output root (which also holds resume lock files)."""
    return next(p for p in sorted(root.iterdir()) if p.is_dir() and p.name.startswith("hd-"))


def _interrupted(tmp_path, at=3, **extra):
    with pytest.raises(KeyboardInterrupt):
        run(
            _experiment(**extra),
            tmp_path / "runs",
            provider_override=Counting({at: KeyboardInterrupt()}),
        )
    return next((tmp_path / "runs").iterdir())


def test_resume_reuses_completed_slots_and_generates_only_the_rest(tmp_path):
    parent = _interrupted(tmp_path)
    provider = Counting()
    child = resume_run(parent, tmp_path / "out", provider_override=provider, max_calls=2)
    artifacts = load_run(child)
    manifest = artifacts["manifest"]
    assert manifest["parent_run"] == parent.name and manifest["status"] == "COMPLETE"
    assert provider.calls == 2  # two missing candidate slots; nothing replayed
    assert manifest["call_count"] == 2
    carried = [r for r in artifacts["baseline"] + artifacts["candidates"] if r.get("carried_from")]
    assert len(carried) == 2 and {r["carried_from"] for r in carried} == {parent.name}
    assert len(artifacts["candidates"]) == 3 and len(artifacts["baseline"]) == 1
    assert manifest["resume"]["carried_slots"] == 2 and manifest["resume"]["missing_slots"] == 2
    assert manifest["resume"]["possibly_completed_remotely"] == 1  # the call in flight at interrupt


def test_recovered_parent_reports_unknown_in_flight_calls(tmp_path, monkeypatch):
    class Died(BaseException):
        pass

    monkeypatch.setattr(engine, "persist", lambda *_a, **_k: (_ for _ in ()).throw(Died()))
    with pytest.raises(Died):
        run(_experiment(), tmp_path / "runs", provider_override=Counting())
    monkeypatch.undo()
    parent = next((tmp_path / "runs").iterdir())
    recover_run(parent)
    # A recovered run of 4 completed calls has nothing missing.
    with pytest.raises(ValueError, match="every slot"):
        resume_run(parent, tmp_path / "out")


def test_budget_exhausted_parent_needs_a_new_budget(tmp_path):
    parent = run(_experiment(max_calls=2), tmp_path / "runs")
    assert load_run(parent)["manifest"]["stop_reason"] == "BUDGET_EXHAUSTED"
    with pytest.raises(ValueError, match="whole call budget"):
        resume_run(parent, tmp_path / "out")
    child = resume_run(parent, tmp_path / "out", max_calls=2)
    assert load_run(child)["manifest"]["status"] == "COMPLETE"


def test_provider_stops_are_resumable(tmp_path):
    failure = ProviderError("401 unauthorized")
    parent = run(_experiment(), tmp_path / "runs", provider_override=Counting({2: failure}))
    assert load_run(parent)["manifest"]["stop_reason"] == "PROVIDER_AUTHENTICATION"
    child = resume_run(parent, tmp_path / "out")
    assert load_run(child)["manifest"]["resume"]["missing_slots"] == 3


def test_complete_runs_have_nothing_to_resume(tmp_path):
    parent = run(_experiment(), tmp_path / "runs")
    with pytest.raises(ValueError, match="not PARTIAL"):
        resume_run(parent, tmp_path / "out")


def test_changed_implementation_requires_explicit_permission(tmp_path, monkeypatch):
    parent = _interrupted(tmp_path)
    monkeypatch.setattr(engine, "implementation_hash", lambda: "different")
    with pytest.raises(ValueError, match="implementation changed"):
        resume_run(parent, tmp_path / "out")
    child = resume_run(parent, tmp_path / "out", allow_changed=True)
    assert load_run(child)["manifest"]["resume"]["changed"] == ["implementation_hash"]


def test_retention_disabled_runs_cannot_resume(tmp_path):
    parent = _interrupted(tmp_path, retain_text=False)
    with pytest.raises(ValueError, match="retention disabled"):
        resume_run(parent, tmp_path / "out")


@pytest.mark.skipif(fcntl is None, reason="flock is POSIX-only")
def test_concurrent_resumes_of_one_run_are_refused(tmp_path):
    parent = _interrupted(tmp_path)
    (tmp_path / "out").mkdir()
    fd = os.open(tmp_path / "out" / f".resume-{parent.name}.lock", os.O_RDWR | os.O_CREAT, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        with pytest.raises(ValueError, match="in progress"):
            resume_run(parent, tmp_path / "out")
    finally:
        os.close(fd)
    child = resume_run(parent, tmp_path / "out", max_calls=2)
    assert load_run(child)["manifest"]["status"] == "COMPLETE"


def test_a_resumed_run_can_itself_be_resumed(tmp_path):
    parent = _interrupted(tmp_path, at=2)
    with pytest.raises(KeyboardInterrupt):
        resume_run(parent, tmp_path / "out1", provider_override=Counting({2: KeyboardInterrupt()}))
    child = _run_in(tmp_path / "out1")
    assert load_run(child)["manifest"]["status"] == "PARTIAL"
    grandchild = resume_run(child, tmp_path / "out2", max_calls=3)
    artifacts = load_run(grandchild)
    assert artifacts["manifest"]["status"] == "COMPLETE"
    assert artifacts["manifest"]["parent_run"] == child.name
    assert len(artifacts["candidates"]) == 3


def test_interrupted_resume_is_recoverable_and_does_not_count_carried_as_calls(
    tmp_path, monkeypatch
):
    parent = _interrupted(tmp_path)

    class Died(BaseException):
        pass

    monkeypatch.setattr(engine, "persist", lambda *_a, **_k: (_ for _ in ()).throw(Died()))
    with pytest.raises(Died):
        resume_run(parent, tmp_path / "out", provider_override=Counting(), max_calls=2)
    monkeypatch.undo()
    child = _run_in(tmp_path / "out")
    recover_run(child)
    manifest = load_run(child)["manifest"]
    assert manifest["call_count"] == 2  # carried records are not calls
    assert manifest["resume"]["parent"] == parent.name


def test_command_runs_need_a_profile_and_corrupt_parents_are_rejected(tmp_path):
    parent = _interrupted(tmp_path)
    (parent / "candidates.jsonl").write_text("tampered\n")
    with pytest.raises(ValueError, match="integrity"):
        resume_run(parent, tmp_path / "out")
    other = tmp_path / "other"
    parent2 = _interrupted(other, provider=ProviderConfig(kind="command", allow_remote=True))
    with pytest.raises(ValueError, match="allow-remote"):
        resume_run(parent2, tmp_path / "out")
    with pytest.raises(ValueError, match="command-config"):
        resume_run(parent2, tmp_path / "out", allow_remote=True)


def test_default_budget_counts_the_parents_attempted_calls(tmp_path):
    """The in-flight call may have cost money remotely, so it counts as spent."""
    parent = _interrupted(tmp_path)  # budget 4, 3 attempted (2 completed + 1 in flight)
    child = resume_run(parent, tmp_path / "out")
    manifest = load_run(child)["manifest"]
    assert manifest["resume"]["call_budget"] == 1 and manifest["call_count"] == 1
    assert manifest["status"] == "PARTIAL" and manifest["stop_reason"] == "BUDGET_EXHAUSTED"


# -- review findings (resume review, 2026-12-04) --------------------------------------------
class AlwaysMatch:
    def research(self, text, objective=""):
        from howldream.prior_art import PriorArtMatch

        return PriorArtMatch(title="known", source_ref="x", summary="s", matched_terms=["a"])


def test_prior_art_slot_accepted_at_budget_exhaustion_is_carried(tmp_path):
    parent = run(_experiment(max_calls=3), tmp_path / "runs", prior_art_researcher=AlwaysMatch())
    accepted = [r for r in load_run(parent)["candidates"] if r.get("accepted")]
    assert len(accepted) == 1 and accepted[0]["status"] == "WHEEL_REINVENTED"
    provider = Counting()
    child = resume_run(parent, tmp_path / "out", provider_override=provider, max_calls=5)
    candidates = load_run(child)["candidates"]
    assert any(r["index"] == 0 and r.get("carried_from") for r in candidates)
    assert provider.calls == 2  # slots 1 and 2 only; the accepted slot 0 is not regenerated
    assert "prior_art_researcher" in load_run(child)["manifest"]["resume"]["not_carried"]


def test_in_flight_count_includes_successful_structured_repairs(tmp_path):
    schema = {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]}
    with pytest.raises(KeyboardInterrupt):
        run(
            _experiment(max_calls=8, output_schema=schema, structured_repairs=1),
            tmp_path / "runs",
            provider_override=Counting({5: KeyboardInterrupt()}),
        )
    parent = next((tmp_path / "runs").iterdir())
    child = resume_run(parent, tmp_path / "out", max_calls=4)
    assert load_run(child)["manifest"]["resume"]["possibly_completed_remotely"] == 1


def test_in_flight_count_ignores_carried_records_and_keeps_their_origin(tmp_path):
    parent = _interrupted(tmp_path, at=2)
    with pytest.raises(KeyboardInterrupt):
        resume_run(parent, tmp_path / "out1", provider_override=Counting({2: KeyboardInterrupt()}))
    child = _run_in(tmp_path / "out1")
    grandchild = resume_run(child, tmp_path / "out2", max_calls=3)
    artifacts = load_run(grandchild)
    assert artifacts["manifest"]["resume"]["possibly_completed_remotely"] == 1
    carried = [r for r in artifacts["baseline"] + artifacts["candidates"] if r.get("carried_via")]
    assert carried and {r["carried_from"] for r in carried} == {parent.name}
    assert {r["carried_via"] for r in carried} == {child.name}


def test_killed_parent_in_flight_call_counts_as_spent(tmp_path, monkeypatch):
    class Died(BaseException):
        pass

    class Kill(Counting):
        def generate(self, *a, **k):
            if self.calls == 2:  # killed inside the third call, before it returns
                self.calls += 1
                raise Died()
            return super().generate(*a, **k)

    monkeypatch.setattr(engine, "persist", lambda *_a, **_k: (_ for _ in ()).throw(Died()))
    with pytest.raises(Died):
        run(_experiment(), tmp_path / "runs", provider_override=Kill())
    monkeypatch.undo()
    parent = next((tmp_path / "runs").iterdir())
    recover_run(parent)
    child = resume_run(parent, tmp_path / "out")
    assert load_run(child)["manifest"]["resume"]["call_budget"] == 1  # 4 - (2 done + 1 in flight)


def test_repeated_resume_is_refused_unless_allowed_and_budget_is_shared(tmp_path):
    parent = _interrupted(tmp_path, at=2)  # budget 4, 2 attempted
    first = resume_run(parent, tmp_path / "out", max_calls=1)
    assert load_run(first)["manifest"]["call_count"] == 1
    with pytest.raises(ValueError, match="already resumed"):
        resume_run(parent, tmp_path / "out")
    second = resume_run(parent, tmp_path / "out", allow_repeat=True)
    info = load_run(second)["manifest"]["resume"]
    assert info["call_budget"] == 1 and info["earlier_resumes"] == [first.name]


def test_resume_leaves_the_parent_directory_untouched_and_rejects_bad_budgets(tmp_path):
    parent = _interrupted(tmp_path)
    before = sorted(p.name for p in parent.iterdir())
    with pytest.raises(ValueError, match="at least 1"):
        resume_run(parent, tmp_path / "out", max_calls=0)
    resume_run(parent, tmp_path / "out", max_calls=2)
    assert sorted(p.name for p in parent.iterdir()) == before


def test_provider_override_is_listed_as_a_change(tmp_path):
    parent = _interrupted(tmp_path, provider=ProviderConfig(kind="mock", model="parent-model"))
    child = resume_run(parent, tmp_path / "out", provider_override=Counting(), max_calls=2)
    assert load_run(child)["manifest"]["resume"]["changed"] == ["provider"]
    same = _interrupted(tmp_path / "same")
    child = resume_run(same, tmp_path / "out2", provider_override=Counting(), max_calls=2)
    assert load_run(child)["manifest"]["resume"]["changed"] == []


def test_cli_resume_exit_codes(tmp_path):
    import json
    import subprocess
    import sys

    env = {
        **os.environ,
        "PYTHONPATH": os.pathsep.join(sys.path),
        "HOWL_FORBID_LOCAL_INFERENCE": "1",
    }

    def cli(*args):
        return subprocess.run(
            [sys.executable, "-m", "howldream.cli", "resume", *args],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )

    parent = _interrupted(tmp_path)
    partial = cli(str(parent), "--output", str(tmp_path / "a"))  # default budget 1 of 2 missing
    assert partial.returncode == 1 and json.loads(partial.stdout)["status"] == "PARTIAL"
    refused = cli(str(parent), "--output", str(tmp_path / "a"))
    assert refused.returncode == 2 and "already resumed" in refused.stderr
    done = cli(str(parent), "--output", str(tmp_path / "b"), "--max-calls", "2")
    assert done.returncode == 0 and json.loads(done.stdout)["resume"]["parent"] == parent.name


def test_a_killed_unrecovered_child_counts_as_an_earlier_resume(tmp_path, monkeypatch):
    parent = _interrupted(tmp_path, at=2)  # budget 4, 2 attempted

    class Died(BaseException):
        pass

    monkeypatch.setattr(engine, "persist", lambda *_a, **_k: (_ for _ in ()).throw(Died()))
    with pytest.raises(Died):
        resume_run(parent, tmp_path / "out", provider_override=Counting(), max_calls=1)
    monkeypatch.undo()
    child = next(p for p in (tmp_path / "out").iterdir() if p.is_dir())
    assert not (child / "manifest.json").exists()
    with pytest.raises(ValueError, match="already resumed"):
        resume_run(parent, tmp_path / "out")
    second = resume_run(parent, tmp_path / "out", allow_repeat=True)
    assert load_run(second)["manifest"]["resume"]["call_budget"] == 1  # 4 - 2 - child's grant of 1


def test_a_recovered_killed_child_is_charged_its_in_flight_call(tmp_path, monkeypatch):
    parent = _interrupted(tmp_path, at=2, max_calls=6)  # 2 attempted

    class Died(BaseException):
        pass

    class Kill(Counting):
        def generate(self, *a, **k):
            if self.calls == 1:  # killed inside the child's second call
                self.calls += 1
                raise Died()
            return super().generate(*a, **k)

    monkeypatch.setattr(engine, "persist", lambda *_a, **_k: (_ for _ in ()).throw(Died()))
    with pytest.raises(Died):
        resume_run(parent, tmp_path / "out", provider_override=Kill(), max_calls=3)
    monkeypatch.undo()
    child = next(p for p in (tmp_path / "out").iterdir() if p.is_dir())
    recover_run(child)
    second = resume_run(parent, tmp_path / "out", allow_repeat=True)
    # 6 - 2 (parent) - 1 completed - 1 in flight in the killed child
    assert load_run(second)["manifest"]["resume"]["call_budget"] == 2


def test_a_partial_run_with_failed_slots_and_no_stop_reason_is_resumable(tmp_path):
    """Dogfood C: AGY rate limits between successes left two slots empty and no stop_reason."""
    flaky = Counting(
        {2: ProviderError("429 rate limit reached"), 4: ProviderError("429 rate limit reached")}
    )
    parent = run(_experiment(max_calls=6), tmp_path / "runs", provider_override=flaky)
    manifest = load_run(parent)["manifest"]
    assert manifest["status"] == "PARTIAL" and not manifest.get("stop_reason")
    provider = Counting()
    child = resume_run(parent, tmp_path / "out", provider_override=provider, max_calls=2)
    artifacts = load_run(child)
    assert artifacts["manifest"]["status"] == "COMPLETE" and provider.calls == 2
    assert artifacts["manifest"]["resume"]["possibly_completed_remotely"] == 0
    assert len(artifacts["candidates"]) == 3


def _command_provider(timeout):
    script = "import json; print(json.dumps({'text': 'IDEA: X'}))"
    return RemoteCommandProvider(
        CommandConfig(
            (sys.executable, "-c", script), True, timeout_seconds=timeout, adapter="generic-json"
        )
    )


def _capped_command_parent(tmp_path, profile=300, cap=60):
    """A PARTIAL command run (budget exhausted) that was capped at ``cap`` seconds."""
    experiment = _experiment(
        provider=ProviderConfig(kind="command", allow_remote=True), max_calls=2
    )
    return run(
        experiment,
        tmp_path / "runs",
        provider_override=_command_provider(profile),
        per_call_timeout_cap=cap,
    )


def _limit(path):
    return load_run(path)["manifest"]["budget_enforcement"]["per_call_timeout_seconds"]


def test_resume_keeps_the_parents_timeout_cap(tmp_path):
    parent = _capped_command_parent(tmp_path)
    assert _limit(parent)["limit"] == 60
    child = resume_run(
        parent,
        tmp_path / "out",
        provider_override=_command_provider(300),
        allow_remote=True,
        max_calls=2,
    )
    entry = _limit(child)
    assert (entry["limit"], entry["set_by"]) == (60, "exploration_budget")
    assert (entry["profile_seconds"], entry["budget_seconds"]) == (300, 60)


def test_replay_keeps_the_parents_timeout_cap(tmp_path):
    parent = _capped_command_parent(tmp_path)
    child = replay(
        parent, tmp_path / "out", allow_remote=True, provider_override=_command_provider(300)
    )
    assert _limit(child)["limit"] == 60


def test_a_budget_above_the_profile_is_still_recorded_and_carried(tmp_path):
    parent = _capped_command_parent(tmp_path, profile=30, cap=120)
    assert (_limit(parent)["limit"], _limit(parent)["budget_seconds"]) == (30, 120)
    child = resume_run(
        parent,
        tmp_path / "out",
        provider_override=_command_provider(30),
        allow_remote=True,
        max_calls=2,
    )
    assert (_limit(child)["limit"], _limit(child)["budget_seconds"]) == (30, 120)


def test_a_run_recorded_without_a_budget_stays_uncapped_on_resume(tmp_path):
    """Pre-fix runs (and plain runs) carry no budget_seconds, so nothing is capped."""
    parent = _capped_command_parent(tmp_path, cap=None)
    child = resume_run(
        parent,
        tmp_path / "out",
        provider_override=_command_provider(300),
        allow_remote=True,
        max_calls=2,
    )
    assert (_limit(child)["limit"], _limit(child)["budget_seconds"]) == (300, None)


@pytest.mark.parametrize(
    "recorded, expected",
    [
        (60, 60),
        (1, 1),
        (600, 600),
        (0, None),
        (601, None),
        (-5, None),
        (True, None),
        (60.0, None),
        ("60", None),
        (None, None),
    ],
)
def test_recorded_timeout_cap_accepts_only_a_plausible_integer(recorded, expected):
    manifest = {"budget_enforcement": {"per_call_timeout_seconds": {"budget_seconds": recorded}}}
    assert _recorded_timeout_cap(manifest) == expected


@pytest.mark.parametrize(
    "manifest",
    [
        {},
        {"budget_enforcement": None},
        {"budget_enforcement": []},
        {"budget_enforcement": {}},
        {"budget_enforcement": {"per_call_timeout_seconds": "x"}},
    ],
)
def test_recorded_timeout_cap_tolerates_missing_or_malformed_manifests(manifest):
    assert _recorded_timeout_cap(manifest) is None
