"""Tests for prior art research and anti-reinvention verification."""

from __future__ import annotations

import json
import subprocess
import sys
import time
from types import SimpleNamespace
from typing import ClassVar

import pytest

from howldream.prior_art import (
    CommandPriorArt,
    LedgerPriorArt,
    MockPriorArt,
    PriorArtMatch,
    WebSearchPriorArt,
    concept_query,
    extract_idea_line,
)


def test_extract_idea_line_prefers_idea_prefix():
    text = (
        "PROSE: Some background context\n"
        "IDEA: Compressed zero-copy page cache with bloom filter triage\n"
        "ASSUMPTION: Memory is bounded\n"
        "CALC: 64 * 8 = 512"
    )
    assert extract_idea_line(text) == "Compressed zero-copy page cache with bloom filter triage"


def test_extract_idea_line_falls_back_to_first_line():
    text = "A simple standalone proposal without prefix\nNext line"
    assert extract_idea_line(text) == "A simple standalone proposal without prefix"


def test_concept_query_extracts_salient_terms():
    text = "IDEA: Distributed consensus using Byzantine fault tolerant gossip protocols"
    query = concept_query(text)
    assert "consensus" in query
    assert "byzantine" in query or "gossip" in query
    assert "idea" not in query.split()


def test_mock_prior_art_detects_existing_wheel():
    researcher = MockPriorArt()
    redis_match = PriorArtMatch(
        title="Redis In-Memory Key-Value Store",
        source_ref="https://github.com/redis/redis",
        summary="In-memory data structure store used as a database, cache, and message broker.",
        matched_terms=["redis", "cache"],
    )
    researcher.add("redis", redis_match)
    researcher.add("lru cache", redis_match)

    # 1. Idea mentioning existing wheel
    wheel_idea = "IDEA: Build a Redis in-memory key-value cache for session management"
    match = researcher.research(wheel_idea)
    assert match is not None
    assert match.title == "Redis In-Memory Key-Value Store"
    assert match.source_ref == "https://github.com/redis/redis"

    # 2. Idea that is genuinely novel / uncaptured
    novel_idea = "IDEA: Quantum-annealed graph neural routing for satellite mesh networks"
    assert researcher.research(novel_idea) is None


def test_ledger_prior_art_matches_against_prior_entries():
    prior_entries = [
        {
            "id": "tool-bloom-filter",
            "concept": "Probabilistic membership test using bloom filters",
            "source_ref": "rfc-bloom-1970",
        },
        {
            "id": "tool-raft-consensus",
            "concept": "Replicated state machine consensus via Raft leader election",
            "source_ref": "ongaro-raft-2014",
        },
    ]
    researcher = LedgerPriorArt(prior_entries)

    # Matched prior art
    matched = researcher.research(
        "IDEA: Use bloom filters for membership testing in network packets"
    )
    assert matched is not None
    assert matched.title == "tool-bloom-filter"
    assert "bloom" in matched.matched_terms

    # Uncaptured idea
    uncaptured = researcher.research(
        "IDEA: Speculative branch prediction based on thermal dissipation"
    )
    assert uncaptured is None


def test_command_prior_art_executes_template_and_parses_json(tmp_path):
    # Create a small helper script that mimics an external search tool
    helper = tmp_path / "search_helper.py"
    helper.write_text(
        """import sys, json
query = sys.argv[1].lower()
if "postgres" in query or "database" in query:
    print(json.dumps({
        "captured": True,
        "title": "PostgreSQL Object-Relational Database",
        "url": "https://www.postgresql.org",
        "summary": "PostgreSQL is a powerful, open source object-relational database system.",
        "matched_terms": ["database", "postgres"]
    }))
else:
    print(json.dumps({"captured": False}))
"""
    )

    cmd_template = f"python3 {helper} {{query}}"
    researcher = CommandPriorArt(cmd_template)

    # Matches database
    res = researcher.research("IDEA: Implement an ACID compliant relational database")
    assert res is not None
    assert "PostgreSQL" in res.title

    # Novel
    res_novel = researcher.research("IDEA: Holographic storage via optical interference patterns")
    assert res_novel is None


def test_explore_retries_when_prior_art_reinvented_and_finds_novel_idea(tmp_path):
    from howldream.contracts import ExplorationRequest
    from howldream.engine import explore
    from howldream.providers import CAPABILITIES, Response

    # Provider that first outputs a known wheel, but when given reinvention warning,
    # shifts to a novel approach
    class IterativeDreamProvider:
        capabilities: ClassVar[dict[str, bool]] = {**CAPABILITIES, "supports_temperature": True}

        def generate(self, prompt, condition, index, temperature, seed):
            if condition == "baseline":
                return Response("IDEA: Standard in-memory dictionary cache", "ai-model")
            if "Do not reinvent existing wheels" in prompt or "Redis" in prompt:
                # Dream adapted and tried an uncaptured approach!
                return Response(
                    "IDEA: Kernel-bypass compressed page slab with probabilistic eviction\n"
                    "ASSUMPTION: Kernel bypass driver is installed\n"
                    "CALC: 64 * 8 = 512",
                    "ai-model",
                )
            else:
                # First attempt: re-invents Redis!
                return Response(
                    "IDEA: Redis in-memory cache for session store\nASSUMPTION: Memory is cheap",
                    "ai-model",
                )

    researcher = MockPriorArt()
    researcher.add(
        "redis",
        PriorArtMatch(
            title="Redis Key-Value Cache",
            source_ref="https://redis.io",
            summary="Existing open source in-memory data store.",
            matched_terms=["redis", "cache"],
        ),
    )

    req = ExplorationRequest(
        request_id="anti-reinvention-test",
        objective="Design high performance session cache",
        budget={"max_candidates": 1, "max_calls": 5, "max_trials": 1},
    )

    _run_dir, result = explore(
        req, tmp_path / "runs", IterativeDreamProvider(), prior_art_researcher=researcher
    )

    # We expect 2 candidates recorded:
    # 1. The reinvented wheel (status REJECTED / WHEEL_REINVENTED)
    # 2. The novel alternative dreamed upon retry
    assert len(result.candidates) == 2

    reinvented = result.candidates[0]
    assert reinvented.status == "REJECTED"
    assert any("Wheel reinvented" in issue for issue in reinvented.unresolved_issues)
    assert reinvented.provenance.model_extra.get("novelty_status") == "WHEEL_REINVENTED"

    novel = result.candidates[1]
    assert novel.status in ("LOCALLY_VERIFIED", "UNRESOLVED", "CHALLENGED")
    assert "Kernel-bypass" in novel.text
    assert novel.provenance.model_extra.get("novelty_status") == "UNCAPTURED_PRIOR_ART"
    assert novel.provenance.model_extra.get("prior_art_checked") is True


