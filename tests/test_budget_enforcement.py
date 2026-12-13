"""The manifest states how each budget is actually enforced, never overstated."""

import functools
import io
import json
import subprocess
import sys
import time

import pytest
from howl_provider_core import CommandConfig

from howldream.artifacts import load_run
from howldream.contracts import ExplorationRequest
from howldream.engine import budget_enforcement, explore, replay, resume_run, run
from howldream.prior_art import CommandPriorArt, MockPriorArt, WebSearchPriorArt
from howldream.process import enforcement_label
from howldream.providers import HTTPProvider, MockProvider, RemoteCommandProvider
from howldream.schema import Evidence, Experiment, Generation, ProviderConfig
from howldream.structured import CommandValidator


def _experiment(**extra):
    values = {
        "schema_version": 1,
        "name": "budget",
        "objective": "o",
        "mode": "dream",
        "baseline": Generation(candidates=1, temperature=0.2),
        "generation": Generation(candidates=1, temperature=1.0),
        "max_calls": 2,
        "evidence": [Evidence(id="s", text="t", facts={})],
        "provider": ProviderConfig(kind="mock"),
    }
    values.update(extra)
    return Experiment(**values)


def _command_provider(timeout=450, script="print(1)", **extra):
    return RemoteCommandProvider(
        CommandConfig((sys.executable, "-c", script), True, timeout_seconds=timeout, **extra)
    )


IDEA_SCRIPT = "import json; print(json.dumps({'text': 'IDEA: X'}))"


def _explore_budget(**extra):
    return {
        "max_candidates": 1,
        "max_calls": 2,
        "local_only": False,
        "provider_allowlist": ["mock", "command"],
        **extra,
    }


def test_command_runs_record_the_profile_timeout_actually_in_effect():
    """A plain run with no exploration budget enforces and discloses the profile as is."""
    experiment = _experiment(
        provider=ProviderConfig(kind="command", allow_remote=True, timeout_seconds=120)
    )
    report = budget_enforcement(experiment, _command_provider(450))
    assert report["per_call_timeout_seconds"] == {
        "limit": 450,
        "enforcement": "hard_provider",
        "set_by": "operator_command_profile",
        "profile_seconds": 450,
        "budget_seconds": None,
        "within_budget": None,
    }
    assert report["max_tokens"]["enforcement"] == "advisory_not_sent"
    whole = report["whole_run_deadline"]
    assert (whole["limit"], whole["enforcement"]) == (None, "none")
    assert "no whole-run deadline" in whole["note"]


def test_a_lower_budget_is_the_disclosed_limit_and_names_its_source():
    experiment = _experiment(provider=ProviderConfig(kind="command", allow_remote=True))
    provider = _command_provider(450).capped(120)
    entry = budget_enforcement(experiment, provider, 120)["per_call_timeout_seconds"]
    assert entry == {
        "limit": 120,
        "enforcement": "hard_provider",
        "set_by": "exploration_budget",
        "profile_seconds": 450,
        "budget_seconds": 120,
        "within_budget": True,
    }


def test_a_profile_below_the_budget_stays_the_limit():
    experiment = _experiment(provider=ProviderConfig(kind="command", allow_remote=True))
    provider = _command_provider(30).capped(120)
    entry = budget_enforcement(experiment, provider, 120)["per_call_timeout_seconds"]
    assert entry["limit"] == 30
    assert entry["set_by"] == "operator_command_profile"
    assert (entry["profile_seconds"], entry["budget_seconds"]) == (30, 120)
    assert entry["within_budget"] is True


def test_capped_returns_self_when_nothing_changes_and_never_raises_the_profile():
    provider = _command_provider(300)
    assert provider.capped(None) is provider
    assert provider.capped(300) is provider
    assert provider.capped(600) is provider
    short = provider.capped(60)
    assert short is not provider
    assert short.adapter.config.timeout_seconds == 60
    # A cap only ever lowers what is in effect: capping a capped copy never loosens it.
    assert short.capped(600) is short
    assert short.capped(30).adapter.config.timeout_seconds == 30
    # The original operator profile stays on every clone, for disclosure.
    assert short.profile_timeout_seconds == 300
    assert short.capped(30).profile_timeout_seconds == 300


def test_capped_leaves_the_callers_provider_and_every_other_field_untouched():
    provider = _command_provider(
        300, model="m", adapter="generic-json", env_allowlist=("FOO",), max_output_bytes=1000
    )
    short = provider.capped(60)
    assert provider.adapter.config.timeout_seconds == 300
    assert short.capabilities == provider.capabilities
    assert short.capabilities is not provider.capabilities
    before, after = provider.adapter.config, short.adapter.config
    for field in ("argv", "remote", "env_allowlist", "max_output_bytes", "model", "adapter"):
        assert getattr(after, field) == getattr(before, field)
    assert short.adapter.policy is provider.adapter.policy


def test_explore_caps_a_long_profile_at_the_budget_and_leaves_the_provider_alone(tmp_path):
    provider = _command_provider(450, IDEA_SCRIPT, adapter="generic-json")
    run_dir, _ = explore(
        ExplorationRequest(request_id="cap", objective="o", budget=_explore_budget()),
        tmp_path / "runs",
        provider_override=provider,
    )
    entry = load_run(run_dir)["manifest"]["budget_enforcement"]["per_call_timeout_seconds"]
    assert entry["limit"] == 120  # the default exploration budget
    assert entry["set_by"] == "exploration_budget"
    assert (entry["profile_seconds"], entry["budget_seconds"]) == (450, 120)
    assert provider.adapter.config.timeout_seconds == 450


def test_one_provider_reused_across_budgets_is_capped_per_run(tmp_path):
    provider = _command_provider(300, IDEA_SCRIPT, adapter="generic-json")
    limits = []
    for name, seconds in (("short", 60), ("long", 600)):
        run_dir, _ = explore(
            ExplorationRequest(
                request_id=name, objective="o", budget=_explore_budget(max_duration_seconds=seconds)
            ),
            tmp_path / name,
            provider_override=provider,
        )
        manifest = load_run(run_dir)["manifest"]
        limits.append(manifest["budget_enforcement"]["per_call_timeout_seconds"]["limit"])
    assert limits == [60, 300]
    assert provider.adapter.config.timeout_seconds == 300


def test_run_with_an_override_applies_the_cap_it_is_given(tmp_path):
    provider = _command_provider(450, IDEA_SCRIPT, adapter="generic-json")
    experiment = _experiment(provider=ProviderConfig(kind="command", allow_remote=True))
    path = run(experiment, tmp_path / "r", provider_override=provider, per_call_timeout_cap=30)
    entry = load_run(path)["manifest"]["budget_enforcement"]["per_call_timeout_seconds"]
    assert entry["limit"] == 30
    assert entry["budget_seconds"] == 30
    uncapped = run(experiment, tmp_path / "u", provider_override=provider)
    entry = load_run(uncapped)["manifest"]["budget_enforcement"]["per_call_timeout_seconds"]
    assert (entry["limit"], entry["budget_seconds"]) == (450, None)


def test_the_cap_is_actually_enforced_on_a_slow_command(tmp_path):
    """Disclosure must equal enforcement: a 5 s command under a 1 s budget times out."""
    provider = _command_provider(
        450, "import time; time.sleep(5); print('{}')", adapter="generic-json"
    )
    started = time.monotonic()
    run_dir, _ = explore(
        ExplorationRequest(
            request_id="slow", objective="o", budget=_explore_budget(max_duration_seconds=1)
        ),
        tmp_path / "runs",
        provider_override=provider,
    )
    elapsed = time.monotonic() - started
    manifest = load_run(run_dir)["manifest"]
    assert manifest["status"] == "PARTIAL"
    assert manifest["errors"]
    assert {e["failure"]["category"] for e in manifest["errors"]} == {"TIMEOUT"}
    assert manifest["budget_enforcement"]["per_call_timeout_seconds"]["limit"] == 1
    # Two calls at 1 s each; uncapped they would take 10 s.
    assert elapsed < 4.5


def test_http_runs_send_max_tokens_and_mock_runs_have_no_timeout():
    http = _experiment(
        provider=ProviderConfig(kind="openai_compatible", base_url="https://x", allow_remote=True)
    )
    assert budget_enforcement(http, None)["max_tokens"]["enforcement"] == "provider_supported"
    mock = budget_enforcement(_experiment(), MockProvider())
    assert mock["per_call_timeout_seconds"]["enforcement"] == "not_applicable"


def test_manifest_carries_budget_enforcement(tmp_path):
    manifest = load_run(run(_experiment(), tmp_path / "runs"))["manifest"]
    assert manifest["budget_enforcement"]["max_calls"] == {"limit": 2, "enforcement": "hard_dream"}


def test_a_command_override_without_config_is_still_reported_as_enforced():
    provider = RemoteCommandProvider(
        CommandConfig((sys.executable, "-c", "print(1)"), True, timeout_seconds=450)
    )
    report = budget_enforcement(_experiment(), provider)  # kind is still "mock"
    assert report["per_call_timeout_seconds"]["enforcement"] == "hard_provider"


HTTP_NOTE_WORDS = ("socket", "not a hard")


def test_http_entry_is_labelled_per_socket_operation_not_hard(tmp_path):
    http = _experiment(
        provider=ProviderConfig(
            kind="openai_compatible", base_url="https://x", allow_remote=True, timeout_seconds=77
        )
    )
    entry = budget_enforcement(http, None)["per_call_timeout_seconds"]
    note = entry.pop("note")
    assert entry == {
        "limit": 77,
        "enforcement": "per_socket_operation",
        "set_by": "experiment_provider_config",
        "within_budget": None,
    }
    assert all(word in note for word in HTTP_NOTE_WORDS)
    # With no provider object nothing is capped: report the configured value, not a guess.
    over = budget_enforcement(http, None, 30)["per_call_timeout_seconds"]
    assert (over["limit"], over["budget_seconds"], over["within_budget"]) == (77, 30, False)


