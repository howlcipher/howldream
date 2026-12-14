"""Novelty-directed dreaming: use what a workspace already knows to steer, not to censor.

Three policies, chosen per exploration:

* ``independent``: inject nothing. Ideas are generated without seeing earlier conclusions
  and compared with the catalog afterwards (preserves independent reasoning).
* ``catalog-aware``: add compact summaries of already explored discoveries (title and the
  start of the mechanism, bounded) to ``explored_families``, never the whole portfolio.
* ``gap-directed``: additionally point generation at regions of a user-declared space that
  the catalog covers thinly (``--dimension class=Warlock,Priest,Shaman``) and at unresolved
  open questions recorded on discoveries.

Novelty feedback: each comparison cycle can be recorded (how many candidates were new,
variants, rediscoveries, duplicates). A falling share of new ideas over consecutive cycles
is reported as diminishing returns, with a suggestion to change perspective or method rather
than repeat the same prompt. Novelty is a signal, not the objective.
"""

from __future__ import annotations

import math
from collections import Counter
from typing import Any, TypeGuard

from howldream.catalog import DiscoveryCatalog

POLICIES = ("independent", "catalog-aware", "gap-directed")
SUMMARY_CHARS = 220
MAX_FAMILIES = 80  # leaves room under ExplorationRequest.explored_families (100)
NEW_LABELS = {"new_discovery"}
FRESH_LABELS = {"new_discovery", "meaningful_variant", "substantial_evolution"}


def _matches(metadata: dict, filters: dict[str, list[str]] | None) -> bool:
    """Every filter key must be present with one of its values (list metadata: any element)."""
    for key, allowed in (filters or {}).items():
        value = metadata.get(key)
        values = value if isinstance(value, list) else [value]
        if not any(v is not None and str(v) in allowed for v in values):
            return False
    return True


def _current(
    catalog: DiscoveryCatalog, domain: str | None, filters: dict[str, list[str]] | None = None
) -> list[dict]:
    rows = []
    for entry in catalog.state()["discoveries"].values():
        d = entry["revisions"][-1]["discovery"]
        if entry["status"] == "retired" or (domain and d["domain"] != domain):
            continue
        if not _matches(d.get("metadata") or {}, filters):
            continue
        rows.append({**d, "_seq": entry["revisions"][-1]["seq"]})
    return sorted(rows, key=lambda d: d["_seq"], reverse=True)


def _summaries(
    catalog: DiscoveryCatalog,
    domain: str | None,
    limit: int,
    filters: dict[str, list[str]] | None = None,
) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for d in _current(catalog, domain, filters):
        if len(out) >= max(0, min(limit, MAX_FAMILIES)):
            break
        title = " ".join(str(d.get("title", "")).split())
        mechanism = " ".join(str(d.get("mechanism") or d.get("description") or "").split())
        text = f"{title}: {mechanism}" if title and mechanism else title or mechanism
        if text:  # empty or whitespace-only entries are skipped, never injected
            out.append((d["id"], text[:SUMMARY_CHARS]))
    return out


def families(
    catalog: DiscoveryCatalog,
    domain: str | None = None,
    limit: int = MAX_FAMILIES,
    filters: dict[str, list[str]] | None = None,
) -> list[str]:
    """Compact, most recent first summaries of explored discoveries."""
    return [text for _, text in _summaries(catalog, domain, limit, filters)]


def parse_dimensions(specs: list[str]) -> dict[str, list[str]]:
    """``key=v1,v2`` declarations of the space the user wants covered."""
    dims: dict[str, list[str]] = {}
    for spec in specs:
        key, _, values = spec.partition("=")
        options = [v.strip() for v in values.split(",") if v.strip()]
        if not key.strip() or not options:
            raise ValueError(f"dimension must look like key=v1,v2: {spec!r}")
        dims[key.strip()] = options
    return dims