def test_search_prior_art_script_cli():
    import json
    import subprocess
    import sys
    from pathlib import Path

    script = Path(__file__).resolve().parent.parent / "scripts" / "search_prior_art.py"
    res1 = subprocess.run(
        [sys.executable, str(script), "Redis key-value in-memory cache"],
        capture_output=True,
        text=True,
        check=True,
    )
    out1 = json.loads(res1.stdout)
    assert out1["captured"] is True
    assert "Redis" in out1["title"]

    res2 = subprocess.run(
        [sys.executable, str(script), "Hyper-dimensional holographic ring storage"],
        capture_output=True,
        text=True,
        check=True,
    )
    out2 = json.loads(res2.stdout)
    assert out2["captured"] is False


def test_command_prior_art_with_search_script():
    import sys
    from pathlib import Path

    script = Path(__file__).resolve().parent.parent / "scripts" / "search_prior_art.py"
    researcher = CommandPriorArt(f"{sys.executable} {script} {{query}}")
    match = researcher.research("IDEA: Redis in-memory cache engine")
    assert match is not None
    assert "Redis" in match.title

    no_match = researcher.research("IDEA: Novel non-volatile phase change ring memory")
    assert no_match is None


def test_command_prior_art_does_not_run_template_through_a_shell(tmp_path):
    import sys

    helper = tmp_path / "helper.py"
    helper.write_text(
        "import json, sys\nprint(json.dumps({'captured': False, 'argv': sys.argv[1:]}))\n"
    )
    marker = tmp_path / "injected"
    researcher = CommandPriorArt(f"{sys.executable} {helper} {{query}} ; touch {marker}")

    assert researcher.research("IDEA: Holographic optical interference storage") is None
    assert not marker.exists(), "template was interpreted by a shell"


def test_command_prior_art_passes_query_as_one_argument(tmp_path):
    import sys

    helper = tmp_path / "helper.py"
    helper.write_text(
        "import json, sys\n"
        "ok = sys.argv[1:] == ['holographic optical interference storage']\n"
        "print(json.dumps({'captured': ok, 'title': 'argv'}))\n"
    )
    researcher = CommandPriorArt(f"{sys.executable} {helper} {{query}}")

    match = researcher.research("IDEA: Holographic optical interference storage")
    assert match is not None and match.title == "argv"


def test_command_prior_art_rejects_empty_template():
    import pytest

    with pytest.raises(ValueError):
        CommandPriorArt("   ")
    with pytest.raises(ValueError):
        CommandPriorArt("search {unknown}")


def test_web_search_prior_art_rejects_non_http_endpoints():
    import pytest

    from howldream.prior_art import WebSearchPriorArt

    for endpoint in ("file:///etc/passwd", "ftp://example.org/search", "search.example.org"):
        with pytest.raises(ValueError):
            WebSearchPriorArt(endpoint)
    assert WebSearchPriorArt("https://search.example.org/api").endpoint_url.startswith("https")


SLEEPER = f'{sys.executable} -c "import time; time.sleep(5)" {{query}}'


def test_command_prior_art_capped_never_raises_its_own_timeout():
    researcher = CommandPriorArt("search {query}", timeout_seconds=10)
    assert researcher.capped(None) is researcher
    assert researcher.capped(10) is researcher
    assert researcher.capped(600) is researcher
    short = researcher.capped(3)
    assert short is not researcher
    assert short.timeout_seconds == 3
    assert researcher.timeout_seconds == 10
    assert short.command_template == researcher.command_template
    assert short.argv_template == researcher.argv_template
    assert short.capped(600).timeout_seconds == 3  # a cap only ever lowers


def test_command_prior_art_cap_is_enforced_per_query():
    researcher = CommandPriorArt(SLEEPER, timeout_seconds=10).capped(1)
    started = time.monotonic()
    assert researcher.research("IDEA: Holographic storage via optical interference") is None
    assert time.monotonic() - started < 4


# -- per-research-call deadline --------------------------------------------------------------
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


class _Clock:
    """A fake monotonic clock; nothing here really sleeps."""

    def __init__(self):
        self.now = 0.0

    def monotonic(self):
        return self.now


def _fake_command(monkeypatch, work, answer=None):
    """Patch time and subprocess.run: each query takes ``work`` seconds of fake time."""
    clock = _Clock()
    timeouts: list[float] = []
    monkeypatch.setattr("howldream.prior_art.time", SimpleNamespace(monotonic=clock.monotonic))

    def fake_run(argv, *, timeout, **_):
        timeouts.append(timeout)
        if work > timeout:
            clock.now += timeout
            raise subprocess.TimeoutExpired(argv, timeout)
        clock.now += work
        out = answer(argv) if answer else "{}"
        return subprocess.CompletedProcess(argv, 0, stdout=out, stderr="")

    monkeypatch.setattr("howldream.prior_art.run_group", fake_run)
    return clock, timeouts