def test_http_is_classified_by_the_provider_actually_used(monkeypatch):
    provider = _http_provider(monkeypatch, 40, [])
    # The experiment still says mock; the concrete provider decides the label and limit.
    entry = budget_enforcement(_experiment(), provider)["per_call_timeout_seconds"]
    assert (entry["limit"], entry["enforcement"]) == (40, "per_socket_operation")
    # A mock provider under an HTTP-kind experiment is still not an HTTP limit.
    http = _experiment(
        provider=ProviderConfig(kind="openai_compatible", base_url="https://x", allow_remote=True)
    )
    entry = budget_enforcement(http, MockProvider())["per_call_timeout_seconds"]
    assert entry["enforcement"] == "not_applicable"


def test_mock_entry_discloses_no_limit_above_the_budget(tmp_path):
    mock = {
        "limit": 120,
        "enforcement": "not_applicable",
        "set_by": "experiment_provider_config",
        "within_budget": None,
    }
    assert budget_enforcement(_experiment(), MockProvider())["per_call_timeout_seconds"] == mock
    assert budget_enforcement(_experiment(), MockProvider(), 30)["per_call_timeout_seconds"] == {
        **mock,
        "limit": 30,
        "set_by": "exploration_budget",
        "configured_seconds": 120,
        "budget_seconds": 30,
        "within_budget": True,
    }
    # A budget at or above the configured value changes nothing about who set it.
    above = budget_enforcement(_experiment(), MockProvider(), 600)["per_call_timeout_seconds"]
    assert (above["limit"], above["set_by"], "configured_seconds" in above) == (
        120,
        "experiment_provider_config",
        False,
    )
    # Direct run: experiment timeout 120, budget 30.
    path = run(_experiment(), tmp_path / "m", per_call_timeout_cap=30)
    assert (_per_call(path)["limit"], _per_call(path)["budget_seconds"]) == (30, 30)
    assert (_per_call(path)["set_by"], _per_call(path)["configured_seconds"]) == (
        "exploration_budget",
        120,
    )
    # A budget above the experiment timeout leaves the configured value.
    path = run(_experiment(), tmp_path / "n", per_call_timeout_cap=600)
    assert (_per_call(path)["limit"], _per_call(path)["budget_seconds"]) == (120, 600)
    # Replay and resume of the recorded budget keep the disclosure inside it.
    child = replay(path, tmp_path / "r")
    assert _per_call(child)["limit"] == 120
    parent = run(_experiment(max_calls=1), tmp_path / "p", per_call_timeout_cap=30)
    assert load_run(parent)["manifest"]["status"] == "PARTIAL"
    assert _per_call(parent)["limit"] == 30
    assert _per_call(replay(parent, tmp_path / "q"))["limit"] == 30
    assert _per_call(resume_run(parent, tmp_path / "s", max_calls=2))["limit"] == 30


def test_a_mock_explore_discloses_its_budget_when_below_the_experiment_timeout(tmp_path):
    run_dir, _ = explore(
        ExplorationRequest(
            request_id="mock-budget", objective="o", budget={"max_duration_seconds": 30}
        ),
        tmp_path / "e",
    )
    entry = _per_call(run_dir)
    assert (entry["limit"], entry["enforcement"], entry["budget_seconds"]) == (
        30,
        "not_applicable",
        30,
    )


PRIOR_ART_SLEEPER = f'{sys.executable} -c "import time; time.sleep(5)" {{query}}'


def _manifest(tmp_path, name="m", **kwargs):
    return load_run(run(_experiment(), tmp_path / name, **kwargs))["manifest"]


def test_prior_art_command_limit_is_capped_disclosed_and_per_query(tmp_path):
    manifest = _manifest(
        tmp_path,
        prior_art_researcher=CommandPriorArt(PRIOR_ART_SLEEPER, timeout_seconds=10),
        per_call_timeout_cap=1,
    )
    entry = manifest["prior_art_command_timeout_seconds"]
    assert {k: entry[k] for k in entry if k != "note"} == {
        "limit": 1,
        "enforcement": enforcement_label(),
        "set_by": "exploration_budget",
        "configured_seconds": 10,
        "budget_seconds": 1,
        "research_deadline_seconds": 1,
        "research_deadline_enforcement": enforcement_label(),
        "max_queries_per_research_call": 25,
    }
    assert "per query" in entry["note"]
    assert "25" in entry["note"]


def test_prior_art_command_cap_is_applied_to_the_researcher_run_uses(tmp_path):
    researcher = CommandPriorArt(PRIOR_ART_SLEEPER, timeout_seconds=10)
    started = time.monotonic()
    manifest = _manifest(tmp_path, prior_art_researcher=researcher, per_call_timeout_cap=1)
    assert manifest["status"] == "COMPLETE"
    # The one research call would sleep 5 s uncapped (10 s allowed); capped it stops at 1 s.
    assert time.monotonic() - started < 3
    assert researcher.timeout_seconds == 10  # the caller's object is untouched


def test_prior_art_and_validator_without_a_cap_keep_their_configured_limits(tmp_path):
    from howldream.structured import CommandValidator

    manifest = _manifest(
        tmp_path,
        prior_art_researcher=CommandPriorArt("x {query}", timeout_seconds=10),
        structured_validator=CommandValidator("check", timeout=30),
    )
    prior = manifest["prior_art_command_timeout_seconds"]
    assert (prior["limit"], prior["set_by"], prior["budget_seconds"]) == (
        10,
        "prior_art_command_config",
        None,
    )
    valid = manifest["structured_validator_timeout_seconds"]
    assert {k: valid[k] for k in valid if k != "note"} == {
        "limit": 30,
        "enforcement": enforcement_label(),
        "set_by": "validator_command_config",
        "configured_seconds": 30,
        "budget_seconds": None,
    }


def test_validator_limit_is_capped_and_disclosed(tmp_path):
    from howldream.structured import CommandValidator

    manifest = _manifest(
        tmp_path, structured_validator=CommandValidator("check", timeout=30), per_call_timeout_cap=5
    )
    valid = manifest["structured_validator_timeout_seconds"]
    assert (valid["limit"], valid["set_by"]) == (5, "exploration_budget")
    assert (valid["configured_seconds"], valid["budget_seconds"]) == (30, 5)


def test_absent_and_api_supplied_helpers_are_never_given_a_made_up_limit(tmp_path):
    none = _manifest(tmp_path, "none", per_call_timeout_cap=7)
    for key in ("prior_art_command_timeout_seconds", "structured_validator_timeout_seconds"):
        assert none[key]["enforcement"] == "not_configured"
        assert none[key]["limit"] is None
        assert none[key]["budget_seconds"] == 7

    def python_validator(item):
        return {"valid": True, "errors": []}

    unknown = _manifest(
        tmp_path,
        "unknown",
        prior_art_researcher=MockPriorArt(),
        structured_validator=python_validator,
        per_call_timeout_cap=7,
    )
    for key in ("prior_art_command_timeout_seconds", "structured_validator_timeout_seconds"):
        assert unknown[key]["enforcement"] == "unknown_api_supplied"
        assert unknown[key]["limit"] is None


def _cli_explore(tmp_path, *flags, profile_seconds=300):
    cfg = tmp_path / "cfg.json"
    cfg.write_text(
        json.dumps(
            {
                "argv": [sys.executable, "-c", IDEA_SCRIPT],
                "remote": True,
                "adapter": "generic-json",
                "timeout_seconds": profile_seconds,
            }
        )
    )
    request = tmp_path / "request.json"
    request.write_text(
        ExplorationRequest(
            request_id="cli", objective="o", budget=_explore_budget()
        ).model_dump_json()
    )
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "howldream.cli",
            "explore",
            str(request),
            "--command-config",
            str(cfg),
            "--allow-remote",
            "--output",
            str(tmp_path / "runs"),
            *flags,
        ],
        capture_output=True,
        text=True,
        check=False,
    )


def _cli_limit(tmp_path, done):
    run_dir = tmp_path / "runs" / json.loads(done.stdout)["exploration_id"]
    return load_run(run_dir)["manifest"]["budget_enforcement"]["per_call_timeout_seconds"]


def test_explore_cli_has_no_flag_effect_by_default_and_the_budget_caps_the_profile(tmp_path):
    done = _cli_explore(tmp_path)
    assert done.returncode == 0, done.stderr
    entry = _cli_limit(tmp_path, done)
    assert (entry["limit"], entry["set_by"]) == (120, "exploration_budget")


def test_explore_cli_max_duration_seconds_raises_the_budget_up_to_the_profile(tmp_path):
    done = _cli_explore(tmp_path, "--max-duration-seconds", "200")
    assert done.returncode == 0, done.stderr
    entry = _cli_limit(tmp_path, done)
    assert (entry["limit"], entry["budget_seconds"]) == (200, 200)
    assert entry["profile_seconds"] == 300


def test_explore_cli_max_duration_seconds_cannot_exceed_the_profile(tmp_path):
    done = _cli_explore(tmp_path, "--max-duration-seconds", "500")
    assert done.returncode == 0, done.stderr
    entry = _cli_limit(tmp_path, done)
    assert (entry["limit"], entry["set_by"]) == (300, "operator_command_profile")


@pytest.mark.parametrize("value", ["0", "-1", "601", "9999"])
def test_explore_cli_rejects_a_duration_outside_the_budget_range(tmp_path, value):
    done = _cli_explore(tmp_path, "--max-duration-seconds", value)
    assert done.returncode == 2
    assert "max_duration_seconds" in done.stderr
    assert not (tmp_path / "runs").exists()


def test_explore_cli_rejects_a_non_integer_duration(tmp_path):
    done = _cli_explore(tmp_path, "--max-duration-seconds", "soon")
    assert done.returncode == 2
    assert "max-duration-seconds" in done.stderr


