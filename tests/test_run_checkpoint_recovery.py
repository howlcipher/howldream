"""Interrupted runs keep completed provider calls (HDC-OBS-01, Claude Opus WoW mission).

Before the fix, run() held every generation in memory and wrote nothing until the end, so
an interrupt or crash during a multi-call remote run lost all completed (paid) calls.
"""

import json
import os
import signal
import subprocess
import sys
import textwrap
import threading
import time
from pathlib import Path

import pytest
from howl_provider_core import ProviderError

from howldream import engine
from howldream.artifacts import load_run
from howldream.engine import CHECKPOINT_NAME, REDACTION_WARNING, recover_run, run
from howldream.prior_art import PriorArtMatch, extract_idea_line
from howldream.providers import MockProvider
from howldream.schema import Evidence, Experiment, Generation, ProviderConfig


def _experiment(**overrides) -> Experiment:
    values = {
        "schema_version": 1,
        "name": "checkpoint",
        "objective": "Find unconventional ways to detect hallucination.",
        "mode": "dream",
        "baseline": Generation(candidates=1, temperature=0.2),
        "generation": Generation(candidates=3, temperature=1.1),
        "max_calls": 4,
        "evidence": [Evidence(id="s1", text="source ledger", facts={})],
        "provider": ProviderConfig(kind="mock"),
    }
    values.update(overrides)
    return Experiment(**values)


class ScriptedProvider(MockProvider):
    """Mock provider that raises a chosen exception on a chosen call number."""

    def __init__(self, fail_on: int, exc: BaseException):
        super().__init__()
        self.calls = 0
        self.fail_on = fail_on
        self.exc = exc

    def generate(self, *args, **kwargs):
        self.calls += 1
        if self.calls == self.fail_on:
            raise self.exc
        return super().generate(*args, **kwargs)


def _only_run(root: Path) -> Path:
    runs = [p for p in root.iterdir() if p.is_dir()]
    assert len(runs) == 1
    return runs[0]


def test_interrupt_persists_completed_calls_and_reraises(tmp_path):
    provider = ScriptedProvider(fail_on=3, exc=KeyboardInterrupt())
    with pytest.raises(KeyboardInterrupt):
        run(_experiment(), tmp_path, provider_override=provider)
    path = _only_run(tmp_path)
    artifacts = load_run(path)  # integrity index must be complete and valid
    manifest = artifacts["manifest"]
    assert manifest["status"] == "PARTIAL"
    assert manifest["stop_reason"] == "INTERRUPTED"
    assert {"code": "INTERRUPTED", "exception": "KeyboardInterrupt"} in manifest["errors"]
    assert manifest["call_count"] == 3  # the in-flight call was attempted
    assert len(artifacts["baseline"]) == 1
    assert len(artifacts["candidates"]) == 1
    assert not (path / CHECKPOINT_NAME).exists()


def test_completed_run_leaves_no_checkpoint_and_is_unchanged(tmp_path):
    path = run(_experiment(), tmp_path)
    artifacts = load_run(path)
    assert artifacts["manifest"]["status"] == "COMPLETE"
    assert "stop_reason" not in artifacts["manifest"]
    assert len(artifacts["candidates"]) == 3
    assert not (path / CHECKPOINT_NAME).exists()


def test_checkpoint_is_private_and_written_per_call(tmp_path, monkeypatch):
    seen: list[tuple[int, int]] = []
    original = engine._checkpoint

    def spy(target, entry):
        original(target, entry)
        seen.append((len(target.path.read_text().splitlines()), target.path.stat().st_mode & 0o777))

    monkeypatch.setattr(engine, "_checkpoint", spy)
    run(_experiment(), tmp_path)
    assert [count for count, _ in seen] == [2, 3, 4, 5]  # header plus one line per call
    assert {mode for _, mode in seen} == {0o600}


def _leave_checkpoint(tmp_path, monkeypatch, provider) -> Path:
    """Simulate a process that died after the calls but before persisting."""

    class Died(BaseException):
        pass

    def die(*_args, **_kwargs):
        raise Died

    monkeypatch.setattr(engine, "persist", die)
    with pytest.raises(Died):
        run(_experiment(), tmp_path, provider_override=provider)
    monkeypatch.undo()
    path = _only_run(tmp_path)
    assert (path / CHECKPOINT_NAME).exists()
    assert not (path / "manifest.json").exists()
    return path