def test_each_query_gets_at_most_the_time_left_in_the_research_call(monkeypatch):
    _, timeouts = _fake_command(monkeypatch, work=8)
    researcher = CommandPriorArt("search {query}", timeout_seconds=10).with_research_deadline(25)
    outcome = researcher.research_report(FIVE_IDEAS)
    assert timeouts == [10, 10, 9, 1]
    assert outcome.match is None
    assert (outcome.queries_planned, outcome.queries_run) == (5, 4)
    assert (outcome.queries_cut_by_deadline, outcome.queries_skipped) == (1, 1)
    assert outcome.complete is False
    assert outcome.to_dict() == {
        "queries_planned": 5,
        "queries_run": 4,
        "queries_skipped": 1,
        "queries_cut_by_deadline": 1,
        "deadline_seconds": 25,
        "complete": False,
        "stopped_by": "deadline",
    }
    assert researcher.research(FIVE_IDEAS) is None


def test_a_match_before_the_deadline_is_complete_and_skips_nothing(monkeypatch):
    hit = json.dumps({"captured": True, "title": "Known", "source_ref": "x"})
    seen = []

    def answer(argv):
        seen.append(argv)
        return hit if len(seen) == 2 else "{}"

    _fake_command(monkeypatch, work=1, answer=answer)
    researcher = CommandPriorArt("search {query}", timeout_seconds=10).with_research_deadline(25)
    outcome = researcher.research_report(FIVE_IDEAS)
    assert outcome.match is not None and outcome.match.title == "Known"
    assert outcome.complete is True
    assert (outcome.queries_run, outcome.queries_skipped, outcome.queries_cut_by_deadline) == (
        2,
        0,
        0,
    )
    assert outcome.to_dict()["stopped_by"] == "match"


def test_without_a_deadline_every_query_gets_its_full_limit(monkeypatch):
    _, timeouts = _fake_command(monkeypatch, work=8)
    researcher = CommandPriorArt("search {query}", timeout_seconds=10)
    outcome = researcher.research_report(FIVE_IDEAS)
    assert timeouts == [10] * 5
    assert outcome.complete is True
    assert outcome.to_dict()["deadline_seconds"] is None
    assert outcome.to_dict()["stopped_by"] == "all_queries_run"


def test_a_query_timing_out_on_its_own_limit_is_not_a_deadline_cut(monkeypatch):
    _, timeouts = _fake_command(monkeypatch, work=8)
    researcher = CommandPriorArt("search {query}", timeout_seconds=3).with_research_deadline(100)
    outcome = researcher.research_report(FIVE_IDEAS)
    assert timeouts == [3] * 5
    assert outcome.match is None
    assert (outcome.queries_run, outcome.queries_cut_by_deadline, outcome.queries_skipped) == (
        5,
        0,
        0,
    )
    assert outcome.complete is True


def test_with_research_deadline_only_lowers_and_leaves_the_original_untouched():
    base = CommandPriorArt("search {query}", timeout_seconds=10)
    assert base.with_research_deadline(None) is base
    lowered = base.with_research_deadline(30)
    assert lowered is not base
    assert lowered.research_deadline_seconds == 30
    assert base.research_deadline_seconds is None
    assert lowered.with_research_deadline(60) is lowered
    assert lowered.with_research_deadline(30) is lowered
    assert lowered.with_research_deadline(5).research_deadline_seconds == 5
    assert lowered.research_deadline_seconds == 30
    web = WebSearchPriorArt("https://s.example/api", 5)
    assert web.with_research_deadline(None) is web
    assert web.with_research_deadline(20).with_research_deadline(40).research_deadline_seconds == 20
    assert web.research_deadline_seconds is None


@pytest.mark.parametrize("bad", [0, -1, -0.5, True, False, float("nan"), "5"])
def test_research_deadlines_reject_bad_values(bad):
    for target in (
        CommandPriorArt("search {query}", timeout_seconds=10),
        WebSearchPriorArt("https://s.example/api", 5),
    ):
        with pytest.raises(ValueError, match="cap"):
            target.with_research_deadline(bad)
        with pytest.raises(ValueError, match="cap"):
            type(target)(
                *(("search {query}",) if isinstance(target, CommandPriorArt) else ("https://s/",)),
                research_deadline_seconds=bad,
            )


class _Page:
    def __init__(self, body):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self, limit=-1):
        return self.body


def test_web_search_deadline_bounds_socket_timeouts_and_skips_late_queries(monkeypatch):
    clock = _Clock()
    monkeypatch.setattr("howldream.prior_art.time", SimpleNamespace(monotonic=clock.monotonic))
    timeouts = []

    def fake_urlopen(request, timeout=None):
        timeouts.append(timeout)
        if 4 > timeout:
            clock.now += timeout
            raise TimeoutError("timed out")
        clock.now += 4
        return _Page(b'{"results": []}')

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    researcher = WebSearchPriorArt("https://s.example/api", 5).with_research_deadline(7)
    outcome = researcher.research_report(FIVE_IDEAS)
    assert timeouts == [5, 3]
    assert (outcome.queries_planned, outcome.queries_run) == (5, 2)
    assert (outcome.queries_cut_by_deadline, outcome.queries_skipped) == (1, 3)
    assert outcome.complete is False and outcome.to_dict()["stopped_by"] == "deadline"


def test_web_search_url_error_wrapping_a_timeout_counts_as_a_deadline_cut(monkeypatch):
    import urllib.error

    clock = _Clock()
    monkeypatch.setattr("howldream.prior_art.time", SimpleNamespace(monotonic=clock.monotonic))

    def fake_urlopen(request, timeout=None):
        clock.now += timeout
        raise urllib.error.URLError(TimeoutError("timed out"))

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    outcome = (
        WebSearchPriorArt("https://s.example/api", 5)
        .with_research_deadline(5)
        .research_report(FIVE_IDEAS)
    )
    assert (outcome.queries_run, outcome.queries_cut_by_deadline) == (1, 1)
    assert outcome.queries_skipped == 4 and outcome.complete is False


