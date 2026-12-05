"""Dogfood A, step 1: migrate the WoW Forever discovery history into a native catalog.

Source: the curated 162-concept catalog from the earlier missions
(``dogfood/wow-forever-claude-2026-12-02/wow_forever_discovery_catalog.json``): Hydrogen
Mission I (H1), Claude Phase A concept groups (CA), Claude published builds (C1) and the
Hydrogen Mission II partial (H2P). Deterministic, local, no provider calls. The source file is
read, never modified; its sha256 is recorded in every origin.

Origins are imports: an imported idea may not claim HowlDream as its author, even when it was
generated through a native HowlDream run, so that fact is kept in ``transformations``.
``related`` links become proposed ``related_but_distinct`` relationships for review.

Usage: python migrate_wow_catalog.py SOURCE.json CATALOG_DIR
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from howldream.catalog import DiscoveryCatalog, Relationship, parse_discoveries

DOMAIN = "wow-forever"


def _origin(concept: dict, source_ref: str) -> dict:
    model = str(concept.get("generating_provider_model") or "unknown")
    provider, _, observed = model.partition("/")
    native = "native HowlDream" in model or concept["id"].startswith("CA-")
    known = model != "unknown"
    return {
        "component": "wow-forever-history-import",
        "provider": provider.split()[0] if known and observed else None,
        "observed_model": (observed or model).split(" ")[0] if known else None,
        "session": concept.get("source_mission"),
        "candidate_id": concept["id"],
        "import_source": source_ref,
        "transformations": [
            "curated concept from an earlier mission catalog",
            *(["generated through a native HowlDream command-provider run"] if native else []),
            *(["provider/model not recorded in the source run"] if not known else []),
        ],
    }


def _discovery(concept: dict, source_ref: str) -> dict:
    talents = [str(t) for t in concept.get("essential_talents") or []][:50]
    professions = [
        str(p.get("profession")) for p in concept.get("profession_contribution") or [] if isinstance(p, dict)
    ]
    limitations = concept.get("known_limitations") or []
    return {
        "id": concept["id"],
        "domain": DOMAIN,
        "title": concept["name"],
        "mechanism": concept.get("defining_interaction") or "",
        "description": concept.get("combat_loop") or "",
        "objective": concept.get("primary_objective") or "",
        "entities": [concept.get("class") or "", concept.get("race") or "", *talents][:50],
        "dependencies": [str(concept.get("resource_engine") or "")][: 1 if concept.get("resource_engine") else 0],
        "tradeoffs": [str(x) for x in limitations][:50],
        "metadata": {
            "class": concept.get("class"),
            "race": concept.get("race"),
            "tier": concept.get("concept_tier"),
            "talent_split": concept.get("talent_split"),
            "professions": professions,
            "fingerprint": concept.get("mechanical_fingerprint"),
            "merged_sources": concept.get("merged_sources") or [],
            "source_mission": concept.get("source_mission"),
        },
        "origin": _origin(concept, source_ref),
    }


def main(source: Path, target: Path) -> dict:
    raw = source.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    data = json.loads(raw)
    source_ref = f"{source.name}@sha256:{digest}"
    concepts = data["concepts"]
    discoveries = parse_discoveries([_discovery(c, source_ref) for c in concepts])
    catalog = (
        DiscoveryCatalog.open(target)
        if (target / "events.jsonl").exists()
        else DiscoveryCatalog.create(target, "wow-forever", "WoW Forever creative build history")
    )
    added = catalog.add(discoveries, "migrate_wow_catalog")
    ids = {c["id"] for c in concepts}
    seen: set[str] = set()
    relationships = []
    for concept in concepts:
        for other in concept.get("related") or []:
            rel = Relationship(
                source=concept["id"],
                type="related_but_distinct",
                target=other,
                rationale="listed as related in the curated source catalog",
            )
            if other in ids and other != concept["id"] and rel.key not in seen:
                seen.add(rel.key)
                relationships.append(rel)
    existing = set(catalog.state()["relationships"])
    new = [r for r in relationships if r.key not in existing]
    catalog.relate(new, "migrate_wow_catalog")
    return {
        "source": str(source),
        "source_sha256": digest,
        "concepts": len(concepts),
        "added": added,
        "relationships_proposed": len(new),
        "relationships_total": len(relationships),
    }


if __name__ == "__main__":
    report = main(Path(sys.argv[1]), Path(sys.argv[2]))
    print(json.dumps({k: (v if k != "added" else {s: len(x) for s, x in v.items()}) for k, v in report.items()}, indent=2))
