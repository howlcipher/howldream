"""Runs stop at the first futile provider failure and record why (HDC-OBS-05).

Claude Opus WoW mission: four runs hit an account rate limit and kept issuing calls that
each failed in ~1 s (3 in a row in two Phase C runs). Completed calls are kept.
"""

import pytest
from howl_provider_core import ProviderError

from howldream.artifacts import load_run
from howldream.engine import PROVIDER_STOP_CATEGORIES, run
from howldream.providers import MockProvider
from howldream.schema import Evidence, Experiment, Generation, ProviderConfig


def _experiment() -> Experiment:
    return Experiment(
        schema_version=1,
        name="stop",
        objective="Find unconventional ways to detect hallucination.",
        mode="dream",
        baseline=Generation(candidates=1, temperature=0.2),
        generation=Generation(candidates=4, temperature=1.1),
        max_calls=5,
        evidence=[Evidence(id="s1", text="source ledger", facts={})],
        provider=ProviderConfig(kind="mock"),
    )


class FailingAfter(MockProvider):
    def __init__(self, ok_calls: int, message: str):
        super().__init__()
        self.calls, self.ok_calls, self.message = 0, ok_calls, message

    def generate(self, *args, **kwargs):
        self.calls += 1
        if self.calls > self.ok_calls:
            raise ProviderError(self.message)
        return super().generate(*args, **kwargs)


def test_two_consecutive_rate_limits_stop_the_run_and_keep_completed_calls(tmp_path, capsys):
    provider = FailingAfter(2, "API Error: 429 rate limit reached")
    artifacts = load_run(run(_experiment(), tmp_path, provider_override=provider, progress=True))
    manifest = artifacts["manifest"]
    assert provider.calls == 4  # two failing calls, not the whole remaining budget
    assert manifest["call_count"] == 4
    assert manifest["stop_reason"] == "PROVIDER_RATE_LIMIT"
    assert manifest["status"] == "PARTIAL"
    assert len(artifacts["baseline"]) + len(artifacts["candidates"]) == 2
    assert "[howldream] stopping: RATE_LIMIT (2 in a row)" in capsys.readouterr().err


class Flaky(MockProvider):
    """Fails with the given message on the listed call numbers only."""

    def __init__(self, fail_on: set[int], message: str):
        super().__init__()
        self.calls, self.fail_on, self.message = 0, fail_on, message

    def generate(self, *args, **kwargs):
        self.calls += 1
        if self.calls in self.fail_on:
            raise ProviderError(self.message)
        return super().generate(*args, **kwargs)


def test_isolated_rate_limits_do_not_stop_the_run(tmp_path):
    """A per-minute 429 between successes costs one slot each (review finding)."""
    provider = Flaky({2, 4}, "HTTP 429")
    manifest = load_run(run(_experiment(), tmp_path, provider_override=provider))["manifest"]
    assert provider.calls == 5
    assert not manifest.get("stop_reason", "").startswith("PROVIDER_")


def test_hard_stop_categories_stop_on_first_failure(tmp_path):
    provider = FailingAfter(1, "authentication failed: unauthorized")
    manifest = load_run(run(_experiment(), tmp_path, provider_override=provider))["manifest"]
    assert provider.calls == 2
    assert manifest["stop_reason"] == "PROVIDER_AUTHENTICATION"


def test_provider_stop_on_last_budget_call_wins(tmp_path):
    provider = Flaky({4, 5}, "rate limit reached")
    manifest = load_run(run(_experiment(), tmp_path, provider_override=provider))["manifest"]
    assert provider.calls == 5
    assert manifest["stop_reason"] == "PROVIDER_RATE_LIMIT"
    assert {"code": "BUDGET_EXHAUSTED"} not in manifest["errors"]


def test_http_429_reaches_the_stop_through_the_http_provider(tmp_path, monkeypatch):
    import urllib.error

    from howldream.providers import HTTPProvider

    monkeypatch.setenv("HOWLDREAM_API_KEY", "fixture")
    provider = HTTPProvider(
        ProviderConfig(
            kind="openai_compatible", allow_remote=True, base_url="https://provider.example/v1"
        )
    )
    calls = []

    def refuse(*_args, **_kwargs):
        calls.append(1)
        raise urllib.error.HTTPError("https://provider.example/v1", 429, "x", {}, None)

    provider.opener.open = refuse
    manifest = load_run(run(_experiment(), tmp_path, provider_override=provider))["manifest"]
    assert len(calls) == 2
    assert manifest["stop_reason"] == "PROVIDER_RATE_LIMIT"


def test_session_limit_now_records_stop_reason(tmp_path):
    provider = FailingAfter(1, "session limit reached")
    manifest = load_run(run(_experiment(), tmp_path, provider_override=provider))["manifest"]
    assert provider.calls == 2
    assert manifest["stop_reason"] == "PROVIDER_SESSION_LIMIT"


def test_retryable_transient_failures_do_not_stop_the_run(tmp_path):
    provider = FailingAfter(2, "upstream returned 503 service unavailable")
    manifest = load_run(run(_experiment(), tmp_path, provider_override=provider))["manifest"]
    assert provider.calls == 5
    assert not manifest.get("stop_reason", "").startswith("PROVIDER_")


REPRESENTATIVE = {
    "AUTHENTICATION": "401 unauthorized",
    "SESSION_LIMIT": "session limit reached",
    "RATE_LIMIT": "429",
    "CANCELLED": "cancelled",
    "BUDGET_EXHAUSTED": "budget_exhausted",
}


@pytest.mark.parametrize("category", sorted(PROVIDER_STOP_CATEGORIES))
def test_stop_categories_come_from_the_public_classifier(category):
    from howl_provider_core import classify_failure

    assert classify_failure(REPRESENTATIVE[category])["category"] == category


class Sequence(MockProvider):
    """Raises the given exceptions on the listed call numbers."""

    def __init__(self, failures: dict[int, Exception]):
        super().__init__()
        self.calls, self.failures = 0, failures

    def generate(self, *args, **kwargs):
        self.calls += 1
        if self.calls in self.failures:
            raise self.failures[self.calls]
        return super().generate(*args, **kwargs)


def test_unclassified_failure_breaks_a_run_of_rate_limits(tmp_path):
    """Integration review nit: RATE_LIMIT, unknown failure, RATE_LIMIT is not two in a row."""
    provider = Sequence(
        {2: ProviderError("429"), 3: ValueError("odd adapter output"), 4: ProviderError("429")}
    )
    manifest = load_run(run(_experiment(), tmp_path, provider_override=provider))["manifest"]
    assert provider.calls == 5
    assert not manifest.get("stop_reason", "").startswith("PROVIDER_")


def test_live_runs_state_their_call_count_basis(tmp_path):
    manifest = load_run(run(_experiment(), tmp_path))["manifest"]
    assert manifest["call_count_basis"] == "attempted_calls"