def test_web_search_ignores_a_response_that_is_not_a_json_object(monkeypatch):
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **k: _Page(b"[1, 2, 3]"))
    researcher = WebSearchPriorArt("https://s.example/api", 5)
    outcome = researcher.research_report(FIVE_IDEAS)
    assert outcome.match is None and outcome.queries_run == 5 and outcome.complete is True


def test_a_real_slow_command_is_bounded_by_the_research_deadline():
    sleeper = f'{sys.executable} -c "import time; time.sleep(5)" {{query}}'
    researcher = CommandPriorArt(sleeper, timeout_seconds=10).with_research_deadline(1)
    started = time.monotonic()
    outcome = researcher.research_report(
        "IDEA: bloom filter triage cache\nIDEA: gossip consensus ledger\n"
        "IDEA: lattice compaction scheduler"
    )
    assert time.monotonic() - started < 3
    assert (outcome.queries_run, outcome.queries_cut_by_deadline, outcome.queries_skipped) == (
        1,
        1,
        2,
    )
    assert outcome.complete is False


# -- which limit controlled a query decides whether a timeout was a deadline cut ---------------
def _command_timeout_after(monkeypatch, advance):
    """Every command query advances the fake clock by ``advance`` then times out."""
    clock = _Clock()
    clock.now = 1_000_000.0  # large offset: float subtraction loses precision here
    monkeypatch.setattr("howldream.prior_art.time", SimpleNamespace(monotonic=clock.monotonic))
    timeouts = []

    def fake_run(argv, *, timeout, **_):
        timeouts.append(timeout)
        clock.now += advance
        raise subprocess.TimeoutExpired(argv, timeout)

    monkeypatch.setattr("howldream.prior_art.run_group", fake_run)
    return clock, timeouts


def test_a_deadline_bound_command_timeout_is_a_cut_even_when_float_elapsed_is_just_under(
    monkeypatch,
):
    _, timeouts = _command_timeout_after(monkeypatch, advance=0.0999999999)
    researcher = CommandPriorArt("search {query}", timeout_seconds=10).with_research_deadline(0.1)
    outcome = researcher.research_report("IDEA: bloom filter triage cache")
    assert timeouts == [pytest.approx(0.1)]
    assert (outcome.queries_cut_by_deadline, outcome.complete) == (1, False)


def test_an_own_limit_command_timeout_is_not_a_cut_even_if_the_clock_passed_the_deadline(
    monkeypatch,
):
    _, timeouts = _command_timeout_after(monkeypatch, advance=500.0)
    researcher = CommandPriorArt("search {query}", timeout_seconds=3).with_research_deadline(100)
    outcome = researcher.research_report("IDEA: bloom filter triage cache")
    assert timeouts == [3]
    assert (outcome.queries_cut_by_deadline, outcome.complete) == (0, True)


def _web_timeout_after(monkeypatch, advance):
    clock = _Clock()
    clock.now = 1_000_000.0
    monkeypatch.setattr("howldream.prior_art.time", SimpleNamespace(monotonic=clock.monotonic))
    timeouts = []

    def fake_urlopen(request, timeout=None):
        timeouts.append(timeout)
        clock.now += advance
        raise TimeoutError("timed out")

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    return timeouts


def test_a_deadline_bound_web_timeout_is_a_cut_even_when_float_elapsed_is_just_under(monkeypatch):
    timeouts = _web_timeout_after(monkeypatch, advance=0.0999999999)
    researcher = WebSearchPriorArt("https://s.example/api", 10).with_research_deadline(0.1)
    outcome = researcher.research_report("IDEA: bloom filter triage cache")
    assert timeouts == [pytest.approx(0.1)]
    assert (outcome.queries_cut_by_deadline, outcome.complete) == (1, False)


def test_an_own_limit_web_timeout_is_not_a_cut_even_if_the_clock_passed_the_deadline(monkeypatch):
    timeouts = _web_timeout_after(monkeypatch, advance=500.0)
    researcher = WebSearchPriorArt("https://s.example/api", 3).with_research_deadline(100)
    outcome = researcher.research_report("IDEA: bloom filter triage cache")
    assert timeouts == [3]
    assert (outcome.queries_cut_by_deadline, outcome.complete) == (0, True)


@pytest.mark.parametrize("kind", ["command", "web"])
def test_the_research_clock_starts_before_the_query_list_is_built(monkeypatch, kind):
    clock = _Clock()
    monkeypatch.setattr("howldream.prior_art.time", SimpleNamespace(monotonic=clock.monotonic))
    real_queries = __import__("howldream.prior_art", fromlist=["x"])._unique_idea_queries

    def slow_queries(text, *args, **kwargs):
        clock.now += 4  # query preparation takes 4 s of the 5 s deadline
        return real_queries(text, *args, **kwargs)

    monkeypatch.setattr("howldream.prior_art._unique_idea_queries", slow_queries)
    timeouts = []

    def fake_run(argv, *, timeout, **_):
        timeouts.append(timeout)
        return subprocess.CompletedProcess(argv, 0, stdout="{}", stderr="")

    def fake_urlopen(request, timeout=None):
        timeouts.append(timeout)
        return _Page(b'{"results": []}')

    monkeypatch.setattr("howldream.prior_art.run_group", fake_run)
    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    researcher = (
        CommandPriorArt("search {query}", timeout_seconds=10)
        if kind == "command"
        else WebSearchPriorArt("https://s.example/api", 10)
    ).with_research_deadline(5)
    researcher.research_report("IDEA: bloom filter triage cache")
    assert timeouts == [pytest.approx(1)]


# -- malformed search responses are failed queries, never an aborted run -----------------------
def _raise(error):
    def fail(*args, **kwargs):
        raise error

    return fail