# -- the budget is recorded for every provider kind, so it survives a provider change ------
def _partial_mock_explore(tmp_path, budget_seconds, name="src"):
    run_dir, _ = explore(
        ExplorationRequest(
            request_id=name,
            objective="o",
            budget={"max_candidates": 3, "max_calls": 2, "max_duration_seconds": budget_seconds},
        ),
        tmp_path / name,
    )
    assert load_run(run_dir)["manifest"]["status"] == "PARTIAL"
    return run_dir


def _per_call(path):
    return load_run(path)["manifest"]["budget_enforcement"]["per_call_timeout_seconds"]


def test_a_mock_exploration_records_its_budget_and_a_command_replay_inherits_it(tmp_path):
    parent = _partial_mock_explore(tmp_path, 60)
    assert _per_call(parent)["budget_seconds"] == 60
    child = replay(
        parent,
        tmp_path / "out",
        allow_remote=True,
        provider_override=_command_provider(300, IDEA_SCRIPT, adapter="generic-json"),
    )
    entry = _per_call(child)
    assert (entry["limit"], entry["set_by"], entry["profile_seconds"]) == (
        60,
        "exploration_budget",
        300,
    )


def test_a_command_resume_of_a_mock_exploration_inherits_its_budget(tmp_path):
    parent = _partial_mock_explore(tmp_path, 60)
    child = resume_run(
        parent,
        tmp_path / "out",
        provider_override=_command_provider(300, IDEA_SCRIPT, adapter="generic-json"),
        allow_remote=True,
        max_calls=2,
    )
    assert _per_call(child)["limit"] == 60


def test_the_budget_survives_a_command_mock_command_chain(tmp_path):
    provider = _command_provider(300, IDEA_SCRIPT, adapter="generic-json")
    first, _ = explore(
        ExplorationRequest(
            request_id="chain",
            objective="o",
            budget=_explore_budget(max_duration_seconds=60),
        ),
        tmp_path / "a",
        provider_override=provider,
    )
    assert _per_call(first)["limit"] == 60
    via_mock = replay(first, tmp_path / "b", allow_remote=True, provider_override=MockProvider())
    assert _per_call(via_mock)["budget_seconds"] == 60
    last = replay(via_mock, tmp_path / "c", allow_remote=True, provider_override=provider)
    assert _per_call(last)["limit"] == 60


def test_replay_of_a_mock_exploration_enforces_the_recorded_cap_on_a_slow_command(tmp_path):
    parent = _partial_mock_explore(tmp_path, 1)
    slow = _command_provider(450, "import time; time.sleep(5); print('{}')", adapter="generic-json")
    started = time.monotonic()
    child = replay(parent, tmp_path / "out", allow_remote=True, provider_override=slow)
    elapsed = time.monotonic() - started
    manifest = load_run(child)["manifest"]
    failures = [e["failure"]["category"] for e in manifest["errors"] if "failure" in e]
    assert set(failures) == {"TIMEOUT"}
    assert elapsed < 6  # the experiment has several calls; uncapped each would take 5 s


def test_resume_of_a_mock_exploration_enforces_the_recorded_cap_on_a_slow_command(tmp_path):
    parent = _partial_mock_explore(tmp_path, 1)
    slow = _command_provider(450, "import time; time.sleep(5); print('{}')", adapter="generic-json")
    started = time.monotonic()
    child = resume_run(
        parent, tmp_path / "out", provider_override=slow, allow_remote=True, max_calls=2
    )
    elapsed = time.monotonic() - started
    manifest = load_run(child)["manifest"]
    failures = [e["failure"]["category"] for e in manifest["errors"] if "failure" in e]
    assert set(failures) == {"TIMEOUT"}
    assert elapsed < 4.5  # two calls at 1 s; uncapped they would take 10 s


# -- built-in web search prior art ---------------------------------------------------------
def test_web_search_prior_art_is_capped_and_honestly_labelled(tmp_path, monkeypatch):
    seen = []

    def fake_urlopen(request, timeout=None):
        seen.append(timeout)
        raise OSError("no network in tests")

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    researcher = WebSearchPriorArt("https://search.example/api", timeout_seconds=5)
    manifest = _manifest(tmp_path, prior_art_researcher=researcher, per_call_timeout_cap=1)
    # min(limit, time left in the research call): never above 1, always positive
    assert seen and 0.5 < seen[0] <= 1 and all(0 < t <= 1 for t in seen)
    entry = manifest["prior_art_command_timeout_seconds"]
    assert (entry["limit"], entry["enforcement"], entry["set_by"]) == (
        1,
        "per_socket_operation",
        "exploration_budget",
    )
    assert (entry["configured_seconds"], entry["budget_seconds"]) == (5, 1)
    assert "socket" in entry["note"] and "per query" in entry["note"]
    assert researcher.timeout_seconds == 5


def test_web_search_prior_art_without_a_cap_keeps_its_timeout(tmp_path, monkeypatch):
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **k: (_ for _ in ()).throw(OSError()))
    manifest = _manifest(
        tmp_path, prior_art_researcher=WebSearchPriorArt("https://s.example/api", 5)
    )
    entry = manifest["prior_art_command_timeout_seconds"]
    assert (entry["limit"], entry["set_by"], entry["budget_seconds"]) == (
        5,
        "prior_art_command_config",
        None,
    )


# -- HTTP providers supplied through the Python API ---------------------------------------
def _http_provider(monkeypatch, timeout, seen):
    monkeypatch.setenv("HOWLDREAM_API_KEY", "fixture-secret")
    provider = HTTPProvider(
        ProviderConfig(
            kind="openai_compatible",
            base_url="https://provider.example/v1",
            allow_remote=True,
            timeout_seconds=timeout,
        )
    )

    def respond(request, timeout=None):
        seen.append(timeout)
        body = {"choices": [{"message": {"content": "IDEA: a proposal"}}]}
        return io.BytesIO(json.dumps(body).encode())

    provider.opener.open = respond
    return provider


def _http_explore(tmp_path, provider, budget_seconds, name):
    run_dir, _ = explore(
        ExplorationRequest(
            request_id=name,
            objective="o",
            budget={
                "max_candidates": 1,
                "max_calls": 2,
                "max_duration_seconds": budget_seconds,
                "local_only": False,
                "provider_allowlist": ["mock", "openai_compatible"],
            },
        ),
        tmp_path / name,
        provider_override=provider,
    )
    return run_dir


def test_an_http_provider_override_is_enforced_at_the_budget_it_is_disclosed_at(
    tmp_path, monkeypatch
):
    seen: list = []
    provider = _http_provider(monkeypatch, 300, seen)
    run_dir = _http_explore(tmp_path, provider, 60, "http-long")
    assert set(seen) == {60}
    assert _per_call(run_dir)["limit"] == 60
    assert provider.config.timeout_seconds == 300  # the caller's provider is untouched


def test_an_http_provider_with_a_lower_own_timeout_is_disclosed_at_what_it_enforces(
    tmp_path, monkeypatch
):
    seen: list = []
    provider = _http_provider(monkeypatch, 30, seen)
    run_dir = _http_explore(tmp_path, provider, 120, "http-short")
    assert set(seen) == {30}
    assert _per_call(run_dir)["limit"] == 30


# -- engine paths, not only manifest values -------------------------------------------------
class _Scripted:
    def __init__(self, text):
        from howldream.providers import CAPABILITIES

        self.text = text
        self.capabilities = dict(CAPABILITIES)

    def generate(self, prompt, condition, index, temperature, seed):
        from howldream.providers import Response

        return Response(
            text=self.text, model="fake", execution={"inference_occurred": True, "mocked": False}
        )


def test_a_slow_structured_validator_is_cut_off_by_the_budget_inside_explore(tmp_path):
    item = {"title": "t"}
    text = "IDEA: something\n```json\n" + json.dumps([item]) + "\n```"
    validator = CommandValidator(f'{sys.executable} -c "import time; time.sleep(3)"', timeout=30)
    started = time.monotonic()
    run_dir, _ = explore(
        ExplorationRequest(
            request_id="validator-cap",
            objective="o",
            budget={"max_candidates": 1, "max_calls": 2, "max_duration_seconds": 1},
            output_schema={
                "type": "object",
                "required": ["title"],
                "properties": {"title": {"type": "string"}},
            },
            structured_repairs=0,
        ),
        tmp_path / "runs",
        provider_override=_Scripted(text),
        structured_validator=validator,
    )
    elapsed = time.monotonic() - started
    artifacts = load_run(run_dir)
    verdicts = [
        entry["domain_validation"]
        for group in ("baseline", "candidates")
        for record in artifacts[group]
        for entry in (record.get("structured") or {}).get("items", [])
    ]
    assert verdicts
    assert all(
        v == {"valid": False, "errors": ["validator unavailable: TimeoutExpired"]} for v in verdicts
    )
    manifest = artifacts["manifest"]
    assert manifest["structured_validator_timeout_seconds"]["limit"] == 1
    assert elapsed < 2 * len(verdicts) + 2  # uncapped each verdict would take 3 s


# -- argument validation and truthful labels ------------------------------------------------
def _cappables():
    return [
        _command_provider(30),
        CommandPriorArt("x {query}", timeout_seconds=10),
        WebSearchPriorArt("https://s.example/api", 5),
        CommandValidator("check", timeout=30),
    ]


@pytest.mark.parametrize("bad", [0, -1, -0.5, True, False, float("nan"), "5"])
def test_capped_rejects_non_positive_boolean_and_non_numeric_seconds(bad, monkeypatch):
    for target in _cappables():
        with pytest.raises(ValueError, match="cap"):
            target.capped(bad)
    with pytest.raises(ValueError, match="cap"):
        _http_provider(monkeypatch, 60, []).capped(bad)