def test_recover_rebuilds_partial_run_from_checkpoint(tmp_path, monkeypatch):
    path = _leave_checkpoint(tmp_path, monkeypatch, ScriptedProvider(3, KeyboardInterrupt()))
    recover_run(path)
    artifacts = load_run(path)
    manifest = artifacts["manifest"]
    assert manifest["status"] == "PARTIAL"
    assert manifest["stop_reason"] == "INTERRUPTED"
    assert manifest["call_count"] == 2  # only completed calls are known after a crash
    assert any(w.startswith("RECOVERED_FROM_CHECKPOINT") for w in manifest["warnings"])
    assert len(artifacts["baseline"]) + len(artifacts["candidates"]) == 2
    assert artifacts["claims"]  # recovered runs are analysed like ordinary runs
    assert not (path / CHECKPOINT_NAME).exists()
    before = (path / "manifest.json").read_text()
    assert recover_run(path) == path  # idempotent on a persisted run
    assert (path / "manifest.json").read_text() == before


def test_recover_drops_stale_checkpoint_beside_valid_manifest(tmp_path):
    path = run(_experiment(), tmp_path)
    before = (path / "manifest.json").read_text()
    (path / CHECKPOINT_NAME).write_text('{"kind": "header"}\n')
    assert recover_run(path) == path
    assert (path / "manifest.json").read_text() == before
    assert not (path / CHECKPOINT_NAME).exists()
    (path / "candidates.jsonl").write_text("tampered\n")
    (path / CHECKPOINT_NAME).write_text('{"kind": "header"}\n')
    with pytest.raises(ValueError, match="integrity"):
        recover_run(path)
    assert (path / CHECKPOINT_NAME).exists()  # nothing removed when integrity fails


def test_recover_keeps_provider_errors(tmp_path, monkeypatch):
    failure = ProviderError("upstream returned 503 service unavailable")
    path = _leave_checkpoint(tmp_path, monkeypatch, ScriptedProvider(2, failure))
    recover_run(path)
    manifest = load_run(path)["manifest"]
    assert [e["code"] for e in manifest["errors"]].count("PROVIDER_FAILURE") == 1
    assert manifest["call_count"] == 4


def test_recover_skips_truncated_final_line_but_rejects_corruption(tmp_path, monkeypatch):
    path = _leave_checkpoint(tmp_path, monkeypatch, MockProvider())
    ck = path / CHECKPOINT_NAME
    lines = ck.read_text().splitlines()
    ck.write_text("\n".join(lines) + '\n{"kind": "generation", "gro')
    recover_run(path)
    manifest = load_run(path)["manifest"]
    assert any(w.startswith("CHECKPOINT_TRUNCATED_LINE") for w in manifest["warnings"])
    assert manifest["call_count"] == 4

    other = tmp_path / "other"
    other.mkdir()
    path = _leave_checkpoint(other, monkeypatch, MockProvider())
    ck = path / CHECKPOINT_NAME
    lines = ck.read_text().splitlines()
    lines.insert(2, "not json")
    ck.write_text("\n".join(lines) + "\n")
    with pytest.raises(ValueError, match="corrupt checkpoint line 3"):
        recover_run(path)


def test_recover_rejects_foreign_or_unsafe_checkpoints(tmp_path, monkeypatch):
    path = _leave_checkpoint(tmp_path, monkeypatch, MockProvider())
    moved = tmp_path / "hd-20990101-000000-000000000000"
    moved.mkdir()
    (moved / CHECKPOINT_NAME).write_text((path / CHECKPOINT_NAME).read_text())
    with pytest.raises(ValueError, match="does not match this run"):
        recover_run(moved)

    linked = tmp_path / "linked"
    linked.mkdir()
    (linked / CHECKPOINT_NAME).symlink_to(path / CHECKPOINT_NAME)
    with pytest.raises(ValueError, match="invalid artifact path"):
        recover_run(linked)

    header = json.loads((path / CHECKPOINT_NAME).read_text().splitlines()[0])
    header["manifest"]["authority"] = "EXECUTE"
    rest = (path / CHECKPOINT_NAME).read_text().splitlines()[1:]
    (path / CHECKPOINT_NAME).write_text("\n".join([json.dumps(header), *rest]) + "\n")
    with pytest.raises(ValueError, match="authority"):
        recover_run(path)

    with pytest.raises(ValueError, match="no checkpoint"):
        recover_run(tmp_path / "empty-dir-that-is-missing")