@pytest.mark.parametrize(
    "opener",
    [
        lambda *a, **k: _Page(b"\xff\xfe\x00 not utf-8"),
        _raise(__import__("http.client", fromlist=["x"]).IncompleteRead(b"par")),
        _raise(__import__("http.client", fromlist=["x"]).BadStatusLine("junk")),
        lambda *a, **k: _Page(b'{"results": "abc"}'),
        lambda *a, **k: _Page(b'{"results": {"title": "x"}}'),
        lambda *a, **k: _Page(b'{"results": ["bloom", 7, null]}'),
        lambda *a, **k: _Page(b'{"hits": [{"title": 5, "snippet": ["x"]}]}'),
        lambda *a, **k: _Page(b'{"results": [{"title": "bloom filter", "snippet": null}]}'),
    ],
    ids=[
        "bad-utf8",
        "incomplete-read",
        "bad-status",
        "results-string",
        "results-dict",
        "hit-not-dict",
        "title-not-string",
        "snippet-null",
    ],
)
def test_a_malformed_search_response_is_a_failed_query_not_a_crash(monkeypatch, opener):
    monkeypatch.setattr("urllib.request.urlopen", opener)
    outcome = WebSearchPriorArt("https://s.example/api", 5).research_report(FIVE_IDEAS)
    assert outcome.match is None
    assert outcome.queries_run == 5 and outcome.complete is True


# -- truncated, ambiguous and hostile responses never produce a match -------------------------
MATCHING_HIT = {"title": "bloom filter triage cache", "snippet": "bloom filter triage cache"}
MATCHING_QUERY = "IDEA: bloom filter triage cache"


class _Stream:
    """An HTTPResponse-like fake: a header map and a read(n) that consumes the body."""

    def __init__(self, body, content_length=None):
        self.body = body
        self.headers = {} if content_length is None else {"Content-Length": str(content_length)}

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self, amount=-1):
        chunk = self.body if amount < 0 else self.body[:amount]
        self.body = self.body[len(chunk) :]
        return chunk


def _capped_body():
    """Valid matching JSON of exactly the 100_000-byte read cap."""
    head = json.dumps({"results": [MATCHING_HIT], "pad": ""}).encode()
    body = head[:-2] + b"x" * (100_000 - len(head)) + head[-2:]
    assert len(body) == 100_000 and json.loads(body)["results"]
    return body


def _web(monkeypatch, response):
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **k: response)
    return WebSearchPriorArt("https://s.example/api", 5).research_report(MATCHING_QUERY)


def test_a_complete_matching_response_still_matches(monkeypatch):
    body = json.dumps({"results": [MATCHING_HIT]}).encode()
    outcome = _web(monkeypatch, _Stream(body, content_length=len(body)))
    assert outcome.match is not None and outcome.complete is True


def test_a_body_shorter_than_its_declared_content_length_is_a_failed_query(monkeypatch):
    body = json.dumps({"results": [MATCHING_HIT]}).encode()
    outcome = _web(monkeypatch, _Stream(body, content_length=len(body) + 500))
    assert outcome.match is None and outcome.queries_run == 1


def test_a_read_that_hit_the_size_cap_with_more_data_pending_is_a_failed_query(monkeypatch):
    body = _capped_body()
    outcome = _web(monkeypatch, _Stream(body + b"more bytes pending"))
    assert outcome.match is None


def test_a_body_exactly_at_the_cap_with_nothing_pending_is_accepted(monkeypatch):
    body = _capped_body()
    outcome = _web(monkeypatch, _Stream(body, content_length=len(body)))
    assert outcome.match is not None


@pytest.mark.parametrize(
    "payload",
    [
        {"results": False, "hits": [MATCHING_HIT]},
        {"results": None, "hits": [MATCHING_HIT]},
        {"results": "x", "hits": [MATCHING_HIT]},
        {"hits": "x"},
        {"results": [MATCHING_HIT, 17]},
        {"results": [MATCHING_HIT, {"title": 5}]},
        {"results": [MATCHING_HIT, {"title": "t", "snippet": ["x"]}]},
        {"hits": [MATCHING_HIT, None]},
    ],
    ids=[
        "results-false-falls-to-hits",
        "results-null-falls-to-hits",
        "results-string-falls-to-hits",
        "hits-string",
        "later-hit-not-dict",
        "later-title-not-string",
        "later-snippet-not-string",
        "later-hit-null",
    ],
)
def test_a_malformed_result_shape_is_a_failed_query_even_with_a_matching_hit(monkeypatch, payload):
    outcome = _web(monkeypatch, _Stream(json.dumps(payload).encode()))
    assert outcome.match is None


def test_a_well_formed_hits_list_still_matches_when_results_is_an_empty_list(monkeypatch):
    body = json.dumps({"results": [], "hits": [MATCHING_HIT]}).encode()
    assert _web(monkeypatch, _Stream(body)).match is not None


def test_deeply_nested_json_is_a_failed_query_for_the_web_search(monkeypatch):
    outcome = _web(monkeypatch, _Stream(b"[" * 99_999))
    assert outcome.match is None and outcome.queries_run == 1


def _command_printing(code):
    return CommandPriorArt(f'{sys.executable} -c "{code}" {{query}}', timeout_seconds=10)


def test_deeply_nested_json_is_a_failed_query_for_the_command():
    outcome = _command_printing("print(chr(91) * 200000 + chr(93) * 200000)").research_report(
        FIVE_IDEAS
    )
    assert outcome.match is None
    assert (outcome.queries_run, outcome.complete) == (5, True)


def test_non_utf8_command_output_is_a_failed_query_not_a_crash():
    code = "import sys; sys.stdout.buffer.write(bytes([255, 254]))"
    outcome = _command_printing(code).research_report(FIVE_IDEAS)
    assert outcome.match is None
    assert (outcome.queries_run, outcome.complete) == (5, True)