def gaps(
    catalog: DiscoveryCatalog,
    domain: str | None = None,
    dimensions: dict[str, list[str]] | None = None,
    max_questions: int = 10,
    filters: dict[str, list[str]] | None = None,
) -> dict[str, Any]:
    """Coverage of declared dimensions and unresolved questions; least covered first."""
    rows = _current(catalog, domain, filters)
    coverage: dict[str, list[dict]] = {}
    for key, values in (dimensions or {}).items():
        counts: Counter[str] = Counter()
        for d in rows:
            value = d.get("metadata", {}).get(key)
            for v in value if isinstance(value, list) else [value]:
                if v is not None:  # a missing key never matches a declared value
                    counts[str(v)] += 1
        coverage[key] = sorted(
            ({"value": v, "discoveries": counts.get(v, 0)} for v in values),
            key=lambda r: r["discoveries"],
        )
    questions = []
    for d in rows:
        for question in d.get("open_questions", []):
            if str(question).strip():
                questions.append({"question": " ".join(str(question).split()), "from": d["id"]})
    return {
        "discoveries": len(rows),
        "coverage": coverage,
        "open_questions": questions[:max_questions],
    }


def directives(gap_report: dict[str, Any], per_dimension: int = 2) -> list[str]:
    """Operator-trusted constraint lines from *declared* dimensions only (no catalog text)."""
    lines = []
    for key, rows in gap_report["coverage"].items():
        thin = [r["value"] for r in rows[:per_dimension]]
        if thin:
            lines.append(
                f"Prefer ideas where {key} is {' or '.join(thin)} (least explored so far)."
            )
    return lines


def question_context(gap_report: dict[str, Any], limit: int = 3) -> list[str]:
    """Unresolved questions from catalog discoveries: untrusted context, never constraints."""
    return [
        f"Open question from {row['from']}: {row['question']}"[:1900]
        for row in gap_report["open_questions"][:limit]
    ]


def apply_policy(
    request: Any,
    catalog: DiscoveryCatalog,
    policy: str,
    domain: str | None = None,
    dimensions: dict[str, list[str]] | None = None,
    filters: dict[str, list[str]] | None = None,
) -> dict[str, Any]:
    """Mutate an ExplorationRequest per policy; return what was injected (for the record).

    ``filters`` (``{"class": ["Warlock"]}``) limits the catalog to discoveries whose metadata
    matches, so a focused exploration sees its own history rather than the most recent
    families of the whole domain.
    """
    if policy not in POLICIES:
        raise ValueError(f"novelty policy must be one of {POLICIES}")
    events = catalog.store.events()
    injected: dict[str, Any] = {
        "policy": policy,
        "families": 0,
        "family_ids": [],
        "directives": [],
        "catalog_context": 0,
        "catalog_workspace": catalog.workspace,
        "catalog_last_seq": events[-1]["seq"] if events else 0,
        "filters": filters or {},
        "warnings": [],
    }
    if policy == "independent":
        if domain or dimensions or filters:
            injected["warnings"].append(
                "independent policy ignores --catalog-domain, --catalog-filter and --dimension"
            )
        return injected
    if dimensions and policy == "catalog-aware":
        injected["warnings"].append("catalog-aware policy ignores --dimension (use gap-directed)")
    if not domain:
        injected["warnings"].append("no --catalog-domain: discoveries from every domain are used")
    room = max(0, 100 - len(request.explored_families))
    added = [
        (i, f)
        for i, f in _summaries(catalog, domain, MAX_FAMILIES, filters)
        if f not in request.explored_families
    ][:room]
    request.explored_families = [*request.explored_families, *(f for _, f in added)]
    injected["families"] = len(added)
    injected["family_ids"] = [i for i, _ in added]
    if policy == "gap-directed":
        report = gaps(catalog, domain, dimensions, filters=filters)
        lines = directives(report)
        room = max(0, 50 - len(request.constraints))
        request.constraints = [*request.constraints, *lines[:room]]
        injected["directives"] = lines[:room]
        room = max(0, 60 - len(request.catalog_context))
        context = question_context(report)[:room]
        request.catalog_context = [*request.catalog_context, *context]
        injected["catalog_context"] = len(context)
    return injected


