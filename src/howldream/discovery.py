"""Advisory concept-normalized clustering, anchoring and compact diversity memory.

No embeddings or extra inference. Similarity is a transparent lexical heuristic,
with a small synonym map; these ratios are not calibrated semantic measurements.
"""

import re
from collections import Counter
from collections.abc import Sequence
from hashlib import sha256
from itertools import pairwise

from howldream.scoring import STOP_WORDS

ALIASES = {
    "detect": "detection",
    "detector": "detection",
    "detecting": "detection",
    "monitor": "observation",
    "monitoring": "observation",
    "observe": "observation",
    "forecast": "prediction",
    "predict": "prediction",
    "predictive": "prediction",
    "schedule": "scheduling",
    "schedules": "scheduling",
    "calendars": "scheduling",
    "tired": "fatigue",
    "exhaustion": "fatigue",
    "workloads": "workload",
    "developers": "developer",
    "engineers": "developer",
    "engineering": "developer",
    "queues": "queue",
    "tests": "test",
    "templates": "template",
    "environments": "environment",
    "signals": "signal",
    "images": "image",
    "duplicated": "duplicate",
    "misses": "miss",
    "flakiness": "flaky",
    "costs": "cost",
    "spend": "cost",
    "expenses": "cost",
}
BOILERPLATE = STOP_WORDS | {
    "build",
    "create",
    "software",
    "tool",
    "system",
    "team",
    "platform",
    "unconventional",
    "alternative",
    "propose",
    "replace",
    "treat",
    "make",
    "offer",
    "teams",
    "proposal",
    "could",
    "would",
    "should",
    "meaningful",
    "opportunities",
    "concept",
    "concepts",
    "variant",
    "variants",
    "draft",
    "phase",
    "level",
    "lvl",
    "pt",
    "pts",
    "point",
    "points",
    "cap",
    "at",
    "via",
    "vs",
    "per",
    "using",
    "within",
    "without",
    "instead",
    "across",
}


def _filtered_words(text: str) -> list[str]:
    words: list[str] = []
    for raw in re.findall(r"[a-z0-9]+", text.lower()):
        if raw.isdigit():
            continue
        norm = ALIASES.get(raw, raw)
        if raw in BOILERPLATE or norm in BOILERPLATE or norm.isdigit():
            continue
        words.append(norm)
    return words


def ordered_concept_tokens(text: str) -> list[str]:
    """Return distinct normalized concept tokens in appearance order."""
    return list(dict.fromkeys(_filtered_words(text)))


def concept_tokens(text: str) -> set[str]:
    return set(_filtered_words(text))


def leading_phrases(text: str, limit: int = 16) -> set[tuple[str, str]]:
    """Leading content phrases approximate problem families, not logical equivalence.

    Limit to 16 words to avoid joining ideas merely because their long explanations
    mention the same general topic. Generic subject terms and bare numbers cannot
    create a phrase link.
    """
    return set(pairwise(_filtered_words(text)[:limit]))


def similarity(a: str, b: str) -> float:
    return similarity_basis(a, b)[0]


def similarity_basis(a: str, b: str) -> tuple[float, str]:
    """Similarity plus which rule produced it: token_overlap, containment, phrase_link, none.

    Recording the basis lets reviewers see when clusters rest only on shared opening
    phrases, which in templated text (field labels, shared headers) can join distinct
    mechanisms.
    """
    left, right = concept_tokens(a), concept_tokens(b)
    shared = left & right
    jaccard = len(shared) / len(left | right) if left | right else 0.0
    containment = (
        len(shared) / min(len(left), len(right))
        if left and right and min(len(left), len(right)) >= 4
        else 0.0
    )
    shared_phrases = leading_phrases(a, 8) & leading_phrases(b, 8)
    phrase_words = {word for pair in shared_phrases for word in pair}
    extra_shared = len(shared - phrase_words)
    # Require >=2 independent shared tokens outside opening bigrams so a 2- or 3-word
    # prefix (e.g. race/class/framing header) never collapses otherwise unrelated ideas.
    phrase_link = (
        bool(shared_phrases) and extra_shared >= 2 and (len(shared_phrases) >= 2 or jaccard >= 0.18)
    )
    if jaccard >= 0.5:
        return jaccard, "token_overlap"
    if containment >= 0.8:
        return 0.5, "containment"
    if phrase_link:
        return 0.5, "phrase_link"
    return jaccard, "none"


def idea_units(candidates: list[dict]) -> list[dict]:
    units = []
    for candidate in candidates:
        offset = 0
        index = 0
        for line in candidate["text"].splitlines(keepends=True):
            raw_line = line.rstrip("\r\n")
            leading_len = len(raw_line) - len(raw_line.lstrip())
            stripped = raw_line[leading_len:]
            if stripped.startswith("IDEA:") and stripped[5:].strip():
                index += 1
                units.append(
                    {
                        "id": f"{candidate['id']}/idea/{index}",
                        "candidate_id": candidate["id"],
                        "text": stripped,
                        "source_span": [offset + leading_len, offset + len(raw_line)],
                        "source_hash": sha256(candidate["text"].encode()).hexdigest(),
                    }
                )
            offset += len(line)
    return units


def compact_families(candidates: list[dict]) -> list[str]:
    """Short appearance-ordered concept labels only, never full output or ledgers."""
    labels = []
    for unit in idea_units(candidates):
        label = ", ".join(ordered_concept_tokens(unit["text"])[:8])
        if label and label not in labels:
            labels.append(label)
    return labels[:100]