def test_capped_http_provider_returns_self_or_a_lower_copy(monkeypatch):
    provider = _http_provider(monkeypatch, 60, [])
    assert provider.capped(None) is provider
    assert provider.capped(60) is provider
    assert provider.capped(600) is provider
    short = provider.capped(10)
    assert short.config.timeout_seconds == 10
    assert provider.config.timeout_seconds == 60
    assert short.capabilities == provider.capabilities
    assert short.base == provider.base


def test_a_provider_the_caller_already_capped_is_not_called_the_operator_profile():
    experiment = _experiment(provider=ProviderConfig(kind="command", allow_remote=True))
    provider = _command_provider(450).capped(60)
    entry = budget_enforcement(experiment, provider)["per_call_timeout_seconds"]
    assert (entry["limit"], entry["profile_seconds"]) == (60, 450)
    assert entry["set_by"] == "caller_capped_provider"
    assert entry["budget_seconds"] is None
    # With a budget that is the one in effect, the budget is named.
    entry = budget_enforcement(experiment, provider, 60)["per_call_timeout_seconds"]
    assert entry["set_by"] == "exploration_budget"


# -- invariant: the disclosed per-call timeout never exceeds the budget --------------------
BUDGETS = (1, 30, 120, 600)


def _assert_within(path, budget):
    entry = _per_call(path)
    assert entry["budget_seconds"] == budget, entry
    assert entry["limit"] <= budget, entry
    assert entry["within_budget"] is True, entry


def _kind_setup(kind, monkeypatch, configured):
    """(ProviderConfig for the experiment, provider override or None) for one kind."""
    if kind == "mock":
        return ProviderConfig(kind="mock", timeout_seconds=configured), None
    if kind == "http":
        provider = _http_provider(monkeypatch, configured, [])
        return provider.config.model_copy(), provider
    provider = _command_provider(configured, IDEA_SCRIPT, adapter="generic-json")
    return ProviderConfig(kind="command", allow_remote=True), provider


@pytest.mark.parametrize("kind", ["mock", "http", "command"])
def test_no_provider_kind_ever_discloses_a_limit_above_the_budget(tmp_path, monkeypatch, kind):
    configured_values = (1, 30, 120, 450) if kind == "command" else (1, 30, 120, 600)
    count = 0
    for budget in BUDGETS:
        for configured in configured_values:
            count += 1
            root = tmp_path / f"{kind}-{budget}-{configured}"
            config, override = _kind_setup(kind, monkeypatch, configured)
            # run(), cut short so the same run can be resumed.
            parent = run(
                _experiment(provider=config, max_calls=1),
                root / "run",
                provider_override=override,
                per_call_timeout_cap=budget,
            )
            _assert_within(parent, budget)
            # replay and resume carry the budget (and any override) forward.
            kwargs = {"allow_remote": True, "provider_override": override} if override else {}
            _assert_within(replay(parent, root / "replay", **kwargs), budget)
            resumed = resume_run(parent, root / "resume", max_calls=2, **kwargs)
            _assert_within(resumed, budget)
    assert count == 16


@pytest.mark.parametrize("kind", ["mock", "http", "command"])
def test_explore_never_discloses_a_limit_above_the_budget(tmp_path, monkeypatch, kind):
    for budget in BUDGETS:
        for configured in (30, 450):
            seen: list = []
            override = None
            provider_dict = None
            if kind == "mock":
                provider_dict = {"kind": "mock", "timeout_seconds": configured}
            elif kind == "http":
                override = _http_provider(monkeypatch, configured, seen)
            else:
                override = _command_provider(configured, IDEA_SCRIPT, adapter="generic-json")
            run_dir, _ = explore(
                ExplorationRequest(
                    request_id=f"{kind}-{budget}-{configured}",
                    objective="o",
                    provider=provider_dict,
                    budget={
                        "max_candidates": 1,
                        "max_calls": 2,
                        "max_duration_seconds": budget,
                        "local_only": False,
                        "provider_allowlist": ["mock", "openai_compatible", "command"],
                    },
                ),
                tmp_path / f"{kind}-{budget}-{configured}",
                provider_override=override,
            )
            _assert_within(run_dir, budget)
            limit = _per_call(run_dir)["limit"]
            # explore applies the budget to a mock's own configuration; otherwise the
            # provider's own value is lowered to the budget, never raised.
            assert limit == (budget if kind == "mock" else min(configured, budget))
            if kind == "http":
                assert set(seen) == {limit}


def _rebuilding_factory(seen):
    """A make_provider stand-in: a real HTTPProvider whose network is the recording seam."""

    def build(config):
        provider = HTTPProvider(config)

        def respond(request, timeout=None):
            seen.append(timeout)
            body = {"choices": [{"message": {"content": "IDEA: a proposal"}}]}
            return io.BytesIO(json.dumps(body).encode())

        provider.opener.open = respond
        return provider

    return build


def test_http_replay_and_resume_without_an_override_stay_within_the_budget(tmp_path, monkeypatch):
    monkeypatch.setenv("HOWLDREAM_API_KEY", "fixture-secret")
    for budget in BUDGETS:
        for configured in (1, 30, 120, 600):
            seen: list = []
            monkeypatch.setattr("howldream.engine.make_provider", _rebuilding_factory(seen))
            config = ProviderConfig(
                kind="openai_compatible",
                base_url="https://provider.example/v1",
                allow_remote=True,
                timeout_seconds=configured,
            )
            root = tmp_path / f"h-{budget}-{configured}"
            parent = run(
                _experiment(provider=config, max_calls=1),
                root / "run",
                per_call_timeout_cap=budget,
            )
            expected = min(configured, budget)
            assert _per_call(parent)["limit"] == expected
            children = {
                "replay": functools.partial(replay, parent, root / "r", allow_remote=True),
                "resume": functools.partial(
                    resume_run, parent, root / "s", allow_remote=True, max_calls=2
                ),
            }
            for name, child in children.items():
                seen.clear()
                path = child()
                entry = _per_call(path)
                assert entry["budget_seconds"] == budget, name
                assert entry["limit"] <= budget, name
                assert entry["limit"] == expected, name
                assert entry["within_budget"] is True, name
                assert seen and set(seen) == {entry["limit"]}, name


# -- a known concrete provider decides the classification, whatever the experiment says ----
def test_a_command_experiment_with_an_http_override_discloses_the_http_provider(
    tmp_path, monkeypatch
):
    seen: list = []
    provider = _http_provider(monkeypatch, 300, seen)
    experiment = _experiment(provider=ProviderConfig(kind="command", allow_remote=True))
    path = run(experiment, tmp_path / "r", provider_override=provider, per_call_timeout_cap=30)
    entry = _per_call(path)
    assert (entry["limit"], entry["enforcement"]) == (30, "per_socket_operation")
    assert entry["budget_seconds"] == 30
    assert "profile_seconds" not in entry
    assert set(seen) == {30}


def test_a_command_experiment_with_a_mock_override_is_not_a_command_limit(tmp_path):
    experiment = _experiment(provider=ProviderConfig(kind="command", allow_remote=True))
    path = run(
        experiment, tmp_path / "r", provider_override=MockProvider(), per_call_timeout_cap=30
    )
    entry = _per_call(path)
    assert (entry["limit"], entry["enforcement"]) == (30, "not_applicable")
    assert "profile_seconds" not in entry
    report = budget_enforcement(experiment, MockProvider())
    assert report["max_tokens"]["enforcement"] == "not_applicable"


def test_an_http_experiment_with_a_command_override_discloses_the_command_provider(tmp_path):
    http = _experiment(
        provider=ProviderConfig(kind="openai_compatible", base_url="https://x", allow_remote=True)
    )
    provider = _command_provider(450, IDEA_SCRIPT, adapter="generic-json")
    entry = budget_enforcement(http, provider.capped(60), 60)["per_call_timeout_seconds"]
    assert (entry["limit"], entry["enforcement"], entry["profile_seconds"]) == (
        60,
        "hard_provider",
        450,
    )
    assert entry["set_by"] == "exploration_budget"
    assert budget_enforcement(http, provider)["max_tokens"]["enforcement"] == "advisory_not_sent"


def test_a_mock_experiment_with_an_http_override_discloses_the_http_provider(tmp_path, monkeypatch):
    seen: list = []
    provider = _http_provider(monkeypatch, 300, seen)
    path = run(_experiment(), tmp_path / "r", provider_override=provider, per_call_timeout_cap=30)
    entry = _per_call(path)
    assert (entry["limit"], entry["enforcement"]) == (30, "per_socket_operation")
    assert set(seen) == {30}


# -- the helper reports the truth when called directly with an uncapped provider ------------
def test_an_uncapped_http_provider_above_the_budget_is_reported_as_it_is(monkeypatch):
    seen: list = []
    provider = _http_provider(monkeypatch, 300, seen)
    entry = budget_enforcement(_experiment(), provider, 30)["per_call_timeout_seconds"]
    assert (entry["limit"], entry["budget_seconds"]) == (300, 30)
    assert entry["within_budget"] is False
    capped = budget_enforcement(_experiment(), provider.capped(30), 30)
    entry = capped["per_call_timeout_seconds"]
    assert (entry["limit"], entry["within_budget"]) == (30, True)
    # No budget: the field is null, not a claim.
    assert (
        budget_enforcement(_experiment(), provider)["per_call_timeout_seconds"]["within_budget"]
        is None
    )


def test_an_uncapped_command_provider_above_the_budget_is_reported_as_it_is():
    experiment = _experiment(provider=ProviderConfig(kind="command", allow_remote=True))
    provider = _command_provider(450)
    entry = budget_enforcement(experiment, provider, 120)["per_call_timeout_seconds"]
    assert (entry["limit"], entry["budget_seconds"], entry["within_budget"]) == (450, 120, False)
    assert entry["set_by"] == "operator_command_profile"
    entry = budget_enforcement(experiment, provider.capped(120), 120)["per_call_timeout_seconds"]
    assert (entry["limit"], entry["within_budget"]) == (120, True)
    assert (
        budget_enforcement(experiment, provider)["per_call_timeout_seconds"]["within_budget"]
        is None
    )


