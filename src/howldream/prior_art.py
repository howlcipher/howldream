"""Prior art research and anti-reinvention verification for HowlDream.

Dream must not re-invent the wheel. When an idea is proposed, it is researched
against known prior art (internet search hooks, tool ledgers, literature indices).
If the idea is already captured, Dream marks it as WHEEL_REINVENTED, adds the family
to its memory, and redreams to find an uncaptured, unique alternative.
"""

from __future__ import annotations

import copy
import http.client
import json
import re
import shlex
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from typing import Any, Protocol

from howldream.discovery import concept_tokens
from howldream.process import run_group
from howldream.scoring import STOP_WORDS
from howldream.timeouts import check_cap

# Queries one research call may run; also the default for _unique_idea_queries.
MAX_RESEARCH_QUERIES = 25


@dataclass(frozen=True)
class PriorArtMatch:
    """A matched pre-existing piece of software, library, patent, or publication."""

    title: str
    source_ref: str
    summary: str
    matched_terms: list[str]
    confidence: str = "HIGH"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class PriorArtResearch:
    """What one research call did: the match, if any, and whether it looked everywhere.

    A call that stopped at its deadline without a match did not show the idea is novel, so
    ``complete`` is False. The record carries counts only, never query text or timings.
    """

    match: PriorArtMatch | None
    queries_planned: int
    queries_run: int
    queries_skipped: int
    queries_cut_by_deadline: int
    deadline_seconds: float | None

    @property
    def complete(self) -> bool:
        return self.match is not None or (
            self.queries_skipped == 0 and self.queries_cut_by_deadline == 0
        )

    def to_dict(self) -> dict[str, Any]:
        stopped_by = (
            "match"
            if self.match is not None
            else "all_queries_run"
            if self.complete
            else "deadline"
        )
        return {
            "queries_planned": self.queries_planned,
            "queries_run": self.queries_run,
            "queries_skipped": self.queries_skipped,
            "queries_cut_by_deadline": self.queries_cut_by_deadline,
            "deadline_seconds": self.deadline_seconds,
            "complete": self.complete,
            "stopped_by": stopped_by,
        }


class PriorArtResearcher(Protocol):
    """Protocol for checking whether a proposed idea is already captured in prior art."""

    def research(self, text: str, objective: str = "") -> PriorArtMatch | None:
        """Return PriorArtMatch if the idea is already known/captured; None if novel/uncaptured."""
        ...


def extract_idea_line(text: str) -> str:
    """Extract the primary speculative proposition from candidate text."""
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("IDEA:"):
            return line[5:].strip()
    return text.strip().splitlines()[0] if text.strip() else ""


def extract_idea_lines(text: str) -> list[str]:
    """Extract distinct IDEA propositions from multi-idea output, falling back to line one."""
    ideas: list[str] = []
    seen: set[str] = set()
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("IDEA:"):
            prop = stripped[5:].strip()
            if prop and prop not in seen:
                seen.add(prop)
                ideas.append(prop)
    if ideas:
        return ideas
    fallback = extract_idea_line(text)
    return [fallback] if fallback else []


def _query_from_idea(idea: str) -> str:
    raw_tokens = concept_tokens(idea)
    words = [w.lower() for w in re.findall(r"[a-zA-Z0-9_-]+", idea) if w.lower() in raw_tokens]
    if not words:
        words = [
            w.lower() for w in re.findall(r"[a-zA-Z0-9_-]+", idea) if w.lower() not in STOP_WORDS
        ]
    return " ".join(words[:8])


def concept_query(text: str) -> str:
    """Extract a concise search query representing the core technical concept."""
    return _query_from_idea(extract_idea_line(text))


def _unique_idea_queries(text: str, limit: int = MAX_RESEARCH_QUERIES) -> list[str]:
    queries: list[str] = []
    for idea in extract_idea_lines(text)[:limit]:
        query = _query_from_idea(idea)
        if query and query not in queries:
            queries.append(query)
    return queries