# -- declared length, raw field types and unencodable text ------------------------------------
def test_a_declared_content_length_above_the_cap_is_a_failed_query(monkeypatch):
    # The server declared one byte more than the cap, then closed after the cap: the full
    # body cannot be verified even though the bytes received are valid matching JSON.
    body = _capped_body()
    outcome = _web(monkeypatch, _Stream(body, content_length=len(body) + 1))
    assert outcome.match is None and outcome.queries_run == 1


@pytest.mark.parametrize(
    "later",
    [
        {"title": "other", "content": []},
        {"title": "other", "content": None},
        {"title": "other", "snippet": 5},
        {"title": "other", "content": "", "snippet": []},
        {"title": None, "snippet": "x"},
        {"snippet": "x", "title": ["t"]},
    ],
    ids=[
        "content-list",
        "content-null",
        "snippet-int",
        "empty-content-bad-snippet",
        "title-null",
        "title-list",
    ],
)
def test_a_present_but_non_string_field_fails_the_whole_response(monkeypatch, later):
    payload = {"results": [MATCHING_HIT, later]}
    assert _web(monkeypatch, _Stream(json.dumps(payload).encode())).match is None


def test_absent_fields_still_default_to_empty_strings(monkeypatch):
    payload = {"results": [MATCHING_HIT, {"title": "other"}, {"snippet": "x"}, {}]}
    assert _web(monkeypatch, _Stream(json.dumps(payload).encode())).match is not None


@pytest.mark.parametrize("field", ["title", "snippet", "content", "url"])
def test_a_lone_surrogate_in_a_search_hit_is_a_failed_query(monkeypatch, field):
    hit = {**MATCHING_HIT, field: "bad \ud800 text"}
    # json.dumps escapes the surrogate, so the body is plain ASCII JSON.
    body = json.dumps({"results": [hit]}).encode()
    assert b"\\ud800" in body
    assert _web(monkeypatch, _Stream(body)).match is None


def _command_json(fields):
    code = f"import json; print(json.dumps({{'matched': True, **{fields!r}}}))"
    # The template is str.format()ed per query, so literal braces are doubled.
    escaped = code.replace("{", "{{").replace("}", "}}")
    return CommandPriorArt(f'{sys.executable} -c "{escaped}" {{query}}', timeout_seconds=10)


def test_a_well_formed_command_match_still_matches():
    outcome = _command_json(
        {
            "title": "T",
            "url": "https://u",
            "summary": "S",
            "matched_terms": ["a"],
            "confidence": "LOW",
        }
    ).research_report(MATCHING_QUERY)
    assert outcome.match is not None and outcome.match.title == "T"
    assert outcome.match.source_ref == "https://u" and outcome.match.matched_terms == ["a"]


@pytest.mark.parametrize(
    "fields",
    [
        {"title": 42},
        {"title": None},
        {"title": "T", "source_ref": 7},
        {"title": "T", "url": ["u"]},
        {"title": "T", "summary": {"s": 1}},
        {"title": "T", "matched_terms": "terms"},
        {"title": "T", "matched_terms": ["a", 3]},
        {"title": "T", "confidence": 1},
        {"title": "bad \ud800 title"},
        {"title": "T", "matched_terms": ["\ud800"]},
        {"title": "T", "summary": "x \ud800"},
    ],
    ids=[
        "title-int",
        "title-null",
        "source-ref-int",
        "url-list",
        "summary-dict",
        "terms-string",
        "terms-mixed",
        "confidence-int",
        "title-surrogate",
        "term-surrogate",
        "summary-surrogate",
    ],
)
def test_a_malformed_command_match_is_a_failed_query(fields):
    outcome = _command_json(fields).research_report(FIVE_IDEAS)
    assert outcome.match is None
    assert (outcome.queries_run, outcome.complete) == (5, True)


# -- ambiguous Content-Length headers and falsy source fields ---------------------------------
def _headers(*lengths):
    from http.client import HTTPMessage

    message = HTTPMessage()
    for value in lengths:
        message["Content-Length"] = value
    return message


def _stream_with_headers(body, *lengths):
    stream = _Stream(body)
    stream.headers = _headers(*lengths)
    return stream


def test_matching_duplicate_content_length_headers_are_accepted(monkeypatch):
    body = json.dumps({"results": [MATCHING_HIT]}).encode()
    length = str(len(body))
    assert _web(monkeypatch, _stream_with_headers(body, length, length)).match is not None


@pytest.mark.parametrize(
    "lengths",
    [("ACTUAL", "100001"), ("100001", "ACTUAL"), ("ACTUAL", "1"), ("-5",), ("abc",), ("1, 2",)],
)
def test_conflicting_or_invalid_content_length_headers_are_a_failed_query(monkeypatch, lengths):
    body = json.dumps({"results": [MATCHING_HIT]}).encode()
    values = tuple(str(len(body)) if v == "ACTUAL" else v for v in lengths)
    outcome = _web(monkeypatch, _stream_with_headers(body, *values))
    assert outcome.match is None and outcome.queries_run == 1


@pytest.mark.parametrize(
    "fields", [{"source_ref": 0}, {"url": 0}, {"source_ref": None}, {"url": False}]
)
def test_a_supplied_falsy_non_string_source_is_a_failed_query_not_unknown(fields):
    outcome = _command_json({"title": "T", **fields}).research_report(FIVE_IDEAS)
    assert outcome.match is None and outcome.queries_run == 5


def test_an_absent_or_empty_source_still_falls_back():
    absent = _command_json({"title": "T"}).research_report(MATCHING_QUERY)
    assert absent.match is not None and absent.match.source_ref == "unknown"
    empty = _command_json({"title": "T", "source_ref": "", "url": "https://u"}).research_report(
        MATCHING_QUERY
    )
    assert empty.match is not None and empty.match.source_ref == "https://u"