def test_retention_disabled_runs_never_write_text_early(tmp_path, monkeypatch):
    calls: list[object] = []
    monkeypatch.setattr(engine, "_checkpoint", lambda target, entry: calls.append(target))
    provider = ScriptedProvider(fail_on=3, exc=KeyboardInterrupt())
    with pytest.raises(KeyboardInterrupt):
        run(_experiment(retain_text=False), tmp_path, provider_override=provider)
    path = _only_run(tmp_path)
    assert calls and all(target is None for target in calls)
    assert not (path / CHECKPOINT_NAME).exists()
    artifacts = load_run(path)
    assert {c["text"] for c in artifacts["candidates"]} == {"[NOT RETAINED]"}


@pytest.mark.skipif(os.name != "posix", reason="SIGKILL is POSIX-only")
def test_sigkilled_process_is_recoverable_via_cli(tmp_path):
    """A real hard kill (no Python cleanup) mid-run, then `howldream recover`."""
    script = tmp_path / "victim.py"
    script.write_text(
        textwrap.dedent(
            f"""
            import time
            from pathlib import Path
            from howldream.engine import run
            from howldream.providers import MockProvider
            from howldream.schema import Evidence, Experiment, Generation, ProviderConfig

            class Slow(MockProvider):
                calls = 0
                def generate(self, *a, **k):
                    self.calls += 1
                    if self.calls == 3:
                        time.sleep(60)
                    return super().generate(*a, **k)

            exp = Experiment(schema_version=1, name="kill", objective="detect hallucination",
                mode="dream", baseline=Generation(candidates=1, temperature=0.2),
                generation=Generation(candidates=3, temperature=1.1), max_calls=4,
                evidence=[Evidence(id="s1", text="ledger", facts={{}})],
                provider=ProviderConfig(kind="mock"))
            run(exp, Path({str(tmp_path / "runs")!r}), provider_override=Slow())
            """
        )
    )
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)}
    proc = subprocess.Popen([sys.executable, str(script)], env=env)
    try:
        deadline = time.monotonic() + 30
        checkpoint = None
        while time.monotonic() < deadline:
            found = list((tmp_path / "runs").glob(f"*/{CHECKPOINT_NAME}"))
            if found and len(found[0].read_text().splitlines()) >= 3:
                checkpoint = found[0]
                break
            time.sleep(0.05)
        assert checkpoint is not None, "victim never checkpointed two calls"
        proc.send_signal(signal.SIGKILL)
        proc.wait(timeout=10)
    finally:
        if proc.poll() is None:
            proc.kill()
    run_dir = checkpoint.parent
    assert not (run_dir / "manifest.json").exists()
    out = subprocess.run(
        [sys.executable, "-m", "howldream.cli", "recover", str(run_dir)],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert out.returncode == 1, out.stderr  # 1 = PARTIAL run, as for `howldream run`
    summary = json.loads(out.stdout)
    assert summary == {
        "run": str(run_dir),
        "status": "PARTIAL",
        "recovered_generations": 2,
        "call_count": 2,
    }
    assert load_run(run_dir)["manifest"]["stop_reason"] == "INTERRUPTED"


def test_progress_reports_each_call_outcome(tmp_path, capsys):
    """HDC-OBS-04: --progress named a call but never said whether it succeeded or failed."""
    failure = ProviderError("command timed out after 600s")
    run(_experiment(), tmp_path, provider_override=ScriptedProvider(2, failure), progress=True)
    err = capsys.readouterr().err.splitlines()
    assert err[0].startswith("[howldream] call 1/4 baseline[0]")
    assert err[1].startswith("[howldream] call 1 ok in ") and err[1].endswith("IDEA lines)")
    assert err[3] == "[howldream] call 2 failed: TIMEOUT (retryable=True)"
    assert sum(line.endswith("IDEA lines)") for line in err) == 3


def test_progress_is_silent_by_default(tmp_path, capsys):
    run(_experiment(), tmp_path)
    assert "[howldream]" not in capsys.readouterr().err


# --- Independent review findings (reviewer probes 1-4) ---------------------------------


def test_recovered_run_keeps_redaction_signal(tmp_path, monkeypatch):
    """Review 1: checkpoint text is scrubbed, so recovery must still mark replay unavailable."""

    class Leaky(MockProvider):
        def generate(self, *args, **kwargs):
            response = super().generate(*args, **kwargs)
            response.text += "\nASSUMPTION: key sk-ant-api03-" + "A" * 40
            return response

    in_process = tmp_path / "in_process"
    in_process.mkdir()
    manifest = load_run(run(_experiment(), in_process, provider_override=Leaky()))["manifest"]
    assert manifest["replay_available"] is False
    path = _leave_checkpoint(tmp_path / "killed", monkeypatch, Leaky())
    assert "sk-ant-api03" not in (path / CHECKPOINT_NAME).read_text()
    recover_run(path)
    manifest = load_run(path)["manifest"]
    assert manifest["replay_available"] is False
    assert REDACTION_WARNING in manifest["warnings"]


def test_failure_while_persisting_after_interrupt_keeps_interrupt_and_checkpoint(
    tmp_path, monkeypatch
):
    """Review 3: an error in finalize must not replace the interrupt or drop the calls."""

    def broken(*_args, **_kwargs):
        raise TypeError("analysis bug")

    monkeypatch.setattr(engine, "_finalize", broken)
    with pytest.raises(KeyboardInterrupt) as caught:
        run(_experiment(), tmp_path, provider_override=ScriptedProvider(3, KeyboardInterrupt()))
    assert isinstance(caught.value.__cause__, TypeError)
    path = _only_run(tmp_path)
    assert (path / CHECKPOINT_NAME).exists()
    assert not (path / "manifest.json").exists()
    monkeypatch.undo()
    recover_run(path)
    assert len(load_run(path)["candidates"]) == 1


def test_interrupt_note_names_persisted_run(tmp_path):
    with pytest.raises(KeyboardInterrupt) as caught:
        run(_experiment(), tmp_path, provider_override=ScriptedProvider(3, KeyboardInterrupt()))
    assert any(str(_only_run(tmp_path)) in note for note in caught.value.__notes__)


@pytest.mark.skipif(os.name != "posix", reason="flock is POSIX-only")
def test_recover_refuses_a_live_run(tmp_path):
    """Review 4: recovering while the run's process is alive would race its persist."""
    started, release = threading.Event(), threading.Event()

    class Blocking(MockProvider):
        calls = 0

        def generate(self, *args, **kwargs):
            self.calls += 1
            if self.calls == 2:
                started.set()
                release.wait(10)
            return super().generate(*args, **kwargs)

    worker = threading.Thread(
        target=run, args=(_experiment(), tmp_path), kwargs={"provider_override": Blocking()}
    )
    worker.start()
    try:
        assert started.wait(10)
        path = _only_run(tmp_path)
        with pytest.raises(ValueError, match="still in progress"):
            recover_run(path)
        assert not (path / "manifest.json").exists()
    finally:
        release.set()
        worker.join(10)
    assert load_run(path)["manifest"]["status"] == "COMPLETE"


class AlwaysPriorArt:
    def research(self, text, objective=""):
        # Title echoes the idea itself, as a real prior-art hit for the same concept would.
        return PriorArtMatch(
            title=extract_idea_line(text).replace("IDEA:", "").strip()[:40],
            source_ref="local",
            summary="known approach",
            matched_terms=["ledger"],
            confidence="MEDIUM",
        )


class DistinctBaseline(MockProvider):
    """Baseline text unrelated to the dream text, so only prior-art context can echo."""

    def generate(self, prompt, condition, index, temperature, seed):
        response = super().generate(prompt, condition, index, temperature, seed)
        if condition == "baseline":
            response.text = "IDEA: Review every answer manually with a printed checklist."
        return response


def test_recovery_rebuilds_prior_art_families(tmp_path, monkeypatch):
    """Review 5: run() adds PRIOR_ART labels during the loop; recovery must restore them."""
    exp = _experiment(
        generation=Generation(candidates=1, temperature=1.1),
        max_calls=3,
        evidence=[Evidence(id="s1", text="unrelated weather station record", facts={})],
    )
    in_process = tmp_path / "in_process"
    in_process.mkdir()
    expected = load_run(
        run(
            exp,
            in_process,
            provider_override=DistinctBaseline(),
            prior_art_researcher=AlwaysPriorArt(),
        )
    )

    class Died(BaseException):
        pass

    monkeypatch.setattr(engine, "persist", lambda *_a, **_k: (_ for _ in ()).throw(Died()))
    killed = tmp_path / "killed"
    killed.mkdir()
    exp = _experiment(
        generation=Generation(candidates=1, temperature=1.1),
        max_calls=3,
        evidence=[Evidence(id="s1", text="unrelated weather station record", facts={})],
    )
    with pytest.raises(Died):
        run(
            exp,
            killed,
            provider_override=DistinctBaseline(),
            prior_art_researcher=AlwaysPriorArt(),
        )
    monkeypatch.undo()
    path = _only_run(killed)
    recover_run(path)
    recovered = load_run(path)
    assert {c["status"] for c in recovered["candidates"]} == {"WHEEL_REINVENTED"}
    assert recovered["metrics"]["discovery"] == expected["metrics"]["discovery"]
    assert expected["metrics"]["discovery"]["context_echo_ratio"] > 0
    assert "DISCOVERY_ANCHORING_HIGH" in recovered["manifest"]["warnings"]


def test_recover_validates_untrusted_checkpoint_content(tmp_path, monkeypatch):
    """Review 6: never persist content load_run would reject, and never then drop the input."""
    path = _leave_checkpoint(tmp_path, monkeypatch, MockProvider())
    ck = path / CHECKPOINT_NAME
    original = ck.read_text()
    lines = original.splitlines()
    record = json.loads(lines[1])
    record["record"]["trust"] = "VERIFIED"
    ck.write_text("\n".join([lines[0], json.dumps(record), *lines[2:]]) + "\n")
    with pytest.raises(ValueError, match="trust"):
        recover_run(path)
    assert ck.exists() and not (path / "manifest.json").exists()

    header = json.loads(lines[0])
    header["manifest"]["approved"] = True
    header["manifest"]["execution_capability"] = "shell"
    ck.write_text("\n".join([json.dumps(header), *lines[1:]]) + "\n")
    recover_run(path)
    manifest = load_run(path)["manifest"]
    assert "approved" not in manifest and "execution_capability" not in manifest

    other = tmp_path / "other"
    other.mkdir()
    path = _leave_checkpoint(other, monkeypatch, MockProvider())
    lines = (path / CHECKPOINT_NAME).read_text().splitlines()
    header = json.loads(lines[0])
    header["manifest"]["run_id"] = "hd-someone-else"
    (path / CHECKPOINT_NAME).write_text("\n".join([json.dumps(header), *lines[1:]]) + "\n")
    with pytest.raises(ValueError, match="does not match"):
        recover_run(path)


def test_corrupt_complete_line_is_not_mistaken_for_truncation(tmp_path, monkeypatch):
    """Review 8: only an unterminated final line counts as truncation."""
    path = _leave_checkpoint(tmp_path, monkeypatch, MockProvider())
    lines = (path / CHECKPOINT_NAME).read_text().splitlines()
    lines[-2] = lines[-2][:20]
    (path / CHECKPOINT_NAME).write_text("\n".join(lines))  # no trailing newline
    with pytest.raises(ValueError, match=f"corrupt checkpoint line {len(lines) - 1}"):
        recover_run(path)


def test_recover_accepts_relative_dot_path(tmp_path, monkeypatch):
    """Review 10: `howldream recover .` from inside the run directory."""
    path = _leave_checkpoint(tmp_path, monkeypatch, MockProvider())
    monkeypatch.chdir(path)
    recover_run(Path("."))
    assert load_run(path)["manifest"]["status"] == "PARTIAL"


def test_manifest_write_is_atomic(tmp_path):
    """Review 9: a JSON artifact is replaced in one step and leaves no temporary file."""
    path = run(_experiment(), tmp_path)
    assert not [p for p in path.iterdir() if p.name.startswith(".")]
    assert "file_hashes" in json.loads((path / "manifest.json").read_text())


@pytest.mark.skipif(os.name != "posix", reason="POSIX signals")
@pytest.mark.parametrize("signame", ["SIGTERM", "SIGHUP"])
def test_cli_persists_partial_run_on_termination_signal(tmp_path, signame):
    """Review 2: Python dies silently on SIGTERM/SIGHUP unless the CLI converts them."""
    runs = tmp_path / "runs"
    script = tmp_path / "victim.py"
    script.write_text(
        textwrap.dedent(
            f"""
            import sys, time
            from howldream import cli
            from howldream.providers import MockProvider
            original = MockProvider.generate
            calls = []
            def slow(self, *a, **k):
                calls.append(1)
                if len(calls) == 3:
                    time.sleep(60)
                return original(self, *a, **k)
            MockProvider.generate = slow
            sys.argv = ["howldream", "dream",
                        {str(Path("examples/self_detection.yaml").resolve())!r},
                        "--output", {str(runs)!r}]
            raise SystemExit(cli.main())
            """
        )
    )
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)}
    proc = subprocess.Popen([sys.executable, str(script)], env=env, stderr=subprocess.PIPE)
    try:
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            found = list(runs.glob(f"*/{CHECKPOINT_NAME}"))
            if found and len(found[0].read_text().splitlines()) >= 3:
                break
            time.sleep(0.05)
        else:
            pytest.fail("victim never checkpointed two calls")
        proc.send_signal(getattr(signal, signame))
        proc.wait(timeout=20)
    finally:
        if proc.poll() is None:
            proc.kill()
    assert proc.returncode == 128 + getattr(signal, signame)
    run_dir = _only_run(runs)
    stderr = proc.stderr.read().decode() if proc.stderr else ""
    assert f"partial run persisted at {run_dir}" in stderr
    artifacts = load_run(run_dir)
    assert artifacts["manifest"]["stop_reason"] == "INTERRUPTED"
    assert {"code": "INTERRUPTED", "exception": "SystemExit"} in artifacts["manifest"]["errors"]
    assert len(artifacts["baseline"]) + len(artifacts["candidates"]) == 2
    assert not (run_dir / CHECKPOINT_NAME).exists()


