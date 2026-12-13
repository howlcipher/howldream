"""A timed-out helper is killed with everything it started, not only its direct child."""

import sys
import time

import pytest

from howldream.engine import run
from howldream.prior_art import CommandPriorArt
from howldream.structured import CommandValidator

HELPER = """\
import subprocess
import sys
import time

# A grandchild that would write the marker after the deadline, then a slow parent.
subprocess.Popen(
    [
        sys.executable,
        "-c",
        "import pathlib, sys, time; time.sleep(2); pathlib.Path(sys.argv[1]).write_text('x')",
        sys.argv[1],
    ]
)
time.sleep(30)
"""

posix_only = pytest.mark.skipif(sys.platform == "win32", reason="process groups are POSIX")


def _helper(tmp_path):
    script = tmp_path / "helper.py"
    script.write_text(HELPER)
    return script, tmp_path / "marker"


@posix_only
def test_a_timed_out_research_command_leaves_no_grandchild_running(tmp_path):
    script, marker = _helper(tmp_path)
    researcher = CommandPriorArt(f"{sys.executable} {script} {marker} {{query}}", timeout_seconds=1)
    started = time.monotonic()
    outcome = researcher.research_report("IDEA: bloom filter triage cache")
    assert time.monotonic() - started < 10
    assert outcome.match is None and outcome.queries_run == 1
    time.sleep(3.5)  # well past the moment the grandchild would have written the marker
    assert not marker.exists()


@posix_only
def test_a_timed_out_validator_leaves_no_grandchild_running(tmp_path):
    script, marker = _helper(tmp_path)
    validator = CommandValidator(f"{sys.executable} {script} {marker}", timeout=1)
    started = time.monotonic()
    verdict = validator({"title": "t"})
    assert time.monotonic() - started < 10
    assert verdict == {"valid": False, "errors": ["validator unavailable: TimeoutExpired"]}
    time.sleep(3.5)
    assert not marker.exists()


def test_group_killing_keeps_output_cap_and_environment_handling(tmp_path):
    code = (
        "import json, os, sys; item = json.load(sys.stdin); "
        "print(json.dumps({'valid': 'HOWLDREAM_SECRET' not in os.environ, 'errors': [item['x']]}))"
    )
    validator = CommandValidator(f'{sys.executable} -c "{code}"', timeout=10)
    import os

    os.environ["HOWLDREAM_SECRET"] = "s"
    try:
        assert validator({"x": "seen"}) == {"valid": True, "errors": ["seen"]}
    finally:
        del os.environ["HOWLDREAM_SECRET"]


def _manifest(tmp_path, **extra):
    from howldream.artifacts import load_run
    from howldream.schema import Evidence, Experiment, Generation, ProviderConfig

    experiment = Experiment(
        schema_version=1,
        name="n",
        objective="o",
        mode="dream",
        baseline=Generation(candidates=1, temperature=0.2),
        generation=Generation(candidates=1, temperature=1.0),
        max_calls=2,
        evidence=[Evidence(id="s", text="t", facts={})],
        provider=ProviderConfig(kind="mock"),
    )
    return load_run(run(experiment, tmp_path, per_call_timeout_cap=5, **extra))["manifest"]


def test_the_enforcement_label_is_chosen_by_platform_at_runtime(tmp_path, monkeypatch):
    from howldream import process

    def labels(sub):
        manifest = _manifest(
            tmp_path / sub,
            prior_art_researcher=CommandPriorArt("x {query}", timeout_seconds=10),
            structured_validator=CommandValidator("check", timeout=30),
        )
        prior = manifest["prior_art_command_timeout_seconds"]
        valid = manifest["structured_validator_timeout_seconds"]
        return prior["enforcement"], prior["research_deadline_enforcement"], valid["enforcement"]

    assert labels("native") == (process.enforcement_label(),) * 3
    monkeypatch.setattr(process, "GROUP_KILL", True)
    assert labels("groups") == ("hard_subprocess",) * 3
    monkeypatch.setattr(process, "GROUP_KILL", False)
    assert labels("other") == ("hard_subprocess_direct_child",) * 3


ESCAPEE = """\
import subprocess
import sys
import time

# A grandchild in its own process group (outside the group that will be killed) that keeps
# the inherited stdout open for 4 s.
subprocess.Popen([sys.executable, "-c", "import time; time.sleep(4)"], process_group=0)
time.sleep(30)
"""


@posix_only
def test_cleanup_after_a_timeout_is_bounded_even_if_a_descendant_escaped_the_group(tmp_path):
    from subprocess import TimeoutExpired

    from howldream.process import run_group

    script = tmp_path / "escapee.py"
    script.write_text(ESCAPEE)
    started = time.monotonic()
    with pytest.raises(TimeoutExpired):
        run_group([sys.executable, str(script)], timeout=0.4)
    # The escaped grandchild holds stdout for 4 s; cleanup must not wait for it.
    assert time.monotonic() - started < 3


@posix_only
def test_a_killed_leader_that_never_reaps_cannot_block_the_call_forever(monkeypatch):
    """If the leader cannot be reaped (stuck in uninterruptible I/O) run_group still returns."""
    import subprocess

    from howldream.process import run_group

    real_wait = subprocess.Popen.wait

    def stuck_wait(self, timeout=None):
        if timeout is None:
            time.sleep(8)  # an unbounded wait would hang here
            return real_wait(self)
        raise subprocess.TimeoutExpired(self.args, timeout)

    monkeypatch.setattr(subprocess.Popen, "wait", stuck_wait)
    started = time.monotonic()
    with pytest.raises(subprocess.TimeoutExpired):
        run_group([sys.executable, "-c", "import time; time.sleep(30)"], timeout=0.4)
    assert time.monotonic() - started < 5


EXITING_PARENT = """\
import subprocess
import sys

# A worker in the same group that keeps stdout open and writes the marker after the interrupt,
# while the leader itself exits at once.
subprocess.Popen(
    [
        sys.executable,
        "-c",
        "import pathlib, sys, time; time.sleep(2); pathlib.Path(sys.argv[1]).write_text('x')",
        sys.argv[1],
    ]
)
"""


@posix_only
def test_an_interrupt_after_the_leader_was_reaped_still_kills_its_workers(tmp_path, monkeypatch):
    import subprocess

    from howldream.process import run_group

    script = tmp_path / "parent.py"
    script.write_text(EXITING_PARENT)
    marker = tmp_path / "marker"
    real_communicate = subprocess.Popen.communicate
    calls = []

    def interrupted(self, input=None, timeout=None):
        if not calls:
            calls.append(1)
            self.wait()  # the leader is reaped; its worker still runs in the group
            raise KeyboardInterrupt
        return real_communicate(self, input, timeout)

    monkeypatch.setattr(subprocess.Popen, "communicate", interrupted)
    with pytest.raises(KeyboardInterrupt):
        run_group([sys.executable, str(script), str(marker)], timeout=10)
    time.sleep(3.5)  # well past the moment the worker would have written the marker
    assert not marker.exists()