def cycle_summary(results: list[dict]) -> dict[str, Any]:
    """Best classification per candidate from ``catalog compare`` results.

    Candidates whose comparisons all failed are ``unresolved``: they count toward neither
    share, so a comparator outage cannot look like declining novelty.
    """
    order = [
        "exact_duplicate",
        "conceptual_duplicate",
        "independent_rediscovery",
        "meaningful_variant",
        "substantial_evolution",
        "related_but_distinct",
        "new_discovery",
        "insufficient_information",
    ]
    best: Counter[str] = Counter()
    for row in results:
        labels = [c["classification"] for c in row["comparisons"]]
        resolved = [label for label in labels if label != "insufficient_information"]
        if labels and not resolved:
            best["insufficient_information"] += 1
            continue
        best[min(resolved, key=order.index) if resolved else "new_discovery"] += 1
    unresolved = best.get("insufficient_information", 0)
    judged = sum(best.values()) - unresolved
    return {
        "candidates": sum(best.values()),
        "unresolved": unresolved,
        "judged": judged,
        "by_classification": dict(best),
        "new_share": round(sum(best[k] for k in NEW_LABELS) / judged, 3) if judged else None,
        "fresh_share": round(sum(best[k] for k in FRESH_LABELS) / judged, 3) if judged else None,
    }


MIN_JUDGED_FOR_TREND = 5
UNRESOLVED_LABEL = "insufficient_information"


def _count(value: Any) -> TypeGuard[int]:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _judged_of(summary: dict) -> tuple[int | None, str | None]:
    """``(judged, invalid_reason)`` for one recorded summary.

    ``judged`` is None when it is unknown (a legacy summary with nothing to derive it from).
    A present-but-malformed value is reported as invalid, never guessed.

    Older summaries are derived to match the denominator their ``new_share`` used. Since
    7007903 that is ``candidates - unresolved`` (or ``by_classification`` without the
    unresolved label). Earlier summaries have no ``unresolved`` field and computed the share
    over every candidate, so ``judged`` is ``candidates`` (or all of ``by_classification``).
    The derivation cannot see which candidates a hand-edited or foreign summary counted, so
    a derived count that is too small can wrongly floor a cycle. That mostly hides advice, but
    it can also surface advice from an older cycle when a newer high-share one is skipped.
    """
    if "judged" in summary:
        value = summary["judged"]
        if not _count(value):
            return None, "judged is not a non-negative integer"
        return value, None
    candidates = summary.get("candidates")
    raw_by_class = summary.get("by_classification")
    by_class: dict[str, int] | None = (
        raw_by_class
        if isinstance(raw_by_class, dict) and all(_count(v) for v in raw_by_class.values())
        else None
    )
    if "unresolved" not in summary:
        if _count(candidates):
            return candidates, None
        if by_class is not None:
            return sum(by_class.values()), None
        return None, None
    unresolved = summary["unresolved"]
    if _count(candidates) and _count(unresolved) and candidates >= unresolved:
        return candidates - unresolved, None
    if by_class is not None:
        return sum(v for k, v in by_class.items() if k != UNRESOLVED_LABEL), None
    return None, None


def _share_problem(summary: dict) -> str | None:
    share = summary.get("new_share")
    if share is None:
        return None
    # Check the type first and compare ints directly: math.isfinite() raises OverflowError on
    # an int too large for a float.
    if isinstance(share, bool) or not isinstance(share, int | float):
        ok = False
    elif isinstance(share, int):
        ok = 0 <= share <= 1
    else:
        ok = math.isfinite(share) and 0 <= share <= 1
    return None if ok else "new_share is not a number between 0 and 1"


def strict_json_safe(value: Any) -> tuple[Any, bool]:
    """Copy ``value`` with non-finite floats replaced by None; True if any was replaced.

    Stored data is never changed. This only keeps emitted JSON strict (no NaN or Infinity).
    """
    if isinstance(value, float):
        return (value, False) if math.isfinite(value) else (None, True)
    if isinstance(value, dict):
        out, hit = {}, False
        for key, item in value.items():
            out[key], changed = strict_json_safe(item)
            hit = hit or changed
        return out, hit
    if isinstance(value, list):
        pairs = [strict_json_safe(item) for item in value]
        return [p[0] for p in pairs], any(p[1] for p in pairs)
    return value, False