class MockPriorArt:
    """Deterministic fixture-backed researcher for reproducible tests and CI."""

    def __init__(self, database: dict[str, PriorArtMatch] | None = None):
        self.database: dict[str, PriorArtMatch] = database or {}
        self.queries_received: list[str] = []

    def add(self, keyword_or_phrase: str, match: PriorArtMatch) -> None:
        self.database[keyword_or_phrase.lower()] = match

    def research(self, text: str, objective: str = "") -> PriorArtMatch | None:
        ideas = extract_idea_lines(text)
        queries = [q for q in (_query_from_idea(idea).lower() for idea in ideas) if q]
        if not queries and text.strip():
            queries = [""]
        for query in queries:
            self.queries_received.append(query)
        ideas_lower = [i.lower() for i in ideas]
        has_idea_prefix = any(line.strip().startswith("IDEA:") for line in text.splitlines())
        full_text = text.lower()
        for key, match in self.database.items():
            if (
                any(key in q for q in queries)
                or any(key in i for i in ideas_lower)
                or (not has_idea_prefix and key in full_text)
            ):
                return match
        return None


class LedgerPriorArt:
    """Matches candidate concepts against an established AttributionLedger or tool catalog."""

    def __init__(self, prior_entries: list[dict[str, Any]]):
        self.prior_entries = prior_entries

    def research(self, text: str, objective: str = "") -> PriorArtMatch | None:
        """Return the known concept an idea contains most of, if it contains most of one.

        An entry matches when the idea shares at least two of its concept tokens and they
        cover at least half of the entry, or when a one-token entry (a tool or product
        name) appears in the idea. Among matches, the entry sharing the most tokens wins,
        then the higher coverage, then the earlier IDEA line and ledger entry. Matching is
        lexical: no stemming or synonyms beyond the discovery alias map.
        """
        best: tuple[int, float, dict, str, set[str]] | None = None
        for idea in extract_idea_lines(text):
            idea_tokens = concept_tokens(idea)
            if not idea_tokens:
                continue
            for entry in self.prior_entries:
                concept = entry.get("concept") or entry.get("text") or entry.get("title") or ""
                entry_tokens = concept_tokens(concept)
                intersection = idea_tokens & entry_tokens
                if not entry_tokens or not intersection:
                    continue
                coverage = len(intersection) / len(entry_tokens)
                single_name = len(entry_tokens) == 1
                if not single_name and (len(intersection) < 2 or coverage < 0.5):
                    continue
                if best is None or (len(intersection), coverage) > (best[0], best[1]):
                    best = (len(intersection), coverage, entry, concept, intersection)
        if best is None:
            return None
        _, _, entry, concept, intersection = best
        return PriorArtMatch(
            title=entry.get("id") or concept[:80],
            source_ref=entry.get("source_ref") or "local_ledger",
            summary=concept,
            matched_terms=sorted(intersection),
            confidence="MEDIUM",
        )