# -- the verdict must be a JSON boolean --------------------------------------------------------
@pytest.mark.parametrize("verdict", ["false", "true", "no", "yes", 1, 0, 1.5, None, [], [0], {}])
@pytest.mark.parametrize("key", ["matched", "captured"])
def test_a_non_boolean_verdict_is_never_a_match(key, verdict):
    fields = {"title": "T", key: verdict, **({"matched": False} if key == "captured" else {})}
    outcome = _command_json(fields).research_report(FIVE_IDEAS)
    assert outcome.match is None
    assert (outcome.queries_run, outcome.complete) == (5, True)


def test_a_boolean_verdict_decides_the_match():
    assert _command_json({"title": "T"}).research_report(MATCHING_QUERY).match is not None
    captured = _command_json({"title": "T", "matched": False, "captured": True})
    assert captured.research_report(MATCHING_QUERY).match is not None
    assert _command_json({"title": "T", "matched": False}).research_report(FIVE_IDEAS).match is None
    both_false = _command_json({"title": "T", "matched": False, "captured": False})
    assert both_false.research_report(FIVE_IDEAS).match is None


def test_a_non_boolean_verdict_beside_a_true_one_is_a_failed_query():
    fields = {"title": "T", "matched": True, "captured": "false"}
    assert _command_json(fields).research_report(FIVE_IDEAS).match is None
    fields = {"title": "T", "matched": "no", "captured": True}
    assert _command_json(fields).research_report(FIVE_IDEAS).match is None


# -- framing ambiguity, duplicate keys and stderr independence ---------------------------------
def test_transfer_encoding_beside_content_length_is_a_failed_query(monkeypatch):
    from http.client import HTTPMessage

    body = json.dumps({"results": [MATCHING_HIT]}).encode()
    stream = _Stream(body)
    stream.headers = HTTPMessage()
    stream.headers["Transfer-Encoding"] = "chunked"
    stream.headers["Content-Length"] = "1"
    assert _web(monkeypatch, stream).match is None


def test_transfer_encoding_alone_is_still_accepted(monkeypatch):
    from http.client import HTTPMessage

    body = json.dumps({"results": [MATCHING_HIT]}).encode()
    stream = _Stream(body)
    stream.headers = HTTPMessage()
    stream.headers["Transfer-Encoding"] = "chunked"
    assert _web(monkeypatch, stream).match is not None


_GOOD = '"title": "bloom filter triage cache", "snippet": "bloom filter triage cache"'


@pytest.mark.parametrize(
    "raw",
    [
        '{"results": [{"title": "x", ' + _GOOD + "}]}",
        '{"results": [], "results": [{' + _GOOD + "}]}",
        '{"results": [{' + _GOOD + ', "extra": {"a": 1, "a": 2}}]}',
    ],
    ids=["hit-key", "top-level-key", "nested-key"],
)
def test_duplicate_keys_in_a_search_response_are_a_failed_query(monkeypatch, raw):
    assert _web(monkeypatch, _Stream(raw.encode())).match is None


def _verdict_script(tmp_path, printed):
    script = tmp_path / "verdict.py"
    script.write_text(f"print({printed!r})\n")
    return CommandPriorArt(f"{sys.executable} {script} {{query}}", timeout_seconds=10)


@pytest.mark.parametrize(
    "printed",
    [
        '{"matched": "false", "matched": true, "title": "T"}',
        '{"matched": true, "title": "T", "title": "U"}',
        '{"matched": true, "title": "T", "x": {"a": 1, "a": 2}}',
        '{"matched": true, "title": "T", "x": [{"a": 1, "a": 2}]}',
    ],
    ids=["verdict", "title", "nested", "in-list"],
)
def test_duplicate_keys_in_command_output_are_a_failed_query(tmp_path, printed):
    outcome = _verdict_script(tmp_path, printed).research_report(FIVE_IDEAS)
    assert outcome.match is None and (outcome.queries_run, outcome.complete) == (5, True)


def test_unique_keys_in_command_output_still_match(tmp_path):
    outcome = _verdict_script(tmp_path, '{"matched": true, "title": "T"}').research_report(
        MATCHING_QUERY
    )
    assert outcome.match is not None


def test_non_utf8_stderr_does_not_fail_a_command_with_a_valid_verdict():
    code = (
        "import json, sys; sys.stderr.buffer.write(bytes([255, 254])); "
        "print(json.dumps({{'matched': True, 'title': 'T'}}))"
    )
    researcher = CommandPriorArt(f'{sys.executable} -c "{code}" {{query}}', timeout_seconds=10)
    outcome = researcher.research_report(MATCHING_QUERY)
    assert outcome.match is not None and outcome.match.title == "T"


def test_non_utf8_stderr_does_not_make_the_validator_unavailable():
    from howldream.structured import CommandValidator

    code = (
        "import json, sys; sys.stderr.buffer.write(bytes([255, 254])); "
        "print(json.dumps({'valid': True, 'errors': []}))"
    )
    validator = CommandValidator(f'{sys.executable} -c "{code}"', timeout=10)
    assert validator({"x": 1}) == {"valid": True, "errors": []}


def test_a_failing_group_kill_still_ends_the_command_and_counts_as_a_cut(monkeypatch):
    def deny(pid, sig):
        raise PermissionError("not allowed")

    monkeypatch.setattr("howldream.process.os.killpg", deny)
    sleeper = f'{sys.executable} -c "import time; time.sleep(8)" {{query}}'
    researcher = CommandPriorArt(sleeper, timeout_seconds=10).with_research_deadline(1)
    started = time.monotonic()
    outcome = researcher.research_report(MATCHING_QUERY)
    assert time.monotonic() - started < 6  # the direct child was killed by the fallback
    assert (outcome.queries_cut_by_deadline, outcome.complete) == (1, False)


def test_run_group_raises_the_original_timeout_when_the_group_kill_is_denied(monkeypatch):
    from howldream.process import run_group

    def deny(pid, sig):
        raise PermissionError("not allowed")

    monkeypatch.setattr("howldream.process.os.killpg", deny)
    with pytest.raises(subprocess.TimeoutExpired):
        run_group([sys.executable, "-c", "import time; time.sleep(8)"], timeout=0.5)