# -- custom providers: disclosed honestly, never capped or rejected -------------------------
class _CustomProvider:
    """A caller-supplied provider: HowlDream cannot cap or observe its timeout."""

    def __init__(self):
        from howldream.providers import CAPABILITIES

        self.capabilities = dict(CAPABILITIES)

    def generate(self, prompt, condition, index, temperature, seed):
        from howldream.providers import Response

        return Response(text="IDEA: custom", model="custom", execution={"inference_occurred": True})


@pytest.mark.parametrize("kind", ["mock", "openai_compatible", "command"])
def test_a_custom_provider_is_disclosed_as_unknown_never_as_a_limit(kind):
    config = ProviderConfig(
        kind=kind, base_url="https://x" if kind == "openai_compatible" else None, allow_remote=True
    )
    report = budget_enforcement(_experiment(provider=config), _CustomProvider(), 30)
    entry = report["per_call_timeout_seconds"]
    note = entry.pop("note")
    assert entry == {
        "limit": None,
        "enforcement": "unknown_api_supplied",
        "set_by": "caller_supplied_provider",
        "budget_seconds": 30,
        "within_budget": None,
    }
    assert "cannot cap or observe" in note
    assert report["max_tokens"]["enforcement"] == "unknown_api_supplied"
    no_budget = budget_enforcement(_experiment(provider=config), _CustomProvider())
    assert no_budget["per_call_timeout_seconds"]["budget_seconds"] is None


def test_a_custom_provider_run_is_accepted_and_its_manifest_is_honest(tmp_path):
    path = run(
        _experiment(), tmp_path / "r", provider_override=_CustomProvider(), per_call_timeout_cap=30
    )
    manifest = load_run(path)["manifest"]
    assert manifest["status"] == "COMPLETE"
    entry = manifest["budget_enforcement"]["per_call_timeout_seconds"]
    assert (entry["limit"], entry["enforcement"], entry["budget_seconds"]) == (
        None,
        "unknown_api_supplied",
        30,
    )
    # The budget is still recorded, so a later replay with a known provider is capped.
    child = replay(path, tmp_path / "c", provider_override=MockProvider())
    assert _per_call(child)["limit"] == 30


def test_no_provider_still_falls_back_to_the_experiment_kind():
    http = _experiment(
        provider=ProviderConfig(kind="openai_compatible", base_url="https://x", allow_remote=True)
    )
    entry = budget_enforcement(http, None)["per_call_timeout_seconds"]
    assert entry["enforcement"] == "per_socket_operation"


# -- one rule for the budget, in run() and when it is read back --------------------------------
@pytest.mark.parametrize("bad", [0, -1, 601, 10_000, True, False, 1.5, 30.0, "30"])
def test_run_refuses_a_budget_the_manifest_reader_would_discard(tmp_path, bad):
    with pytest.raises(ValueError, match="per_call_timeout_cap"):
        run(_experiment(), tmp_path / "r", per_call_timeout_cap=bad)
    assert not (tmp_path / "r").exists()


@pytest.mark.parametrize("ok", [1, 30, 600])
def test_run_accepts_the_budget_range_and_reads_it_back(tmp_path, ok):
    path = run(_experiment(), tmp_path / "r", per_call_timeout_cap=ok)
    from howldream.engine import _recorded_timeout_cap

    assert _recorded_timeout_cap(load_run(path)["manifest"]) == ok


# -- a provider the caller already capped is never loosened by a later, larger cap ----------
def test_a_provider_capped_at_50_stays_at_50_under_a_cap_of_120(tmp_path):
    provider = _command_provider(300, IDEA_SCRIPT, adapter="generic-json").capped(50)
    experiment = _experiment(provider=ProviderConfig(kind="command", allow_remote=True))
    path = run(experiment, tmp_path / "r", provider_override=provider, per_call_timeout_cap=120)
    entry = _per_call(path)
    assert (entry["limit"], entry["profile_seconds"], entry["budget_seconds"]) == (50, 300, 120)
    assert entry["set_by"] == "caller_capped_provider"
    assert entry["within_budget"] is True
    assert provider.adapter.config.timeout_seconds == 50


def test_a_provider_capped_at_50_stays_at_50_through_explore(tmp_path):
    provider = _command_provider(300, IDEA_SCRIPT, adapter="generic-json").capped(50)
    run_dir, _ = explore(
        ExplorationRequest(request_id="pre-capped", objective="o", budget=_explore_budget()),
        tmp_path / "e",
        provider_override=provider,
    )
    entry = _per_call(run_dir)
    assert (entry["limit"], entry["budget_seconds"]) == (50, 120)
    assert entry["set_by"] == "caller_capped_provider"


# -- only the exact built-in types are classified and capped; subclasses are unknown -----------
class _SubMock(MockProvider):
    def generate(self, *args, **kwargs):
        return super().generate(*args, **kwargs)


class _SubHTTP(HTTPProvider):
    def generate(self, *args, **kwargs):
        raise AssertionError("not called in this test")


class _SubCommand(RemoteCommandProvider):
    pass


def test_subclasses_of_the_builtin_providers_are_disclosed_as_unknown(monkeypatch):
    http = _http_provider(monkeypatch, 300, [])
    sub_http = _SubHTTP(http.config)
    sub_command = _SubCommand(_command_provider(300).adapter.config)
    for provider in (_SubMock(), sub_http, sub_command):
        report = budget_enforcement(_experiment(), provider, 30)
        entry = report["per_call_timeout_seconds"]
        assert (entry["limit"], entry["enforcement"], entry["set_by"]) == (
            None,
            "unknown_api_supplied",
            "caller_supplied_provider",
        ), type(provider)
        assert report["max_tokens"]["enforcement"] == "unknown_api_supplied"


def test_a_subclass_is_used_as_given_not_replaced_by_a_capped_copy(tmp_path):
    used = []

    class Recording(_SubMock):
        def generate(self, *args, **kwargs):
            used.append(self)
            return super().generate(*args, **kwargs)

    provider = Recording()
    path = run(_experiment(), tmp_path / "r", provider_override=provider, per_call_timeout_cap=30)
    assert used and all(item is provider for item in used)
    assert _per_call(path)["enforcement"] == "unknown_api_supplied"


def test_a_command_subclass_is_not_capped(tmp_path):
    inner = _command_provider(300, IDEA_SCRIPT, adapter="generic-json")
    provider = _SubCommand(inner.adapter.config)
    experiment = _experiment(provider=ProviderConfig(kind="command", allow_remote=True))
    path = run(experiment, tmp_path / "r", provider_override=provider, per_call_timeout_cap=30)
    assert provider.adapter.config.timeout_seconds == 300
    assert _per_call(path)["enforcement"] == "unknown_api_supplied"
    assert _per_call(path)["limit"] is None


def test_subclasses_of_the_helpers_are_disclosed_as_unknown_and_not_capped(tmp_path):
    from howldream.structured import CommandValidator

    class MyPriorArt(CommandPriorArt):
        pass

    class MyWeb(WebSearchPriorArt):
        pass

    class MyValidator(CommandValidator):
        pass

    for researcher in (
        MyPriorArt("x {query}", timeout_seconds=10),
        MyWeb("https://s.example/api", 5),
    ):
        manifest = _manifest(tmp_path, prior_art_researcher=researcher, per_call_timeout_cap=1)
        entry = manifest["prior_art_command_timeout_seconds"]
        assert (entry["enforcement"], entry["limit"]) == ("unknown_api_supplied", None)
        assert researcher.timeout_seconds in (10, 5)
    validator = MyValidator("check", timeout=30)
    manifest = _manifest(tmp_path, structured_validator=validator, per_call_timeout_cap=1)
    entry = manifest["structured_validator_timeout_seconds"]
    assert (entry["enforcement"], entry["limit"]) == ("unknown_api_supplied", None)
    assert validator.timeout == 30


# -- a falsy but valid override is used, not silently replaced ---------------------------------
class _FalsyProvider(_CustomProvider):
    def __bool__(self):
        return False


def test_a_falsy_custom_provider_is_still_used(tmp_path):
    calls = []

    class Counting(_FalsyProvider):
        def generate(self, *args, **kwargs):
            calls.append(1)
            return super().generate(*args, **kwargs)

    path = run(_experiment(), tmp_path / "r", provider_override=Counting())
    assert calls
    assert _per_call(path)["enforcement"] == "unknown_api_supplied"
    assert load_run(path)["candidates"][0]["model"] == "custom"


def test_a_falsy_prior_art_researcher_is_still_consulted(tmp_path):
    asked = []

    class Falsy:
        def __bool__(self):
            return False

        def research(self, text, objective=""):
            asked.append(text)

    manifest = _manifest(tmp_path, prior_art_researcher=Falsy())
    assert asked
    assert manifest["prior_art_command_timeout_seconds"]["enforcement"] == "unknown_api_supplied"


# -- who set an HTTP or mock limit ------------------------------------------------------------
def test_an_http_limit_lowered_by_the_budget_names_the_budget_and_the_configured_value(
    tmp_path, monkeypatch
):
    seen: list = []
    provider = _http_provider(monkeypatch, 300, seen)
    run_dir = _http_explore(tmp_path, provider, 60, "http-set-by")
    entry = _per_call(run_dir)
    assert (entry["limit"], entry["set_by"], entry["configured_seconds"]) == (
        60,
        "exploration_budget",
        300,
    )
    # A provider already at or below the budget keeps the original attribution.
    low = _http_provider(monkeypatch, 30, [])
    entry = _per_call(_http_explore(tmp_path, low, 120, "http-low"))
    assert (entry["limit"], entry["set_by"], "configured_seconds" in entry) == (
        30,
        "experiment_provider_config",
        False,
    )