class DistinctTitles:
    """Always matches, with a different title each time (reviewer re-check, finding 5)."""

    def __init__(self):
        self.n = 0

    def research(self, text, objective=""):
        self.n += 1
        return PriorArtMatch(
            title=f"T{self.n}", source_ref="r", summary="s", matched_terms=["x"], confidence="LOW"
        )


@pytest.mark.parametrize("max_calls", [3, 8])
def test_recovery_restores_exactly_the_families_run_added(tmp_path, monkeypatch, max_calls):
    """Retries that exhausted their budget add no label in run(); recovery must not either."""
    seen: dict[str, list[str]] = {}
    real = engine.analyze

    def spy(label):
        def wrapped(artifacts, experiment):
            seen[label] = list(experiment.explored_families)
            return real(artifacts, experiment)

        return wrapped

    def exp():
        return _experiment(
            generation=Generation(candidates=2, temperature=1.1), max_calls=max_calls
        )

    monkeypatch.setattr(engine, "analyze", spy("in_process"))
    (tmp_path / "a").mkdir()
    run(exp(), tmp_path / "a", prior_art_researcher=DistinctTitles())

    class Died(BaseException):
        pass

    monkeypatch.setattr(engine, "persist", lambda *_a, **_k: (_ for _ in ()).throw(Died()))
    (tmp_path / "b").mkdir()
    with pytest.raises(Died):
        run(exp(), tmp_path / "b", prior_art_researcher=DistinctTitles())
    monkeypatch.undo()
    monkeypatch.setattr(engine, "analyze", spy("recovered"))
    recover_run(_only_run(tmp_path / "b"))
    assert seen["recovered"] == seen["in_process"]
    assert seen["in_process"]  # the scenario really added labels