class CommandPriorArt:
    """Executes a bounded external search/research command to inspect prior art.

    The template is split into arguments with shell rules and run without a shell, so
    pipes, redirects and separators in it are passed literally rather than interpreted.
    ``{query}`` (or ``{raw_query}``) is replaced inside its argument, and the query is
    always passed as part of a single argument.

    ``timeout_seconds`` limits each query. ``research_deadline_seconds`` (optional) limits
    one whole research call: each query then gets the smaller of its own limit and the time
    left, and queries still waiting when it passes are skipped.
    """

    def __init__(
        self,
        command_template: str,
        timeout_seconds: float = 10.0,
        research_deadline_seconds: float | None = None,
    ):
        self.argv_template = shlex.split(command_template)
        if not self.argv_template:
            raise ValueError("prior art command template is empty")
        try:
            for part in self.argv_template:
                part.format(query="", raw_query="")
        except (IndexError, KeyError, ValueError) as exc:
            raise ValueError(f"prior art command template is invalid: {exc}") from exc
        if research_deadline_seconds is not None:
            check_cap(research_deadline_seconds)
        self.command_template = command_template
        self.timeout_seconds = timeout_seconds
        self.research_deadline_seconds = research_deadline_seconds

    def capped(self, seconds: float | None) -> CommandPriorArt:
        """A copy limited to min(own timeout, seconds) per query; self when unchanged."""
        if seconds is None:
            return self
        check_cap(seconds)
        if seconds >= self.timeout_seconds:
            return self
        clone = copy.copy(self)
        clone.timeout_seconds = seconds
        return clone

    def with_research_deadline(self, seconds: float | None) -> CommandPriorArt:
        """A copy whose research call is limited to min(own deadline, seconds); self if lower."""
        return _lowered_deadline(self, seconds)

    def research(self, text: str, objective: str = "") -> PriorArtMatch | None:
        return self.research_report(text, objective).match

    def research_report(self, text: str, objective: str = "") -> PriorArtResearch:
        # The research clock starts here, before the query list is built.
        started = time.monotonic()
        queries = _unique_idea_queries(text)
        deadline = self.research_deadline_seconds
        run = skipped = cut = 0
        for position, query in enumerate(queries):
            argv = [part.format(query=query, raw_query=query) for part in self.argv_template]
            limit = self.timeout_seconds
            deadline_bound = False
            if deadline is not None:
                # Time left is computed immediately before dispatch. Which limit controls
                # this query is decided now, so a timeout is classified without comparing
                # clock readings afterwards.
                remaining = deadline - (time.monotonic() - started)
                if remaining <= 0:
                    skipped = len(queries) - position
                    break
                deadline_bound = remaining <= limit
                limit = min(limit, remaining)
            run += 1
            try:
                res = run_group(argv, timeout=limit)
                if res.returncode != 0 or not res.stdout.strip():
                    continue
                data = _strict_loads(res.stdout)
                if isinstance(data, dict) and _verdict(data):
                    match = _command_match(data, query)
                    if match is None:
                        continue  # fields of the wrong type: a failed query
                    return PriorArtResearch(match, len(queries), run, 0, 0, deadline)
            except subprocess.TimeoutExpired:
                if deadline_bound:
                    cut += 1
            except (ValueError, RecursionError, OSError):
                # Undecodable or non-JSON output (UnicodeDecodeError and JSONDecodeError are
                # ValueErrors), absurdly deep nesting, or a launch failure: a failed query.
                continue
        return PriorArtResearch(None, len(queries), run, skipped, cut, deadline)