# -- subclasses that never initialise the built-in transport still run -----------------------
class _BareHTTP(HTTPProvider):
    """Implements generate and capabilities itself; HTTPProvider.__init__ is never run."""

    def __init__(self):
        from howldream.providers import CAPABILITIES

        self.capabilities = dict(CAPABILITIES)

    def generate(self, prompt, condition, index, temperature, seed):
        from howldream.providers import Response

        return Response(text="IDEA: bare", model="bare", execution={"inference_occurred": True})


class _BareCommand(RemoteCommandProvider):
    def __init__(self):
        from howldream.providers import CAPABILITIES

        self.capabilities = dict(CAPABILITIES)

    def generate(self, prompt, condition, index, temperature, seed):
        from howldream.providers import Response

        return Response(text="IDEA: bare", model="bare", execution={"inference_occurred": True})


@pytest.mark.parametrize("make", [_BareHTTP, _BareCommand])
def test_a_provider_subclass_without_transport_state_runs_through_every_path(tmp_path, make):
    provider = make()
    run_dir, _ = explore(
        ExplorationRequest(
            request_id="bare", objective="o", budget={"max_candidates": 3, "max_calls": 2}
        ),
        tmp_path / "e",
        provider_override=provider,
    )
    entry = _per_call(run_dir)
    assert (entry["enforcement"], entry["limit"]) == ("unknown_api_supplied", None)
    assert entry["budget_seconds"] == 120
    # replay and resume inspect the override too.
    child = replay(run_dir, tmp_path / "r", provider_override=provider)
    assert _per_call(child)["enforcement"] == "unknown_api_supplied"
    assert load_run(run_dir)["manifest"]["status"] == "PARTIAL"
    resumed = resume_run(run_dir, tmp_path / "s", provider_override=provider, max_calls=2)
    assert _per_call(resumed)["enforcement"] == "unknown_api_supplied"


# -- attribution says "budget" only when the budget actually lowered the limit --------------
def test_a_provider_capped_exactly_to_the_budget_is_not_attributed_to_the_budget(tmp_path):
    provider = _command_provider(300, IDEA_SCRIPT, adapter="generic-json").capped(50)
    experiment = _experiment(provider=ProviderConfig(kind="command", allow_remote=True))
    path = run(experiment, tmp_path / "r", provider_override=provider, per_call_timeout_cap=50)
    entry = _per_call(path)
    assert (entry["limit"], entry["budget_seconds"]) == (50, 50)
    assert entry["set_by"] == "caller_capped_provider"
    # When the budget really lowered it, it is named.
    fresh = _command_provider(300, IDEA_SCRIPT, adapter="generic-json")
    path = run(experiment, tmp_path / "f", provider_override=fresh, per_call_timeout_cap=50)
    assert _per_call(path)["set_by"] == "exploration_budget"


def test_an_http_provider_already_at_the_budget_is_not_attributed_to_it(tmp_path, monkeypatch):
    at_budget = _http_provider(monkeypatch, 60, [])
    experiment = _experiment(provider=at_budget.config.model_copy(), max_calls=1)
    path = run(experiment, tmp_path / "r", provider_override=at_budget, per_call_timeout_cap=60)
    entry = _per_call(path)
    assert (entry["limit"], entry["set_by"], "configured_seconds" in entry) == (
        60,
        "experiment_provider_config",
        False,
    )


# -- replayability is only advertised for the built-in mock ---------------------------------
def test_a_custom_provider_run_is_not_advertised_as_exactly_replayable(tmp_path):
    custom = run(_experiment(), tmp_path / "c", provider_override=_FalsyProvider())
    assert load_run(custom)["manifest"]["replay"] == "CONFIGURATION_REPLAY_NOT_GUARANTEED"
    sub = run(_experiment(), tmp_path / "s", provider_override=_SubMock())
    assert load_run(sub)["manifest"]["replay"] == "CONFIGURATION_REPLAY_NOT_GUARANTEED"
    plain = run(_experiment(), tmp_path / "p")
    assert load_run(plain)["manifest"]["replay"] == "EXACT_OUTPUT_REPLAY"
    mock = run(_experiment(), tmp_path / "m", provider_override=MockProvider())
    assert load_run(mock)["manifest"]["replay"] == "EXACT_OUTPUT_REPLAY"


# -- unrelated providers are never probed for built-in transport attributes -------------------
class _HostileProvider:
    """Not a built-in subclass; touching adapter, config or base would raise."""

    def __init__(self):
        from howldream.providers import CAPABILITIES

        self.capabilities = dict(CAPABILITIES)

    @property
    def adapter(self):
        raise RuntimeError("adapter must not be read")

    @property
    def config(self):
        raise RuntimeError("config must not be read")

    @property
    def base(self):
        raise RuntimeError("base must not be read")

    def generate(self, prompt, condition, index, temperature, seed):
        from howldream.providers import Response

        return Response(text="IDEA: hostile", model="h", execution={"inference_occurred": True})


def test_a_provider_that_raises_on_transport_attributes_runs_everywhere(tmp_path):
    provider = _HostileProvider()
    run_dir, _ = explore(
        ExplorationRequest(
            request_id="hostile",
            objective="o",
            budget={"max_candidates": 3, "max_calls": 2, "forbid_local_inference": True},
        ),
        tmp_path / "e",
        provider_override=provider,
    )
    entry = _per_call(run_dir)
    assert (entry["enforcement"], entry["limit"]) == ("unknown_api_supplied", None)
    child = replay(run_dir, tmp_path / "r", provider_override=provider)
    assert _per_call(child)["enforcement"] == "unknown_api_supplied"
    assert load_run(run_dir)["manifest"]["status"] == "PARTIAL"
    resumed = resume_run(run_dir, tmp_path / "s", provider_override=provider, max_calls=2)
    assert _per_call(resumed)["enforcement"] == "unknown_api_supplied"


# -- spec proxies advertise a built-in class through __class__ but are not that class ---------
def _proxy(cls, raising=("config", "adapter", "base")):
    """A Mock(spec=cls): isinstance() is True, type() is not, and transport reads raise."""
    from unittest import mock

    from howldream.providers import CAPABILITIES, Response

    proxy = mock.Mock(spec=cls)
    for name in raising:
        setattr(
            type(proxy),
            name,
            mock.PropertyMock(side_effect=RuntimeError(f"{name} must not be read")),
        )
    proxy.capabilities = dict(CAPABILITIES)
    proxy.generate = lambda prompt, condition, index, temperature, seed: Response(
        text="IDEA: proxied", model="proxy", execution={"inference_occurred": True}
    )
    return proxy


def _partial_default_explore(tmp_path):
    run_dir, _ = explore(
        ExplorationRequest(
            request_id="parent", objective="o", budget={"max_candidates": 3, "max_calls": 2}
        ),
        tmp_path / "parent",
    )
    assert load_run(run_dir)["manifest"]["status"] == "PARTIAL"
    return run_dir


@pytest.mark.parametrize("cls", [HTTPProvider, RemoteCommandProvider])
def test_spec_proxies_of_remote_builtins_run_as_unknown_once_remote_is_allowed(tmp_path, cls):
    proxy = _proxy(cls)
    assert isinstance(proxy, cls) and type(proxy) is not cls
    parent = _partial_default_explore(tmp_path)
    run_dir, _ = explore(
        ExplorationRequest(
            request_id="proxy",
            objective="o",
            budget={
                "max_candidates": 3,
                "max_calls": 2,
                "local_only": False,
                "provider_allowlist": ["mock", "openai_compatible", "command"],
            },
        ),
        tmp_path / "e",
        provider_override=proxy,
    )
    entry = _per_call(run_dir)
    assert (entry["enforcement"], entry["limit"]) == ("unknown_api_supplied", None)
    child = replay(parent, tmp_path / "r", allow_remote=True, provider_override=proxy)
    assert _per_call(child)["enforcement"] == "unknown_api_supplied"
    resumed = resume_run(
        parent, tmp_path / "s", allow_remote=True, provider_override=proxy, max_calls=2
    )
    assert _per_call(resumed)["enforcement"] == "unknown_api_supplied"


def test_a_spec_proxy_of_the_mock_provider_runs_everywhere_as_unknown(tmp_path):
    proxy = _proxy(MockProvider)
    run_dir, _ = explore(
        ExplorationRequest(
            request_id="proxy",
            objective="o",
            budget={"max_candidates": 3, "max_calls": 2, "forbid_local_inference": True},
        ),
        tmp_path / "e",
        provider_override=proxy,
    )
    assert _per_call(run_dir)["enforcement"] == "unknown_api_supplied"
    child = replay(run_dir, tmp_path / "r", provider_override=proxy)
    assert _per_call(child)["enforcement"] == "unknown_api_supplied"
    resumed = resume_run(run_dir, tmp_path / "s", provider_override=proxy, max_calls=2)
    assert _per_call(resumed)["enforcement"] == "unknown_api_supplied"


def _transparent_proxies(monkeypatch):
    """Transparent proxies around real remote providers: isinstance() lies, type() does not."""
    import weakref
    from unittest import mock

    http = _http_provider(monkeypatch, 300, [])
    command = _command_provider(300)
    return [
        ("weakref-http", weakref.proxy(http), http),
        ("weakref-command", weakref.proxy(command), command),
        ("mock-wraps-http", mock.Mock(spec=http, wraps=http), http),
        ("mock-wraps-command", mock.Mock(spec=command, wraps=command), command),
    ]