def analyze_discovery(
    candidates: list[dict],
    baseline: list[dict],
    objective: str,
    evidence: list[dict],
    explored_families: list[str],
    ranking_criteria: Sequence[str],
    *,
    purpose: str = "development",
) -> dict:
    units = idea_units(candidates)
    clusters: list[dict] = []
    for unit in units:
        nearest = max(
            ((*similarity_basis(unit["text"], c["representative_text"]), c) for c in clusters),
            key=lambda row: row[0],
            default=None,
        )
        match = nearest[2] if nearest and nearest[0] >= 0.5 else None
        unit["merge_basis"] = nearest[1] if match is not None and nearest else None
        if match is None:
            match = {
                "id": f"cluster-{len(clusters) + 1}",
                "representative": unit["id"],
                "representative_text": unit["text"],
                "label": ", ".join(ordered_concept_tokens(unit["text"])[:8]),
                "members": [],
            }
            clusters.append(match)
        unit.update(
            cluster=match["id"],
            representative=match["representative"],
            similar_to=match["representative"] if match["members"] else None,
            similarity_to_representative=nearest[0]
            if nearest and unit["id"] != match["representative"]
            else 1.0,
        )
        match["members"].append(unit["id"])
    # In discovery mode, evidence was intentionally withheld from generation prompts;
    # also ignore synthetic objective_context echoes so they do not double-count as evidence.
    effective_evidence = (
        []
        if purpose == "discovery"
        else [e for e in evidence if e.get("id") != "objective_context"]
    )
    source_texts = [e["text"] + " " + " ".join(e["facts"].values()) for e in effective_evidence]
    source_sentences = [
        sentence for text in source_texts for sentence in re.split(r"(?<=[.!?])\s+|\n+", text)
    ]
    context_texts = source_sentences + [objective] + explored_families
    evidence_terms = set().union(*(concept_tokens(t) for t in source_texts))
    context_terms = set().union(*(concept_tokens(t) for t in context_texts))
    counts: Counter[str] = Counter()
    for unit in units:
        terms = concept_tokens(unit["text"])
        denominator = len(terms) or 1
        unit["evidence_token_overlap"] = len(terms & evidence_terms) / denominator
        unit["context_token_overlap"] = len(terms & context_terms) / denominator
        unit["evidence_family_echo"] = (
            len(terms & evidence_terms) >= 3
            and unit["evidence_token_overlap"] >= 0.20
            and any(leading_phrases(unit["text"]) & leading_phrases(t) for t in source_sentences)
        )
        unit["context_family_echo"] = (
            len(terms & context_terms) >= 3
            and unit["context_token_overlap"] >= 0.20
            and any(leading_phrases(unit["text"]) & leading_phrases(t) for t in context_texts)
        )
        counts["evidence"] += unit["evidence_token_overlap"] >= 0.6 or unit["evidence_family_echo"]
        counts["context"] += unit["context_token_overlap"] >= 0.6 or unit["context_family_echo"]
        counts["novel"] += (
            max(
                (
                    similarity(unit["text"], t)
                    for t in context_texts + [b["text"] for b in baseline]
                ),
                default=0.0,
            )
            < 0.5
        )
    n = len(units)

    def ratio(count):
        return count / n if n else None

    summary = {
        "context_echo_ratio": ratio(counts["context"]),
        "evidence_echo_ratio": ratio(counts["evidence"]),
        "novel_concept_ratio": ratio(counts["novel"]),
        "repeated_family_ratio": ratio(n - len(clusters)),
    }
    merged = [u["merge_basis"] for u in units if u["merge_basis"]]
    summary["phrase_only_merge_ratio"] = (
        merged.count("phrase_link") / len(merged) if merged else None
    )
    warnings = ["DISCOVERY_ANCHORING_HIGH"] if n and counts["context"] / n >= 0.6 else []
    if len(merged) >= 5 and merged.count("phrase_link") / len(merged) >= 0.8:
        # Evidence: Claude Opus WoW mission, 660 of 710 phrase-linked pairs joined distinct
        # mechanisms because every idea opened with the same structured header.
        warnings.append("CLUSTER_MERGES_PHRASE_LINK_ONLY")
    ranking = []
    if ranking_criteria:
        for cluster in clusters:
            text = cluster["representative_text"]
            scores = {
                "novelty": 1 - max((similarity(text, b["text"]) for b in baseline), default=0.0),
                "objective_fit": similarity(text, objective),
            }
            selected = {k: scores[k] for k in ranking_criteria}
            ranking.append(
                {
                    "cluster": cluster["id"],
                    "representative": cluster["representative"],
                    "score": sum(selected.values()) / len(selected),
                    "criteria": selected,
                    "rationale": (
                        "Equal-weight concept-token overlap/distance; no execution authority"
                    ),
                }
            )
        ranking.sort(key=lambda row: row["score"], reverse=True)
    return {
        **summary,
        "idea_count": n,
        "cluster_count": len(clusters),
        "units": units,
        "clusters": clusters,
        "ranking": ranking,
        "warnings": warnings,
        "explored_families": [c["label"] for c in clusters],
        "method": (
            "concept_tokens_and_leading_phrases/v3; Jaccard cluster threshold 0.5 "
            "or first-8-content-word phrase link; echo coverage 0.6 or first-16-word phrase link"
        ),
        "measurement_type": "ADVISORY_HEURISTIC",
        "limitations": "Not semantic equivalence, calibrated novelty, entailment or usefulness",
    }