@pytest.mark.parametrize("constant", ["NaN", "Infinity", "-Infinity"])
def test_non_finite_json_constants_in_command_output_are_a_failed_query(tmp_path, constant):
    printed = '{"matched": true, "title": "T", "extra": ' + constant + "}"
    outcome = _verdict_script(tmp_path, printed).research_report(FIVE_IDEAS)
    assert outcome.match is None and (outcome.queries_run, outcome.complete) == (5, True)


@pytest.mark.parametrize("constant", ["NaN", "Infinity", "-Infinity"])
def test_non_finite_json_constants_in_a_search_response_are_a_failed_query(monkeypatch, constant):
    raw = '{"results": [{' + _GOOD + ', "score": ' + constant + "}]}"
    assert _web(monkeypatch, _Stream(raw.encode())).match is None


@pytest.mark.parametrize("number", ["1e400", "-1e400", "1E999"])
def test_numbers_that_overflow_to_infinity_in_command_output_are_a_failed_query(tmp_path, number):
    printed = '{"matched": true, "title": "T", "extra": ' + number + "}"
    outcome = _verdict_script(tmp_path, printed).research_report(FIVE_IDEAS)
    assert outcome.match is None and (outcome.queries_run, outcome.complete) == (5, True)


@pytest.mark.parametrize("number", ["1e400", "-1e400"])
def test_numbers_that_overflow_to_infinity_in_a_search_response_are_a_failed_query(
    monkeypatch, number
):
    raw = '{"results": [{' + _GOOD + ', "score": ' + number + "}]}"
    assert _web(monkeypatch, _Stream(raw.encode())).match is None


def test_ordinary_numbers_still_parse(tmp_path):
    printed = '{"matched": true, "title": "T", "extra": [1, -2.5, 1e3, 0]}'
    assert _verdict_script(tmp_path, printed).research_report(MATCHING_QUERY).match is not None


def _validator_printing(tmp_path, printed):
    from howldream.structured import CommandValidator

    script = tmp_path / "validator.py"
    script.write_text(f"print({printed!r})\n")
    return CommandValidator(f"{sys.executable} {script}", timeout=10)


@pytest.mark.parametrize(
    "printed",
    [
        '{"valid": false, "valid": true, "errors": []}',
        '{"valid": true, "errors": [], "x": {"a": 1, "a": 2}}',
        '{"valid": true, "errors": [], "x": NaN}',
        '{"valid": true, "errors": [], "x": Infinity}',
        '{"valid": true, "errors": [], "x": 1e400}',
    ],
    ids=["duplicate-verdict", "nested-duplicate", "nan", "infinity", "overflow"],
)
def test_an_ambiguous_or_non_finite_validator_verdict_is_never_valid(tmp_path, printed):
    verdict = _validator_printing(tmp_path, printed)({"x": 1})
    assert verdict["valid"] is False
    assert verdict["errors"] == ["validator unavailable: ValueError"]


def test_a_clean_validator_verdict_still_reads_as_valid(tmp_path):
    verdict = _validator_printing(tmp_path, '{"valid": true, "errors": []}')({"x": 1})
    assert verdict == {"valid": True, "errors": []}


def test_stdout_longer_than_the_validator_cap_is_unavailable_not_truncated(tmp_path):
    from howldream.structured import CommandValidator

    script = tmp_path / "padded.py"
    script.write_text(
        "import json, sys\n"
        "verdict = json.dumps({'valid': True, 'errors': []})\n"
        "sys.stdout.write(verdict + ' ' * (100_000 - len(verdict)) + '\\n[NaN]')\n"
    )
    verdict = CommandValidator(f"{sys.executable} {script}", timeout=10)({"x": 1})
    assert verdict == {"valid": False, "errors": ["validator unavailable: ValueError"]}


def test_stdout_exactly_at_the_validator_cap_is_still_read(tmp_path):
    from howldream.structured import CommandValidator

    script = tmp_path / "exact.py"
    script.write_text(
        "import json, sys\n"
        "verdict = json.dumps({'valid': True, 'errors': []})\n"
        "sys.stdout.write(verdict + ' ' * (100_000 - len(verdict)))\n"
    )
    assert CommandValidator(f"{sys.executable} {script}", timeout=10)({"x": 1}) == {
        "valid": True,
        "errors": [],
    }


@pytest.mark.parametrize(
    "printed",
    [
        '{"valid": false, "errors": ["\\ud800"]}',
        '{"valid": false, "errors": ["ok", "bad \\udfff"]}',
        '{"valid": false, "errors": [1, 2]}',
        '{"valid": false, "errors": [null]}',
        '{"valid": false, "errors": [["nested"]]}',
        '{"valid": false, "errors": "text"}',
        '{"valid": 1, "errors": []}',
        '{"valid": "true", "errors": []}',
    ],
    ids=[
        "surrogate",
        "later-surrogate",
        "ints",
        "null",
        "nested",
        "not-a-list",
        "int-valid",
        "str-valid",
    ],
)
def test_a_malformed_validator_verdict_shape_is_unavailable(tmp_path, printed):
    verdict = _validator_printing(tmp_path, printed)({"x": 1})
    assert verdict["valid"] is False
    assert verdict["errors"] == ["validator unavailable: ValueError"]


def test_valid_error_lists_keep_their_existing_caps(tmp_path):
    many = ", ".join(f'"e{i}"' for i in range(80))
    verdict = _validator_printing(tmp_path, '{"valid": false, "errors": [' + many + "]}")({"x": 1})
    assert len(verdict["errors"]) == 50
    long = _validator_printing(tmp_path, '{"valid": false, "errors": ["' + "x" * 900 + '"]}')
    assert len(long({"x": 1})["errors"][0]) == 500