def test_transparent_proxies_of_remote_providers_fail_closed_on_every_gate(tmp_path, monkeypatch):
    from howldream.engine import _provider_is_remote

    parent = _partial_default_explore(tmp_path)
    for name, proxy, real in _transparent_proxies(monkeypatch):
        assert isinstance(proxy, type(real)) and type(proxy) is not type(real), name
        assert _provider_is_remote(proxy) is True, name
        with pytest.raises(ValueError, match="local_only"):
            explore(
                ExplorationRequest(
                    request_id="p",
                    objective="o",
                    budget={"provider_allowlist": ["mock", "openai_compatible", "command"]},
                ),
                tmp_path / f"lo-{name}",
                provider_override=proxy,
            )
        with pytest.raises(ValueError, match="provider_allowlist"):
            explore(
                ExplorationRequest(request_id="p", objective="o", budget={"local_only": False}),
                tmp_path / f"al-{name}",
                provider_override=proxy,
            )
        with pytest.raises(ValueError, match="--allow-remote"):
            replay(parent, tmp_path / f"re-{name}", provider_override=proxy)
        with pytest.raises(ValueError, match="--allow-remote"):
            resume_run(parent, tmp_path / f"rs-{name}", provider_override=proxy, max_calls=2)


def test_forbid_local_inference_rejects_any_proxy_whose_location_cannot_be_verified(
    tmp_path, monkeypatch
):
    proxies = [p for _, p, _ in _transparent_proxies(monkeypatch)]
    proxies += [_proxy(HTTPProvider), _proxy(RemoteCommandProvider)]
    for proxy in proxies:
        with pytest.raises(ValueError, match="local_inference_forbidden"):
            explore(
                ExplorationRequest(
                    request_id="p",
                    objective="o",
                    budget={
                        "local_only": False,
                        "forbid_local_inference": True,
                        "provider_allowlist": ["mock", "openai_compatible", "command"],
                    },
                ),
                tmp_path / "f",
                provider_override=proxy,
            )


def test_a_spec_of_a_real_provider_instance_is_remote_and_never_probed(monkeypatch):
    from unittest import mock

    from howldream.engine import _provider_is_remote

    real = _http_provider(monkeypatch, 300, [])
    proxy = mock.Mock(spec=real)
    type(proxy).config = mock.PropertyMock(side_effect=RuntimeError("config must not be read"))
    type(proxy).base = mock.PropertyMock(side_effect=RuntimeError("base must not be read"))
    assert isinstance(proxy, HTTPProvider)
    assert _provider_is_remote(proxy) is True


def test_probe_helpers_use_the_concrete_type(monkeypatch):
    from howldream.engine import _provider_is_remote, resolve_provider_config

    # A proxy of a remote built-in is remote (fail closed) without reading any attribute.
    assert _provider_is_remote(_proxy(HTTPProvider)) is True
    assert _provider_is_remote(_proxy(RemoteCommandProvider)) is True
    assert _provider_is_remote(_proxy(MockProvider)) is False
    assert resolve_provider_config(ProviderConfig(model="x"), _proxy(MockProvider)).model == "x"
    assert resolve_provider_config(ProviderConfig(model="x"), _proxy(HTTPProvider)).model == "x"
    # Real built-ins and real subclasses are still recognised.
    real = _http_provider(monkeypatch, 300, [])
    assert _provider_is_remote(real) is True
    assert _provider_is_remote(_SubHTTP(real.config)) is True
    assert _provider_is_remote(_command_provider(300)) is True
    assert resolve_provider_config(ProviderConfig(), MockProvider()).model == "fixture-v1"


# -- the prior-art research deadline: the budget bounds each research call -----------------------
FIVE_IDEAS = "\n".join(
    f"IDEA: {topic}"
    for topic in (
        "bloom filter triage cache",
        "gossip consensus ledger",
        "lattice compaction scheduler",
        "zero copy page mapper",
        "vector clock arbiter",
    )
)


def _slow_research(monkeypatch, work):
    """Fake clock and subprocess for CommandPriorArt only: each query takes ``work`` seconds."""
    from types import SimpleNamespace

    clock = SimpleNamespace(now=0.0)

    def fake_run(argv, *, timeout, **_):
        if work > timeout:
            clock.now += timeout
            raise subprocess.TimeoutExpired(argv, timeout)
        clock.now += work
        return subprocess.CompletedProcess(argv, 0, stdout="{}", stderr="")

    monkeypatch.setattr("howldream.prior_art.time", SimpleNamespace(monotonic=lambda: clock.now))
    monkeypatch.setattr("howldream.prior_art.run_group", fake_run)


def _research_run(tmp_path, name="r", **extra):
    experiment = _experiment()
    path = run(
        experiment,
        tmp_path / name,
        provider_override=_Scripted(FIVE_IDEAS),
        per_call_timeout_cap=20,
        **extra,
    )
    return load_run(path)


def test_research_deadline_is_disclosed_per_research_call(tmp_path):
    def entry(researcher, cap):
        kwargs = {} if cap is None else {"per_call_timeout_cap": cap}
        name = f"{type(researcher).__name__}{cap}"
        manifest = _manifest(tmp_path, name, prior_art_researcher=researcher, **kwargs)
        return manifest["prior_art_command_timeout_seconds"]

    command = entry(CommandPriorArt("x {query}", timeout_seconds=10), 30)
    assert (command["research_deadline_seconds"], command["max_queries_per_research_call"]) == (
        30,
        25,
    )
    assert command["research_deadline_enforcement"] == enforcement_label()
    assert "research call" in command["note"] and "per query" in command["note"]
    assert "25" in command["note"]

    web = entry(WebSearchPriorArt("https://s.example/api", 5), 30)
    assert web["research_deadline_seconds"] == 30
    assert web["research_deadline_enforcement"] == "checked_between_queries"
    assert "socket" in web["note"] and "per query" in web["note"]

    for researcher in (
        CommandPriorArt("x {query}", timeout_seconds=10),
        WebSearchPriorArt("https://s.example/api", 5),
    ):
        uncapped = entry(researcher, None)
        assert uncapped["research_deadline_seconds"] is None
        assert uncapped["research_deadline_enforcement"] == "none"
        assert uncapped["max_queries_per_research_call"] == 25

    absent = _manifest(tmp_path, "absent")["prior_art_command_timeout_seconds"]
    assert absent["research_deadline_seconds"] is None
    assert absent["research_deadline_enforcement"] == "not_configured"

    class SubClass(CommandPriorArt):
        pass

    for custom in (MockPriorArt(), SubClass("x {query}")):
        unknown = entry(custom, 30)
        assert unknown["research_deadline_seconds"] is None
        assert unknown["research_deadline_enforcement"] == "unknown_api_supplied"


def test_incomplete_research_is_recorded_and_never_reported_as_no_prior_art(tmp_path, monkeypatch):
    _slow_research(monkeypatch, work=8)
    researcher = CommandPriorArt("search {query}", timeout_seconds=10)
    artifacts = _research_run(tmp_path, prior_art_researcher=researcher)
    assert len(artifacts["candidates"]) == 1  # no retry
    record = artifacts["candidates"][0]
    assert record["status"] == "UNVERIFIED" and record["prior_art_match"] is None
    assert record["prior_art_research"] == {
        "queries_planned": 5,
        "queries_run": 3,
        "queries_skipped": 2,
        "queries_cut_by_deadline": 1,
        "deadline_seconds": 20,
        "complete": False,
        "stopped_by": "deadline",
    }
    assert "PRIOR_ART:" not in json.dumps(artifacts["discovery"])
    warnings = [
        w
        for w in artifacts["manifest"]["warnings"]
        if w.startswith("PRIOR_ART_RESEARCH_INCOMPLETE")
    ]
    assert warnings == [
        (
            "PRIOR_ART_RESEARCH_INCOMPLETE: 1 candidate record(s) stopped at the research "
            "deadline; 2 queries skipped and 1 cut off; a no-match result there is inconclusive"
        )
    ]
    assert researcher.research_deadline_seconds is None  # the caller's object is untouched


def test_complete_research_records_its_outcome_without_a_warning(tmp_path, monkeypatch):
    _slow_research(monkeypatch, work=1)
    researcher = CommandPriorArt("search {query}", timeout_seconds=10)
    artifacts = _research_run(tmp_path, prior_art_researcher=researcher)
    research = artifacts["candidates"][0]["prior_art_research"]
    assert (research["complete"], research["queries_run"], research["stopped_by"]) == (
        True,
        5,
        "all_queries_run",
    )
    assert not any(w.startswith("PRIOR_ART_RESEARCH") for w in artifacts["manifest"]["warnings"])


def test_a_custom_researcher_leaves_no_research_record(tmp_path):
    artifacts = _research_run(tmp_path, prior_art_researcher=MockPriorArt())
    assert "prior_art_research" not in artifacts["candidates"][0]
    assert not any(w.startswith("PRIOR_ART_RESEARCH") for w in artifacts["manifest"]["warnings"])


def _explore_with_research(tmp_path, monkeypatch, work, researcher=None):
    _slow_research(monkeypatch, work=work)
    researcher = researcher or CommandPriorArt("search {query}", timeout_seconds=10)
    _, result = explore(
        ExplorationRequest(
            request_id="research",
            objective="o",
            budget={"max_candidates": 1, "max_calls": 2, "max_duration_seconds": 20},
        ),
        tmp_path / "e",
        provider_override=_Scripted(FIVE_IDEAS),
        prior_art_researcher=researcher,
    )
    return result


def test_explore_marks_incomplete_research_inconclusive_not_uncaptured(tmp_path, monkeypatch):
    result = _explore_with_research(tmp_path, monkeypatch, work=8)
    candidate = result.candidates[0]
    extra = candidate.provenance.model_extra
    assert extra["novelty_status"] == "PRIOR_ART_INCONCLUSIVE"
    assert extra["prior_art_checked"] is True
    assert extra["prior_art_research"]["complete"] is False
    assert extra["prior_art_match"] is None
    assert (
        "Prior-art research incomplete: 2 of 5 queries skipped at the research deadline "
        "and 1 cut off; absence of a match is inconclusive."
    ) in candidate.unresolved_issues
    node = result.descent_dag.nodes[candidate.candidate_id]
    assert node.details["prior_art_research"]["complete"] is False
    assert candidate.status != "REJECTED"