class WebSearchPriorArt:
    """Web search researcher querying an operator-configured HTTP(S) search endpoint.

    Only ``http`` and ``https`` endpoints are accepted. It does not block private or
    loopback addresses; the operator chooses the endpoint.

    ``research_deadline_seconds`` (optional) limits one research call, checked between
    queries: no query starts after it, and each request's socket timeout is the smaller of
    the per-query limit and the time left. urllib applies that timeout to each socket
    operation and not to DNS resolution, so a slow endpoint can still overrun it.
    """

    def __init__(
        self,
        endpoint_url: str,
        timeout_seconds: float = 5.0,
        research_deadline_seconds: float | None = None,
    ):
        parsed = urllib.parse.urlsplit(endpoint_url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ValueError(f"prior art endpoint must be an http(s) URL: {endpoint_url!r}")
        if research_deadline_seconds is not None:
            check_cap(research_deadline_seconds)
        self.endpoint_url = endpoint_url
        self.timeout_seconds = timeout_seconds
        self.research_deadline_seconds = research_deadline_seconds

    def capped(self, seconds: float | None) -> WebSearchPriorArt:
        """A copy limited to min(own timeout, seconds); self when unchanged.

        urllib applies the timeout to each socket operation (connect, every read), not to
        a whole request, so a slow endpoint can still take longer than this value.
        """
        if seconds is None:
            return self
        check_cap(seconds)
        if seconds >= self.timeout_seconds:
            return self
        clone = copy.copy(self)
        clone.timeout_seconds = seconds
        return clone

    def with_research_deadline(self, seconds: float | None) -> WebSearchPriorArt:
        """A copy whose research call is limited to min(own deadline, seconds); self if lower."""
        return _lowered_deadline(self, seconds)

    def research(self, text: str, objective: str = "") -> PriorArtMatch | None:
        return self.research_report(text, objective).match

    def research_report(self, text: str, objective: str = "") -> PriorArtResearch:
        # The research clock starts here, before the query list is built.
        started = time.monotonic()
        queries = _unique_idea_queries(text)
        deadline = self.research_deadline_seconds
        run = skipped = cut = 0
        for position, query in enumerate(queries):
            url = f"{self.endpoint_url}?q={urllib.parse.quote(query)}&format=json"
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": (
                        "HowlDream-PriorArt/0.4.5 (+https://github.com/howlcipher/howldream)"
                    ),
                    "Accept": "application/json",
                },
            )
            limit = self.timeout_seconds
            deadline_bound = False
            if deadline is not None:
                remaining = deadline - (time.monotonic() - started)
                if remaining <= 0:
                    skipped = len(queries) - position
                    break
                deadline_bound = remaining <= limit
                limit = min(limit, remaining)
            run += 1
            try:
                # Scheme is restricted to http(s) in __init__.
                with urllib.request.urlopen(req, timeout=limit) as resp:  # nosec B310
                    body = _read_whole_body(resp)
                match = self._match(_strict_loads(body.decode("utf-8")), query)
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                if deadline_bound and _is_timeout(exc):
                    cut += 1
                continue
            except (ValueError, RecursionError, http.client.HTTPException):
                # Undecodable or truncated body, bad JSON, absurd nesting, a malformed status
                # line: a failed query, never an aborted run.
                continue
            if match is not None:
                return PriorArtResearch(match, len(queries), run, 0, 0, deadline)
        return PriorArtResearch(None, len(queries), run, skipped, cut, deadline)

    def _match(self, data: Any, query: str) -> PriorArtMatch | None:
        """The first matching hit; a response of an unexpected shape is a failed query.

        Every hit is validated before any is evaluated, so a malformed response never
        matches, and a present but non-list ``results`` does not fall through to ``hits``.
        """
        if not isinstance(data, dict):
            return None
        results = data.get("results", [])
        if results == []:
            results = data.get("hits", [])
        if not isinstance(results, list):
            return None
        hits: list[tuple[dict[str, Any], str, str]] = []
        for hit in results:
            if not isinstance(hit, dict):
                return None
            # Raw fields are validated before any default applies: a present key must be
            # encodable text, only an absent key may default.
            if not all(_text(hit[k]) for k in ("title", "content", "snippet", "url") if k in hit):
                return None
            title = hit.get("title", "")
            snippet = hit.get("content") or hit.get("snippet", "")
            hits.append((hit, title, snippet))
        q_terms = set(query.lower().split())
        for hit, title, snippet in hits[:5]:
            hit_tokens = set(re.findall(r"[a-z0-9]+", (title + " " + snippet).lower()))
            common = q_terms & hit_tokens
            if len(common) >= max(2, len(q_terms) // 2):
                source = hit.get("url")
                return PriorArtMatch(
                    title=title[:120],
                    source_ref=source if isinstance(source, str) else self.endpoint_url,
                    summary=snippet[:250],
                    matched_terms=sorted(common),
                    confidence="MEDIUM",
                )
        return None


MAX_RESPONSE_BYTES = 100_000


def _no_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    keys = [key for key, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate key in JSON object")
    return dict(pairs)


def _reject_constant(name: str) -> Any:
    raise ValueError(f"non-finite JSON constant {name} is not valid JSON")


def _strict_loads(text: str) -> Any:
    """json.loads that refuses an object with a duplicate key, at any depth.

    Parsers disagree on which duplicate wins, so a verdict such as
    ``{"matched": "false", "matched": true}`` is ambiguous and is a failed query. NaN and
    the infinities are not JSON either.
    """
    return json.loads(text, object_pairs_hook=_no_duplicate_keys, parse_constant=_reject_constant)


def _header_values(headers: Any, name: str) -> list[str]:
    if hasattr(headers, "get_all"):
        return [str(v) for v in (headers.get_all(name) or [])]
    single = headers.get(name)
    return [] if single is None else [str(single)]


def _declared_length(headers: Any) -> int | None:
    """The one declared Content-Length, None when absent; ambiguity or junk is an error."""
    if headers is None:
        return None
    values = _header_values(headers, "Content-Length")
    if not values:
        return None
    if _header_values(headers, "Transfer-Encoding"):
        raise ValueError("Transfer-Encoding beside Content-Length is ambiguous framing")
    texts = {v.strip() for v in values}
    if len(texts) != 1 or not re.fullmatch(r"[0-9]+", next(iter(texts))):
        raise ValueError("ambiguous or invalid Content-Length")
    return int(next(iter(texts)))


def _text(value: Any) -> bool:
    """True for a string that can be stored as UTF-8 (no lone surrogates)."""
    if not isinstance(value, str):
        return False
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def _verdict(data: dict[str, Any]) -> bool:
    """True only when a verdict field is the JSON boolean true and none is a non-boolean.

    ``captured`` and ``matched`` must each be a boolean when present; "false", 1 or [0] are
    not verdicts, so they are a failed query rather than a match.
    """
    for key in ("captured", "matched"):
        if key in data and not isinstance(data[key], bool):
            return False
    return data.get("captured") is True or data.get("matched") is True


def _command_match(data: dict[str, Any], query: str) -> PriorArtMatch | None:
    """A match from a command's JSON verdict, or None when a field has the wrong type."""
    # A supplied source key must be valid text before any fallback applies; only an absent
    # (or empty-string) one may fall back.
    for key in ("source_ref", "url"):
        if key in data and not _text(data[key]):
            return None
    source = data.get("source_ref") or data.get("url", "unknown")
    terms = data.get("matched_terms", query.split())
    fields = (
        data.get("title", "Prior Art"),
        source,
        data.get("summary", ""),
        data.get("confidence", "HIGH"),
    )
    if not all(_text(f) for f in fields):
        return None
    if not isinstance(terms, list) or not all(_text(t) for t in terms):
        return None
    title, source_ref, summary, confidence = fields
    return PriorArtMatch(title, source_ref, summary, terms, confidence)


def _read_whole_body(resp: Any) -> bytes:
    """The response body, or an error when it is visibly truncated.

    A body shorter than its declared Content-Length, or one that filled the read cap with
    more data pending, may be cut in the middle of valid-looking JSON, so it is a failed
    query and never a match.
    """
    body = resp.read(MAX_RESPONSE_BYTES)
    expected = _declared_length(getattr(resp, "headers", None))
    if expected is not None and expected > MAX_RESPONSE_BYTES:
        raise ValueError("declared Content-Length exceeds the read cap; body cannot be verified")
    if expected is not None and len(body) < expected:
        raise ValueError("response body shorter than its declared Content-Length")
    if len(body) >= MAX_RESPONSE_BYTES and resp.read(1):
        raise ValueError("response body exceeds the read cap")
    return body


def _is_timeout(error: BaseException) -> bool:
    reason = error.reason if isinstance(error, urllib.error.URLError) else error
    return isinstance(reason, TimeoutError)


def _lowered_deadline(researcher: Any, seconds: float | None) -> Any:
    """The researcher with its research deadline lowered to ``seconds``; never raised."""
    if seconds is None:
        return researcher
    check_cap(seconds)
    current = researcher.research_deadline_seconds
    if current is not None and current <= seconds:
        return researcher
    clone = copy.copy(researcher)
    clone.research_deadline_seconds = seconds
    return clone
