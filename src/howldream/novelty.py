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

from collections import Counter
from typing import Any

from howldream.catalog import DiscoveryCatalog

POLICIES = ("independent", "catalog-aware", "gap-directed")
SUMMARY_CHARS = 220
MAX_FAMILIES = 80  # leaves room under ExplorationRequest.explored_families (100)
NEW_LABELS = {"new_discovery"}
FRESH_LABELS = {"new_discovery", "meaningful_variant", "substantial_evolution"}


def _current(catalog: DiscoveryCatalog, domain: str | None) -> list[dict]:
    rows = []
    for entry in catalog.state()["discoveries"].values():
        d = entry["revisions"][-1]["discovery"]
        if entry["status"] == "retired" or (domain and d["domain"] != domain):
            continue
        rows.append({**d, "_seq": entry["revisions"][-1]["seq"]})
    return sorted(rows, key=lambda d: d["_seq"], reverse=True)


def families(
    catalog: DiscoveryCatalog, domain: str | None = None, limit: int = MAX_FAMILIES
) -> list[str]:
    """Compact, most recent first summaries of explored discoveries."""
    out = []
    for d in _current(catalog, domain)[: max(0, min(limit, MAX_FAMILIES))]:
        mechanism = (d.get("mechanism") or d.get("description") or "").strip()
        text = f"{d['title']}: {mechanism}" if mechanism else d["title"]
        out.append(text[:SUMMARY_CHARS])
    return out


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
) -> dict[str, Any]:
    """Coverage of declared dimensions and unresolved questions; least covered first."""
    rows = _current(catalog, domain)
    coverage: dict[str, list[dict]] = {}
    for key, values in (dimensions or {}).items():
        counts = Counter(str(d.get("metadata", {}).get(key)) for d in rows)
        coverage[key] = sorted(
            ({"value": v, "discoveries": counts.get(v, 0)} for v in values),
            key=lambda r: r["discoveries"],
        )
    questions = []
    for d in rows:
        for question in d.get("open_questions", []):
            questions.append({"question": question, "from": d["id"]})
    return {
        "discoveries": len(rows),
        "coverage": coverage,
        "open_questions": questions[:max_questions],
    }


def directives(gap_report: dict[str, Any], per_dimension: int = 2) -> list[str]:
    """Constraint lines steering generation toward the thinnest regions."""
    lines = []
    for key, rows in gap_report["coverage"].items():
        thin = [r["value"] for r in rows[:per_dimension]]
        if thin:
            lines.append(
                f"Prefer ideas where {key} is {' or '.join(thin)} (least explored so far)."
            )
    for row in gap_report["open_questions"][:3]:
        lines.append(
            f"Consider exploring this unresolved question (from {row['from']}): {row['question']}"[
                :1900
            ]
        )
    return lines


def apply_policy(
    request: Any,
    catalog: DiscoveryCatalog,
    policy: str,
    domain: str | None = None,
    dimensions: dict[str, list[str]] | None = None,
) -> dict[str, Any]:
    """Mutate an ExplorationRequest per policy; return what was injected (for the record)."""
    if policy not in POLICIES:
        raise ValueError(f"novelty policy must be one of {POLICIES}")
    injected: dict[str, Any] = {"policy": policy, "families": 0, "directives": []}
    if policy == "independent":
        return injected
    room = max(0, 100 - len(request.explored_families))
    added = [f for f in families(catalog, domain) if f not in request.explored_families][:room]
    request.explored_families = [*request.explored_families, *added]
    injected["families"] = len(added)
    if policy == "gap-directed":
        lines = directives(gaps(catalog, domain, dimensions))
        room = max(0, 50 - len(request.constraints))
        request.constraints = [*request.constraints, *lines[:room]]
        injected["directives"] = lines[:room]
    return injected


def cycle_summary(results: list[dict]) -> dict[str, Any]:
    """Best classification per candidate from ``catalog compare`` results."""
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
        best[min(labels, key=order.index) if labels else "new_discovery"] += 1
    total = sum(best.values())
    return {
        "candidates": total,
        "by_classification": dict(best),
        "new_share": round(sum(best[k] for k in NEW_LABELS) / total, 3) if total else None,
        "fresh_share": round(sum(best[k] for k in FRESH_LABELS) / total, 3) if total else None,
    }


def trend(cycles: list[dict], window: int = 2, floor: float = 0.25) -> dict[str, Any]:
    """Flag diminishing returns when the new-idea share fell for ``window`` cycles in a row."""
    shares = [
        c["summary"].get("new_share") for c in cycles if c["summary"].get("new_share") is not None
    ]
    falling = len(shares) > window and all(shares[-i - 1] < shares[-i - 2] for i in range(window))
    low = bool(shares) and shares[-1] < floor
    advice = None
    if falling or low:
        advice = (
            "Diminishing returns: change perspective, methodology, provider or constraints "
            "(for example gap-directed policy or cross-pollination) rather than repeating the prompt."
        )
    return {
        "new_share_by_cycle": shares,
        "diminishing_returns": bool(falling or low),
        "advice": advice,
    }
