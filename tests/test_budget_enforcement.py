"""The manifest states how each budget is actually enforced, never overstated."""

import sys

from howl_provider_core import CommandConfig

from howldream.artifacts import load_run
from howldream.engine import budget_enforcement, run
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


def test_command_runs_record_the_profile_timeout_actually_in_effect():
    experiment = _experiment(
        provider=ProviderConfig(kind="command", allow_remote=True, timeout_seconds=120)
    )
    provider = RemoteCommandProvider(
        CommandConfig((sys.executable, "-c", "print(1)"), True, timeout_seconds=450)
    )
    report = budget_enforcement(experiment, provider)
    assert report["per_call_timeout_seconds"] == {
        "limit": 450,
        "enforcement": "hard_provider",
        "set_by": "operator_command_profile",
    }
    assert report["max_tokens"]["enforcement"] == "advisory_not_sent"
    assert report["whole_run_deadline"] == {"limit": None, "enforcement": "none"}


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