def strict_cycles(cycles: list[dict]) -> list[dict]:
    """Cycles as emitted by ``catalog cycles``: non-finite numbers become null and the cycle
    is flagged with ``non_finite_replaced``."""
    out = []
    for cycle in cycles:
        clean, hit = strict_json_safe(cycle)
        out.append({**clean, "non_finite_replaced": True} if hit else clean)
    return out


def cycles_report(cycles: list[dict]) -> dict[str, Any]:
    """The full ``catalog cycles`` response as strict JSON.

    Non-finite numbers anywhere (raw cycles, and the label or seq copied into diagnostics)
    become null. Stored data is never changed.
    """
    report: dict[str, Any] = {"cycles": strict_cycles(cycles), **trend(cycles)}
    clean, _ = strict_json_safe(report)
    return clean


def trend(
    cycles: list[dict],
    window: int = 2,
    floor: float = 0.25,
    min_judged: int = MIN_JUDGED_FOR_TREND,
) -> dict[str, Any]:
    """Diminishing returns: the new-idea share fell for ``window`` consecutive cycles.

    A cycle that judged fewer than ``min_judged`` candidates is too small to read a share from
    (one candidate makes the share 0 or 1). It is reported in ``below_floor_cycles`` and left
    out of the shares and the advice; it is skipped, so it does not break a run of eligible
    cycles. ``judged`` is read from the summary or derived for older summaries (see
    ``_judged_of``). A cycle whose ``judged`` cannot be derived is unknown: it stays eligible
    and is counted in ``legacy_cycles_unjudged``. A malformed summary, ``judged`` or
    ``new_share`` is listed in ``invalid_cycles`` and ignored; a known below-floor count is
    still reported in ``below_floor_cycles`` even when the share is also malformed.
    ``latest_cycle_skipped`` is true when the latest recorded cycle gave no share, so the
    advice's "latest cycle with a usable share" is not the latest recorded one.
    """
    below: list[dict[str, Any]] = []
    invalid: list[dict[str, Any]] = []
    shares: list[float] = []
    legacy = 0
    contributed = False
    for cycle in cycles:
        summary = cycle.get("summary")
        label, seq = cycle.get("label"), cycle.get("seq")
        contributed = False
        if not isinstance(summary, dict):
            invalid.append({"label": label, "seq": seq, "reason": "summary is not an object"})
            continue
        judged, judged_problem = _judged_of(summary)
        share_problem = _share_problem(summary)
        problems = [p for p in (judged_problem, share_problem) if p]
        if problems:
            invalid.append({"label": label, "seq": seq, "reason": "; ".join(problems)})
        if judged_problem:
            continue
        if judged is not None and judged < min_judged:
            below.append({"label": label, "seq": seq, "judged": judged})
            continue
        if share_problem:
            continue
        legacy += judged is None
        share = summary.get("new_share")
        if share is not None:
            shares.append(share)
            contributed = True
    falling = len(shares) > window and all(shares[-i - 1] < shares[-i - 2] for i in range(window))
    low = bool(shares) and shares[-1] < floor
    advice = None
    if falling:
        advice = (
            "Diminishing returns: the share of new ideas fell for consecutive cycles with usable "
            "shares. Change perspective, methodology, provider or constraints (for example "
            "gap-directed policy or cross-pollination) rather than repeating the prompt."
        )
    elif low:
        advice = (
            "Low novelty in the latest cycle with a usable share; consider a different method "
            "or perspective."
        )
    return {
        "new_share_by_cycle": shares,
        "diminishing_returns": falling,
        "low_novelty": low,
        "advice": advice,
        "min_judged": min_judged,
        "below_floor_cycles": below,
        "invalid_cycles": invalid,
        "legacy_cycles_unjudged": legacy,
        "latest_cycle_skipped": bool(cycles) and not contributed,
        "advice_suppressed_reason": (
            f"no cycle gives a usable share from at least {min_judged} judged candidates"
            if cycles and not shares
            else None
        ),
    }
