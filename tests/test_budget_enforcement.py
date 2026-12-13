"""The manifest states how each budget is actually enforced, never overstated."""

import json
import subprocess
import sys
import time

import pytest
from howl_provider_core import CommandConfig

from howldream.artifacts import load_run
from howldream.contracts import ExplorationRequest
from howldream.engine import budget_enforcement, explore, run
from howldream.prior_art import CommandPriorArt, MockPriorArt
from howldream.providers import MockProvider, RemoteCommandProvider
from howldream.schema import Evidence, Experiment, Generation, ProviderConfig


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
    }
    assert report["max_tokens"]["enforcement"] == "advisory_not_sent"
    assert report["whole_run_deadline"] == {"limit": None, "enforcement": "none"}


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
    }


def test_a_profile_below_the_budget_stays_the_limit():
    experiment = _experiment(provider=ProviderConfig(kind="command", allow_remote=True))
    provider = _command_provider(30).capped(120)
    entry = budget_enforcement(experiment, provider, 120)["per_call_timeout_seconds"]
    assert entry["limit"] == 30
    assert entry["set_by"] == "operator_command_profile"
    assert (entry["profile_seconds"], entry["budget_seconds"]) == (30, 120)


def test_capped_returns_self_when_nothing_changes_and_never_raises_the_profile():
    provider = _command_provider(300)
    assert provider.capped(None) is provider
    assert provider.capped(300) is provider
    assert provider.capped(600) is provider
    short = provider.capped(60)
    assert short is not provider
    assert short.adapter.config.timeout_seconds == 60
    # Capping a capped copy back up can only return to the profile, never past it.
    assert short.capped(600).adapter.config.timeout_seconds == 300
    assert short.profile_timeout_seconds == 300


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


def test_http_and_mock_entries_keep_their_existing_shape(tmp_path):
    http = _experiment(
        provider=ProviderConfig(
            kind="openai_compatible", base_url="https://x", allow_remote=True, timeout_seconds=77
        )
    )
    assert budget_enforcement(http, None, 30)["per_call_timeout_seconds"] == {
        "limit": 77,
        "enforcement": "hard_provider",
        "set_by": "experiment_provider_config",
    }
    assert budget_enforcement(_experiment(), MockProvider(), 30)["per_call_timeout_seconds"] == {
        "limit": 120,
        "enforcement": "not_applicable",
        "set_by": "experiment_provider_config",
    }
    # A cap passed with a mock provider has nothing to cap and changes nothing.
    path = run(_experiment(), tmp_path / "m", per_call_timeout_cap=5)
    assert load_run(path)["manifest"]["status"] == "COMPLETE"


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
        "enforcement": "hard_subprocess",
        "set_by": "exploration_budget",
        "configured_seconds": 10,
        "budget_seconds": 1,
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
        "enforcement": "hard_subprocess",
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