def test_explore_keeps_uncaptured_for_complete_research_and_mock_researchers(tmp_path, monkeypatch):
    result = _explore_with_research(tmp_path, monkeypatch, work=1)
    extra = result.candidates[0].provenance.model_extra
    assert extra["novelty_status"] == "UNCAPTURED_PRIOR_ART"
    assert extra["prior_art_research"]["complete"] is True
    assert not any("research incomplete" in i for i in result.candidates[0].unresolved_issues)

    mock = _explore_with_research(tmp_path / "m", monkeypatch, 1, researcher=MockPriorArt())
    mock_extra = mock.candidates[0].provenance.model_extra
    assert mock_extra["novelty_status"] == "UNCAPTURED_PRIOR_ART"
    assert mock_extra.get("prior_art_research") is None


def test_the_budget_really_bounds_a_research_call_in_wall_clock_time(tmp_path):
    researcher = CommandPriorArt(PRIOR_ART_SLEEPER, timeout_seconds=10)
    started = time.monotonic()
    path = run(
        _experiment(),
        tmp_path / "r",
        provider_override=_Scripted(FIVE_IDEAS),
        prior_art_researcher=researcher,
        per_call_timeout_cap=1,
    )
    # Five queries at the 1 s per-query cap would take 5 s; the 1 s deadline stops after one.
    assert time.monotonic() - started < 3
    research = load_run(path)["candidates"][0]["prior_art_research"]
    assert (research["queries_run"], research["complete"]) == (1, False)


def test_whole_run_deadline_note_is_conditional_on_what_is_actually_enforced(monkeypatch):
    def note(provider, kind="mock"):
        experiment = _experiment(provider=ProviderConfig(kind=kind, allow_remote=kind != "mock"))
        entry = budget_enforcement(experiment, provider, 30)["whole_run_deadline"]
        assert (entry["limit"], entry["enforcement"]) == (None, "none")
        text = entry["note"]
        for needed in ("no whole-run deadline", "research call", "max_calls", "not guaranteed"):
            assert needed in text, (needed, text)
        return text

    command = note(_command_provider(300), "command")
    assert "hard" in command and "subprocess" in command
    assert "overrun" not in command.split("search")[0]
    http = note(_http_provider(monkeypatch, 300, []), "openai_compatible")
    assert "socket" in http and "overrun" in http
    unknown = note(_SubMock())
    assert "unknown" in unknown
    assert "caller-supplied" in note(_Scripted("IDEA: x"))
    # Never claims a hard bound for kinds that do not have one.
    assert "hard-bounded" not in http and "hard-bounded" not in unknown


def test_research_notes_state_the_query_cap_from_the_constant():
    from howldream.engine import (
        PRIOR_ART_NO_DEADLINE_NOTE,
        PRIOR_ART_TIMEOUT_NOTE,
        WEB_SEARCH_NO_DEADLINE_NOTE,
        WEB_SEARCH_TIMEOUT_NOTE,
    )
    from howldream.prior_art import MAX_RESEARCH_QUERIES

    for text in (
        PRIOR_ART_TIMEOUT_NOTE,
        PRIOR_ART_NO_DEADLINE_NOTE,
        WEB_SEARCH_TIMEOUT_NOTE,
        WEB_SEARCH_NO_DEADLINE_NOTE,
    ):
        assert f"{MAX_RESEARCH_QUERIES} " in text or f"{MAX_RESEARCH_QUERIES})" in text


def test_a_command_match_with_a_non_string_title_cannot_abort_a_run_with_retries_left(tmp_path):
    code = "import json; print(json.dumps({{'matched': True, 'title': 42}}))"
    researcher = CommandPriorArt(f'{sys.executable} -c "{code}" {{query}}', timeout_seconds=10)
    path = run(
        _experiment(max_calls=5),
        tmp_path / "r",
        provider_override=_Scripted(FIVE_IDEAS),
        prior_art_researcher=researcher,
    )
    artifacts = load_run(path)
    assert artifacts["manifest"]["status"] == "COMPLETE"
    assert [c["prior_art_match"] for c in artifacts["candidates"]] == [None]


def test_a_command_match_with_a_falsy_non_string_source_is_not_a_wheel_reinvented(tmp_path):
    code = "import json; print(json.dumps({{'matched': True, 'title': 'T', 'source_ref': 0}}))"
    researcher = CommandPriorArt(f'{sys.executable} -c "{code}" {{query}}', timeout_seconds=10)
    path = run(
        _experiment(max_calls=5),
        tmp_path / "r",
        provider_override=_Scripted(FIVE_IDEAS),
        prior_art_researcher=researcher,
    )
    artifacts = load_run(path)
    assert [(c["status"], c["prior_art_match"]) for c in artifacts["candidates"]] == [
        ("UNVERIFIED", None)
    ]
    assert not any("PRIOR_ART:" in json.dumps(artifacts["discovery"]) for _ in [0])


def test_a_string_false_verdict_is_not_a_wheel_reinvented(tmp_path):
    code = "import json; print(json.dumps({{'matched': 'false', 'title': 'T'}}))"
    researcher = CommandPriorArt(f'{sys.executable} -c "{code}" {{query}}', timeout_seconds=10)
    path = run(
        _experiment(max_calls=5),
        tmp_path / "r",
        provider_override=_Scripted(FIVE_IDEAS),
        prior_art_researcher=researcher,
    )
    artifacts = load_run(path)
    assert [(c["status"], c["prior_art_match"]) for c in artifacts["candidates"]] == [
        ("UNVERIFIED", None)
    ]
    assert "PRIOR_ART:" not in json.dumps(artifacts["discovery"])


# -- a fail-closed proxy hides its configuration, so the run cannot be rebuilt without it ------
def _proxied_explore(tmp_path, monkeypatch):
    import weakref

    real = _http_provider(monkeypatch, 300, [])
    proxy = weakref.proxy(real)
    run_dir, _ = explore(
        ExplorationRequest(
            request_id="proxied",
            objective="o",
            budget={
                "max_candidates": 3,
                "max_calls": 2,
                "local_only": False,
                "provider_allowlist": ["mock", "openai_compatible"],
            },
        ),
        tmp_path / "e",
        provider_override=proxy,
    )
    return run_dir, proxy, real


def test_a_proxied_builtin_run_is_flagged_and_not_exactly_replayable(tmp_path, monkeypatch):
    run_dir, *_ = _proxied_explore(tmp_path, monkeypatch)
    manifest = load_run(run_dir)["manifest"]
    assert manifest["provider_source"] == "proxied_builtin"
    assert manifest["replay"] == "CONFIGURATION_REPLAY_NOT_GUARANTEED"
    assert manifest["budget_enforcement"]["per_call_timeout_seconds"]["enforcement"] == (
        "unknown_api_supplied"
    )


def test_replay_and_resume_refuse_to_rebuild_a_proxied_run_without_an_override(
    tmp_path, monkeypatch
):
    run_dir, proxy, _real = _proxied_explore(tmp_path, monkeypatch)
    assert load_run(run_dir)["manifest"]["status"] == "PARTIAL"
    with pytest.raises(ValueError, match="proxied"):
        replay(run_dir, tmp_path / "r0", allow_remote=True)
    with pytest.raises(ValueError, match="proxied"):
        resume_run(run_dir, tmp_path / "s0", allow_remote=True, max_calls=2)
    child = replay(run_dir, tmp_path / "r1", allow_remote=True, provider_override=proxy)
    assert load_run(child)["manifest"]["provider_source"] == "proxied_builtin"
    resumed = resume_run(
        run_dir, tmp_path / "s1", allow_remote=True, provider_override=proxy, max_calls=2
    )
    assert load_run(resumed)["manifest"]["parent_run"] == run_dir.name


def test_ordinary_custom_providers_carry_no_proxy_flag_and_replay_as_before(tmp_path):
    custom = run(_experiment(), tmp_path / "c", provider_override=_Scripted("IDEA: x"))
    assert "provider_source" not in load_run(custom)["manifest"]
    plain = run(_experiment(), tmp_path / "p")
    assert "provider_source" not in load_run(plain)["manifest"]
    assert load_run(replay(plain, tmp_path / "r"))["manifest"]["replay"] == "EXACT_OUTPUT_REPLAY"


def test_a_validator_with_a_lone_surrogate_diagnostic_cannot_break_artifact_persistence(tmp_path):
    script = tmp_path / "validator.py"
    script.write_text('print(\'{"valid": false, "errors": ["\\\\ud800"]}\')\n')
    validator = CommandValidator(f"{sys.executable} {script}", timeout=30)
    item = {"title": "t"}
    text = "IDEA: something\n```json\n" + json.dumps([item]) + "\n```"
    run_dir, _ = explore(
        ExplorationRequest(
            request_id="surrogate-validator",
            objective="o",
            budget={"max_candidates": 1, "max_calls": 2},
            output_schema={
                "type": "object",
                "required": ["title"],
                "properties": {"title": {"type": "string"}},
            },
            structured_repairs=0,
        ),
        tmp_path / "runs",
        provider_override=_Scripted(text),
        structured_validator=validator,
    )
    artifacts = load_run(run_dir)  # persisted and readable
    verdicts = [
        entry["domain_validation"]
        for group in ("baseline", "candidates")
        for record in artifacts[group]
        for entry in (record.get("structured") or {}).get("items", [])
    ]
    assert verdicts
    assert all(
        v == {"valid": False, "errors": ["validator unavailable: ValueError"]} for v in verdicts
    )