def test_recovery_keeps_incomplete_prior_art_research_and_its_warning(tmp_path, monkeypatch):
    """A research record is part of the checkpointed generation; recovery must not drop it."""
    from types import SimpleNamespace

    from howldream.prior_art import CommandPriorArt

    clock = SimpleNamespace(now=0.0)

    def fake_run(argv, capture_output, text, timeout, check):
        clock.now += min(8, timeout)
        if 8 > timeout:
            raise subprocess.TimeoutExpired(argv, timeout)
        return subprocess.CompletedProcess(argv, 0, stdout="{}", stderr="")

    monkeypatch.setattr("howldream.prior_art.time", SimpleNamespace(monotonic=lambda: clock.now))
    monkeypatch.setattr(
        "howldream.prior_art.subprocess",
        SimpleNamespace(run=fake_run, TimeoutExpired=subprocess.TimeoutExpired),
    )

    class FiveIdeas(MockProvider):
        def generate(self, prompt, condition, index, temperature, seed):
            response = super().generate(prompt, condition, index, temperature, seed)
            response.text = "\n".join(
                f"IDEA: {topic}"
                for topic in (
                    "bloom filter triage cache",
                    "gossip consensus ledger",
                    "lattice compaction scheduler",
                    "zero copy page mapper",
                    "vector clock arbiter",
                )
            )
            return response

    class Died(BaseException):
        pass

    monkeypatch.setattr(engine, "persist", lambda *_a, **_k: (_ for _ in ()).throw(Died()))
    with pytest.raises(Died):
        run(
            _experiment(generation=Generation(candidates=1, temperature=1.1), max_calls=2),
            tmp_path,
            provider_override=FiveIdeas(),
            prior_art_researcher=CommandPriorArt("search {query}", timeout_seconds=10),
            per_call_timeout_cap=20,
        )
    monkeypatch.undo()
    path = _only_run(tmp_path)
    recover_run(path)
    recovered = load_run(path)
    research = recovered["candidates"][0]["prior_art_research"]
    assert (research["complete"], research["queries_skipped"]) == (False, 2)
    assert [
        w
        for w in recovered["manifest"]["warnings"]
        if w.startswith("PRIOR_ART_RESEARCH_INCOMPLETE")
    ] == [
        (
            "PRIOR_ART_RESEARCH_INCOMPLETE: 1 candidate record(s) stopped at the research "
            "deadline; 2 queries skipped and 1 cut off; a no-match result there is inconclusive"
        )
    ]


@pytest.mark.parametrize(
    "research",
    [
        {"complete": False, "queries_skipped": "2", "queries_cut_by_deadline": None},
        {"complete": False, "queries_skipped": True, "queries_cut_by_deadline": [1]},
        {"complete": False},
    ],
)
def test_recovery_ignores_non_integer_research_counts(tmp_path, monkeypatch, research):
    path = _leave_checkpoint(tmp_path, monkeypatch, MockProvider())
    ck = path / CHECKPOINT_NAME
    lines = ck.read_text().splitlines()
    for number, raw in enumerate(lines):
        entry = json.loads(raw)
        if entry.get("kind") == "generation" and entry.get("group") == "candidates":
            entry["record"]["prior_art_research"] = research
            lines[number] = json.dumps(entry)
            break
    else:
        pytest.fail("no candidate record in the checkpoint")
    ck.write_text("\n".join(lines) + "\n")
    recover_run(path)
    artifacts = load_run(path)
    assert artifacts["candidates"][0]["prior_art_research"] == research
    warnings = [
        w
        for w in artifacts["manifest"]["warnings"]
        if w.startswith("PRIOR_ART_RESEARCH_INCOMPLETE")
    ]
    assert warnings and "0 queries skipped" in warnings[0]
