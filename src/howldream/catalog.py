"""Persistent, domain-independent discovery catalog: creative knowledge that accumulates.

A catalog is one workspace (one problem space or project) stored as an append-only event
log (`howldream.store`). It records discoveries (always UNVERIFIED creative data, never
evidence), their per-discovery provenance, revisions, and typed relationships between
them. Nothing is deleted: a revision, retirement or relationship review is a new event,
so the full history stays inspectable and imports are idempotent.

Domain specifics live in ``metadata`` (free-form JSON) and ``domain``; HowlDream core
knows nothing about any particular domain.
"""

from __future__ import annotations

import json
import re
from hashlib import sha256
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from howldream.artifacts import scrub
from howldream.participation import claims_howldream, generated_by_provider
from howldream.store import EventStore, StoreError, write_private

SCHEMA = "howldream.catalog/v1"
ID_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}$"
RELATIONS = (
    "equivalent_to",
    "independent_rediscovery_of",
    "variant_of",
    "evolves",
    "combines",
    "inspired_by",
    "depends_on",
    "conflicts_with",
    "supersedes",
    "explores_question_from",
    "related_but_distinct",
)
STATUSES = ("candidate", "accepted", "retired")
REVIEW_STATES = ("proposed", "confirmed", "rejected")
SYMMETRIC = {"equivalent_to", "conflicts_with", "related_but_distinct"}


class UnknownDiscoveryError(KeyError):
    """A referenced discovery id is not in this catalog."""


TEXT_LIMIT = 20000
LIST_LIMIT = 200


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Origin(_Strict):
    """Who authored a discovery and how it reached the catalog (per discovery)."""

    component: str = Field(min_length=1, max_length=200)
    provider: str | None = Field(default=None, max_length=200)
    requested_model: str | None = Field(default=None, max_length=200)
    observed_model: str | None = Field(default=None, max_length=200)
    reasoning: str | None = Field(default=None, max_length=200)
    session: str | None = Field(default=None, max_length=200)
    run_id: str | None = Field(default=None, max_length=200)
    candidate_id: str | None = Field(default=None, max_length=300)
    agent: str | None = Field(default=None, max_length=200)
    import_source: str | None = Field(default=None, max_length=1000)
    transformations: list[str] = Field(default_factory=list, max_length=50)
    contributors: list[str] = Field(default_factory=list, max_length=50)
    generated_by_howldream: bool = False


class EvidenceLink(_Strict):
    evidence_id: str = Field(min_length=1, max_length=200)
    content_hash: str | None = Field(default=None, max_length=128)
    note: str = Field(default="", max_length=1000)


class Discovery(_Strict):
    id: str = Field(pattern=ID_PATTERN)
    domain: str = Field(default="general", min_length=1, max_length=120)
    title: str = Field(min_length=1, max_length=300)
    description: str = Field(default="", max_length=TEXT_LIMIT)
    mechanism: str = Field(default="", max_length=TEXT_LIMIT)
    objective: str = Field(default="", max_length=TEXT_LIMIT)
    entities: list[str] = Field(default_factory=list, max_length=LIST_LIMIT)
    assumptions: list[str] = Field(default_factory=list, max_length=LIST_LIMIT)
    constraints: list[str] = Field(default_factory=list, max_length=LIST_LIMIT)
    dependencies: list[str] = Field(default_factory=list, max_length=LIST_LIMIT)
    advantages: list[str] = Field(default_factory=list, max_length=LIST_LIMIT)
    tradeoffs: list[str] = Field(default_factory=list, max_length=LIST_LIMIT)
    open_questions: list[str] = Field(default_factory=list, max_length=LIST_LIMIT)
    evidence_refs: list[EvidenceLink] = Field(default_factory=list, max_length=LIST_LIMIT)
    metadata: dict[str, Any] = Field(default_factory=dict)
    origin: Origin
    trust: Literal["UNVERIFIED"] = "UNVERIFIED"

    @field_validator("metadata")
    @classmethod
    def json_metadata(cls, value: dict[str, Any]) -> dict[str, Any]:
        text = json.dumps(value)
        if len(text) > TEXT_LIMIT:
            raise ValueError("metadata too large")
        return json.loads(text)

    def content_digest(self) -> str:
        return sha256(self.model_dump_json().encode()).hexdigest()

    def text(self) -> str:
        """Concatenated descriptive text for search and lexical comparison."""
        return " ".join(
            [self.title, self.description, self.mechanism, self.objective]
            + self.entities
            + self.assumptions
            + self.advantages
        )


class Relationship(_Strict):
    source: str = Field(pattern=ID_PATTERN)
    type: Literal[RELATIONS]  # type: ignore[valid-type]
    target: str = Field(pattern=ID_PATTERN)
    rationale: str = Field(default="", max_length=4000)
    review_state: Literal[REVIEW_STATES] = "proposed"  # type: ignore[valid-type]
    comparator: dict[str, Any] | None = None

    @property
    def key(self) -> str:
        ends = (
            sorted((self.source, self.target))
            if self.type in SYMMETRIC
            else [self.source, self.target]
        )
        return f"{ends[0]}|{self.type}|{ends[1]}"


def stable_id(prefix: str, *parts: str) -> str:
    """Deterministic id from source identity, so re-imports land on the same discovery."""
    return f"{prefix}-{sha256('|'.join(parts).encode()).hexdigest()[:16]}"


class DiscoveryCatalog:
    """A workspace's discoveries and relationships, rebuilt from its event log."""

    def __init__(self, store: EventStore):
        self.store = store

    @classmethod
    def create(cls, path: Path, workspace: str, description: str = "") -> DiscoveryCatalog:
        if not re.match(ID_PATTERN, workspace):
            raise ValueError("workspace must be a simple identifier")
        return cls(
            EventStore.create(path, SCHEMA, {"workspace": workspace, "description": description})
        )

    @classmethod
    def open(cls, path: Path) -> DiscoveryCatalog:
        return cls(EventStore.open(path, SCHEMA))

    @property
    def workspace(self) -> str:
        return str(self.store.header()["metadata"]["workspace"])

    # -- state -------------------------------------------------------------------------
    def state(self, events: list[dict] | None = None) -> dict[str, Any]:
        """Current view rebuilt from the log; events naming unknown ids are reported, not fatal."""
        discoveries: dict[str, dict] = {}
        relationships: dict[str, dict] = {}
        orphans: list[int] = []
        for event in self.store.events() if events is None else events:
            kind = event.get("type")
            data = event.get("data", {})
            if kind == "discovery":
                entry = discoveries.setdefault(
                    data["id"], {"revisions": [], "status": "candidate", "status_history": []}
                )
                entry["revisions"].append(
                    {
                        "seq": event["seq"],
                        "at": event["at"],
                        "actor": event["actor"],
                        "discovery": data,
                    }
                )
            elif kind == "status":
                if data.get("id") not in discoveries:
                    orphans.append(event["seq"])
                    continue
                entry = discoveries[data["id"]]
                entry["status"] = data["status"]
                entry["status_history"].append(
                    {
                        "seq": event["seq"],
                        "status": data["status"],
                        "reason": data.get("reason", ""),
                    }
                )
            elif kind == "relationship":
                rel = Relationship.model_validate(data)
                if rel.source not in discoveries or rel.target not in discoveries:
                    orphans.append(event["seq"])
                    continue
                history = relationships.get(rel.key, {}).get("history", [])
                relationships[rel.key] = {
                    **data,
                    "seq": event["seq"],
                    "actor": event["actor"],
                    "history": [
                        *history,
                        {
                            "seq": event["seq"],
                            "review_state": data["review_state"],
                            "actor": event["actor"],
                        },
                    ],
                }
        return {
            "discoveries": discoveries,
            "relationships": relationships,
            "orphan_events": orphans,
        }

    def get(self, discovery_id: str) -> dict:
        entry = self.state()["discoveries"].get(discovery_id)
        if entry is None:
            raise UnknownDiscoveryError(discovery_id)
        current = entry["revisions"][-1]["discovery"]
        return {
            "discovery": current,
            "status": entry["status"],
            "revisions": len(entry["revisions"]),
            "history": entry,
        }

    # -- writes ------------------------------------------------------------------------
    def add(self, discoveries: list[Discovery], actor: str) -> dict[str, list[str]]:
        """Add or revise discoveries; identical content is a no-op (idempotent import).

        Comparison uses the scrubbed payload (what is stored), so content containing
        something that looks like a secret does not create a new revision on every import.
        """
        ids = [d.id for d in discoveries]
        duplicate = next((i for i in ids if ids.count(i) > 1), None)
        if duplicate:
            raise ValueError(f"duplicate id {duplicate} in one import")
        payloads = [scrub(json.loads(d.model_dump_json())) for d in discoveries]
        result: dict[str, list[str]] = {"added": [], "revised": [], "unchanged": []}

        def build(events: list[dict]) -> list[dict]:
            existing = self.state(events)["discoveries"]
            out = []
            for payload in payloads:
                prior = existing.get(payload["id"])
                if prior and prior["revisions"][-1]["discovery"] == payload:
                    result["unchanged"].append(payload["id"])
                    continue
                result["revised" if prior else "added"].append(payload["id"])
                out.append({"type": "discovery", "data": payload})
            return out

        self.store.transact(build, actor)
        return result

    def set_status(self, discovery_id: str, status: str, reason: str, actor: str) -> None:
        if status not in STATUSES:
            raise ValueError(f"status must be one of {STATUSES}")

        def build(events: list[dict]) -> list[dict]:
            if discovery_id not in self.state(events)["discoveries"]:
                raise UnknownDiscoveryError(discovery_id)
            return [
                {"type": "status", "data": {"id": discovery_id, "status": status, "reason": reason}}
            ]

        self.store.transact(build, actor)

    def relate(self, relationships: list[Relationship], actor: str) -> list[str]:
        """Record relationships; both ends must exist (referential integrity)."""
        if not relationships:
            return []
        for rel in relationships:
            if rel.source == rel.target:
                raise ValueError("a discovery cannot relate to itself")

        def build(events: list[dict]) -> list[dict]:
            known = self.state(events)["discoveries"]
            missing = sorted(
                {i for r in relationships for i in (r.source, r.target) if i not in known}
            )
            if missing:
                raise UnknownDiscoveryError(", ".join(missing))
            return [
                {"type": "relationship", "data": json.loads(r.model_dump_json())}
                for r in relationships
            ]

        self.store.transact(build, actor)
        return [r.key for r in relationships]

    def record_cycle(self, label: str, summary: dict, actor: str) -> None:
        """Record one comparison cycle's novelty summary (feedback across sessions)."""

        def build(events: list[dict]) -> list[dict]:
            if any(e.get("type") == "cycle" and e["data"].get("label") == label for e in events):
                raise ValueError(f"cycle {label!r} is already recorded")
            return [{"type": "cycle", "data": {"label": label, "summary": summary}}]

        self.store.transact(build, actor)

    def cycles(self) -> list[dict]:
        return [
            {**e["data"], "seq": e["seq"], "at": e["at"]}
            for e in self.store.events()
            if e.get("type") == "cycle"
        ]

    # -- queries -----------------------------------------------------------------------
    def search(
        self,
        query: str | None = None,
        domain: str | None = None,
        status: str | None = None,
        entity: str | None = None,
        component: str | None = None,
        model: str | None = None,
    ) -> list[dict]:
        terms = [t for t in re.findall(r"\w+", (query or "").lower()) if t]
        rows = []
        for entry in self.state()["discoveries"].values():
            d = entry["revisions"][-1]["discovery"]
            origin = d["origin"]
            if domain and d["domain"] != domain:
                continue
            if status and entry["status"] != status:
                continue
            if entity and entity.lower() not in (e.lower() for e in d["entities"]):
                continue
            if component and origin["component"] != component:
                continue
            if model and model not in (origin.get("observed_model"), origin.get("requested_model")):
                continue
            haystack = json.dumps(d, ensure_ascii=False).lower()
            if terms and not all(term in haystack for term in terms):
                continue
            rows.append(
                {
                    "id": d["id"],
                    "title": d["title"],
                    "domain": d["domain"],
                    "status": entry["status"],
                    "origin": origin["component"],
                    "model": origin.get("observed_model") or origin.get("requested_model"),
                }
            )
        return sorted(rows, key=lambda r: r["id"])

    def relationships_of(self, discovery_id: str) -> list[dict]:
        return [
            r
            for r in self.state()["relationships"].values()
            if discovery_id in (r["source"], r["target"])
        ]

    def export(self) -> dict:
        """Portable snapshot. ``discoveries`` re-imports with ``catalog add``; status,
        revision counts and relationship review history are kept alongside, not inside."""
        state = self.state()
        return {
            "schema": SCHEMA,
            "workspace": self.workspace,
            "discoveries": [
                e["revisions"][-1]["discovery"] for _, e in sorted(state["discoveries"].items())
            ],
            "status": {i: e["status"] for i, e in sorted(state["discoveries"].items())},
            "revisions": {i: len(e["revisions"]) for i, e in sorted(state["discoveries"].items())},
            "relationships": sorted(state["relationships"].values(), key=lambda r: r["seq"]),
            "orphan_events": state["orphan_events"],
            "verification": self.store.verify(),
        }


def parse_discoveries(payload: Any, default_origin: dict | None = None) -> list[Discovery]:
    """Accept a list or {"discoveries": [...]}; an item without origin uses default_origin."""
    if isinstance(payload, str):  # JSON Lines text
        payload = [json.loads(line) for line in payload.splitlines() if line.strip()]
    items = payload.get("discoveries") if isinstance(payload, dict) else payload
    if not isinstance(items, list):
        raise ValueError("expected a list of discoveries or {'discoveries': [...]}")  # noqa: TRY004
    out = []
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            raise ValueError(f"discoveries[{index}] must be an object")  # noqa: TRY004
        if "origin" not in item and default_origin:
            item = {**item, "origin": default_origin}
        raw_origin = item.get("origin")
        origin: dict = raw_origin if isinstance(raw_origin, dict) else {}
        if claims_howldream(origin.get("component")) or origin.get("generated_by_howldream"):
            raise ValueError(
                f"discoveries[{index}]: externally supplied ideas cannot claim howldream as origin"
            )
        try:
            out.append(Discovery.model_validate(item))
        except ValidationError as error:
            raise ValueError(
                f"discoveries[{index}]: {error.errors()[0]['msg']} at {error.errors()[0]['loc']}"
            ) from None
    return out


_TEXT_FIELDS = ("title", "description", "mechanism", "objective")
_LIST_FIELDS = (
    "entities",
    "assumptions",
    "constraints",
    "dependencies",
    "advantages",
    "tradeoffs",
    "open_questions",
)


RESERVED_METADATA = frozenset({"item", "condition", "domain_validation"})


def _discovery_from_item(
    entry: dict,
    domain: str,
    discovery_id: str,
    origin: Origin,
    condition: Any,
    promote: tuple[str, ...] = (),
) -> Discovery:
    """Map a structured item onto discovery fields.

    Unmapped item fields go under ``metadata["item"]``, so model output can never overwrite
    or impersonate the reserved keys HowlDream writes (``condition``, ``domain_validation``).
    """
    item = (
        entry["item"] if isinstance(entry.get("item"), dict) else {"description": entry.get("item")}
    )
    fields: dict[str, Any] = {}
    extra: dict[str, Any] = {}
    for key, value in item.items():
        if key in _TEXT_FIELDS and isinstance(value, str):
            fields[key] = value[:TEXT_LIMIT]
        elif (
            key in _LIST_FIELDS
            and isinstance(value, list)
            and all(isinstance(v, str) for v in value)
        ):
            fields[key] = value[:LIST_LIMIT]
        else:
            extra[key] = value
    metadata: dict[str, Any] = {"item": extra} if extra else {}
    for key in promote:
        # Operator-chosen fields become scope/filter keys; never reserved keys, scalars only.
        value = item.get(key)
        if key not in RESERVED_METADATA and isinstance(value, (str, int, float, bool)):
            metadata[key] = value
    metadata["condition"] = condition
    if entry.get("domain_validation") is not None:
        metadata["domain_validation"] = entry["domain_validation"]
    title = (
        fields.pop("title", None)
        or item.get("name")
        or fields.get("description", "")[:120]
        or discovery_id
    )
    return Discovery(
        id=discovery_id,
        domain=domain,
        title=str(title)[:300],
        metadata=metadata,
        origin=origin,
        **fields,
    )


def discoveries_from_run(
    run_dir: Path,
    domain: str,
    actor_component: str = "howldream",
    warnings: list[str] | None = None,
    promote: tuple[str, ...] = (),
) -> list[Discovery]:
    """Turn a native run's discovery units into candidate discoveries with exact provenance.

    ``promote`` names structured item fields to copy into top-level metadata, so they can be
    used as comparison scope keys, gap dimensions and filters (for example ``class``).
    """
    bad = sorted(set(promote) & RESERVED_METADATA)
    if bad:
        raise ValueError(f"cannot promote reserved metadata keys: {', '.join(bad)}")
    from howldream.artifacts import load_run

    run = load_run(run_dir)
    by_candidate = {c["id"]: c for c in run["baseline"] + run["candidates"]}
    units = run.get("discovery", {}).get("units", [])
    out = []
    structured_candidates = set()
    for candidate in run["baseline"] + run["candidates"]:
        items = (candidate.get("structured") or {}).get("items") or []
        if not items:
            continue
        structured_candidates.add(candidate["id"])
        execution = candidate.get("execution") or {}
        generated = generated_by_provider(execution)
        for entry in items:
            try:
                discovery = _discovery_from_item(
                    entry,
                    domain,
                    stable_id(
                        "run", run["manifest"]["run_id"], f"{candidate['id']}/item/{entry['index']}"
                    ),
                    Origin(
                        component=actor_component,
                        provider=execution.get("actual_provider")
                        or run["manifest"]["provider"].get("kind"),
                        requested_model=execution.get("requested_model")
                        or run["manifest"]["provider"].get("model"),
                        observed_model=candidate.get("model") if generated else None,
                        run_id=run["manifest"]["run_id"],
                        candidate_id=f"{candidate['id']}/item/{entry['index']}",
                        import_source=str(run_dir),
                        transformations=["structured_output"]
                        + (
                            ["structured_repair"] if candidate["structured"].get("repaired") else []
                        ),
                        generated_by_howldream=generated,
                    ),
                    candidate.get("condition"),
                    promote,
                )
            except ValueError as error:
                # One oversize or malformed item must not fail the whole import.
                if warnings is not None:
                    warnings.append(
                        f"skipped {candidate['id']}/item/{entry['index']}: {str(error)[:200]}"
                    )
                continue
            out.append(discovery)
    for unit in units:
        if unit["candidate_id"] in structured_candidates:
            continue
        candidate = by_candidate.get(unit["candidate_id"], {})
        execution = candidate.get("execution") or {}
        generated = generated_by_provider(execution)
        text = unit["text"][5:].strip() if unit["text"].startswith("IDEA:") else unit["text"]
        out.append(
            Discovery(
                id=stable_id("run", run["manifest"]["run_id"], unit["id"]),
                domain=domain,
                title=text[:120],
                description=text,
                origin=Origin(
                    component=actor_component,
                    provider=execution.get("actual_provider")
                    or run["manifest"]["provider"].get("kind"),
                    requested_model=execution.get("requested_model")
                    or run["manifest"]["provider"].get("model"),
                    observed_model=candidate.get("model") if generated else None,
                    run_id=run["manifest"]["run_id"],
                    candidate_id=unit["id"],
                    import_source=str(run_dir),
                    generated_by_howldream=generated,
                ),
                metadata={"condition": candidate.get("condition"), "cluster": unit.get("cluster")},
            )
        )
    return out


__all__ = [
    "RELATIONS",
    "Discovery",
    "DiscoveryCatalog",
    "EvidenceLink",
    "Origin",
    "Relationship",
    "StoreError",
    "discoveries_from_run",
    "parse_discoveries",
    "stable_id",
]


# -- command line -------------------------------------------------------------------------
def add_cli(commands: Any) -> None:
    """Register ``howldream catalog <action>`` on the top-level subparsers."""
    cat = commands.add_parser("catalog", help="persistent discovery catalog for a workspace")
    actions = cat.add_subparsers(dest="catalog_action", required=True)
    init = actions.add_parser("init")
    init.add_argument("catalog", type=Path)
    init.add_argument("--workspace", required=True)
    init.add_argument("--description", default="")
    add = actions.add_parser("add", help="add or revise discoveries from a JSON file")
    add.add_argument("catalog", type=Path)
    add.add_argument("--file", type=Path, required=True)
    add.add_argument("--actor", default="cli")
    imp = actions.add_parser("import-run", help="register a native run's idea units")
    imp.add_argument("catalog", type=Path)
    imp.add_argument("run_dir", type=Path)
    imp.add_argument("--domain", default="general")
    imp.add_argument(
        "--promote",
        action="append",
        default=[],
        help="copy this structured item field into metadata (scope key, dimension, filter)",
    )
    lst = actions.add_parser("list")
    lst.add_argument("catalog", type=Path)
    for name in ("query", "domain", "status", "entity", "component", "model"):
        lst.add_argument(f"--{name}")
    show = actions.add_parser("show")
    show.add_argument("catalog", type=Path)
    show.add_argument("id")
    rel = actions.add_parser("relate")
    rel.add_argument("catalog", type=Path)
    rel.add_argument("source")
    rel.add_argument("type", choices=RELATIONS)
    rel.add_argument("target")
    rel.add_argument("--rationale", default="")
    rel.add_argument("--review-state", choices=REVIEW_STATES, default="proposed")
    rel.add_argument("--actor", default="cli")
    status = actions.add_parser("status")
    status.add_argument("catalog", type=Path)
    status.add_argument("id")
    status.add_argument("status", choices=STATUSES)
    status.add_argument("--reason", default="")
    status.add_argument("--actor", default="cli")
    exp = actions.add_parser("export")
    exp.add_argument("catalog", type=Path)
    exp.add_argument("--format", choices=("json", "jsonl"), default="json")
    exp.add_argument("--out", type=Path)
    ver = actions.add_parser("verify")
    ver.add_argument("catalog", type=Path)
    cmp = actions.add_parser("compare", help="classify candidates against the catalog")
    cmp.add_argument("catalog", type=Path)
    source = cmp.add_mutually_exclusive_group(required=True)
    source.add_argument("--file", type=Path, help="JSON discoveries to compare")
    source.add_argument("--run", type=Path, help="native run directory to compare")
    cmp.add_argument(
        "--domain", default="general", help="domain for --run imports (applies to --run only)"
    )
    cmp.add_argument(
        "--promote",
        action="append",
        default=[],
        help="copy this structured item field into metadata for --run imports (e.g. a scope key)",
    )
    cmp.add_argument(
        "--comparator", choices=("structured", "lexical", "provider"), default="structured"
    )
    cmp.add_argument(
        "--scope-key", action="append", default=[], help="metadata key that must match"
    )
    cmp.add_argument("--top-k", type=int, default=3)
    cmp.add_argument(
        "--record", action="store_true", help="store candidates and proposed relationships"
    )
    cmp.add_argument("--actor", default="cli")
    cmp.add_argument(
        "--command-config", "--provider-command-config", dest="command_config", type=Path
    )
    cmp.add_argument("--allow-remote", action="store_true")
    cmp.add_argument(
        "--max-calls", type=int, default=50, help="provider call budget (checked first)"
    )
    cmp.add_argument("--cycle", help="record this comparison as a novelty cycle with this label")
    fam = actions.add_parser("families", help="compact summaries used for catalog-aware dreaming")
    fam.add_argument("catalog", type=Path)
    fam.add_argument("--domain")
    fam.add_argument("--limit", type=int, default=80)
    fam.add_argument("--filter", action="append", default=[], help="metadata key=v1,v2")
    gap = actions.add_parser("gaps", help="coverage of a declared space and open questions")
    gap.add_argument("catalog", type=Path)
    gap.add_argument("--domain")
    gap.add_argument("--dimension", action="append", default=[], help="key=v1,v2")
    gap.add_argument("--filter", action="append", default=[], help="metadata key=v1,v2")
    cyc = actions.add_parser("cycles", help="novelty per recorded cycle and diminishing returns")
    cyc.add_argument("catalog", type=Path)


def run_cli(args: Any) -> tuple[Any, int]:
    """Execute a catalog action; return (JSON-serializable result, exit code)."""
    action = args.catalog_action
    try:
        if action == "init":
            catalog = DiscoveryCatalog.create(args.catalog, args.workspace, args.description)
            return {"catalog": str(args.catalog), "workspace": catalog.workspace}, 0
        if action == "verify":
            # Report corruption instead of failing to open the catalog.
            result = EventStore(args.catalog, SCHEMA).verify()
            return result, 0 if result["valid"] else 1
        catalog = DiscoveryCatalog.open(args.catalog)
        if action == "add":
            raw = args.file.read_text()
            items = parse_discoveries(raw if args.file.suffix == ".jsonl" else json.loads(raw))
            return catalog.add(items, args.actor), 0
        if action == "import-run":
            skipped: list[str] = []
            items = discoveries_from_run(
                args.run_dir, args.domain, warnings=skipped, promote=tuple(args.promote)
            )
            result = catalog.add(items, "howldream import-run")
            return {**result, "run": str(args.run_dir), "skipped": skipped}, 0
        if action == "list":
            filters = {
                k: getattr(args, k)
                for k in ("query", "domain", "status", "entity", "component", "model")
            }
            return catalog.search(**filters), 0
        if action == "show":
            entry = catalog.get(args.id)
            return {**entry, "relationships": catalog.relationships_of(args.id)}, 0
        if action == "relate":
            rel = Relationship(
                source=args.source,
                type=args.type,
                target=args.target,
                rationale=args.rationale,
                review_state=args.review_state,
            )
            return {"recorded": catalog.relate([rel], args.actor)}, 0
        if action == "status":
            catalog.set_status(args.id, args.status, args.reason, args.actor)
            return {"id": args.id, "status": args.status}, 0
        if action == "export":
            data = catalog.export()
            if args.format == "jsonl":
                text = "".join(json.dumps(d) + "\n" for d in data["discoveries"])
            else:
                text = json.dumps(data, indent=2) + "\n"
            if args.out:
                write_private(args.out, scrub(text))
                return {"out": str(args.out), "discoveries": len(data["discoveries"])}, 0
            return data if args.format == "json" else data["discoveries"], 0
        if action == "compare":
            return _compare_cli(catalog, args), 0
        if action in {"families", "gaps", "cycles"}:
            from howldream import novelty

            if action == "families":
                filters = novelty.parse_dimensions(args.filter)
                return novelty.families(catalog, args.domain, args.limit, filters), 0
            if action == "gaps":
                report = novelty.gaps(
                    catalog,
                    args.domain,
                    novelty.parse_dimensions(args.dimension),
                    filters=novelty.parse_dimensions(args.filter),
                )
                return {**report, "directives": novelty.directives(report)}, 0
            cycles = catalog.cycles()
            return {"cycles": novelty.strict_cycles(cycles), **novelty.trend(cycles)}, 0
        if action == "verify":
            result = catalog.store.verify()
            return result, 0 if result["valid"] else 1
    except UnknownDiscoveryError as missing:
        raise ValueError(f"unknown discovery id: {missing.args[0]}") from None
    except StoreError as error:
        raise ValueError(str(error)) from None
    raise ValueError(f"unknown catalog action {action}")


def _compare_cli(catalog: DiscoveryCatalog, args: Any) -> dict:
    from howldream.comparators import (
        RELATION_FOR,
        LexicalComparator,
        ProviderComparator,
        StructuredComparator,
        compare_to_catalog,
    )

    if not 1 <= args.top_k <= 20:
        raise ValueError("--top-k must be between 1 and 20")
    cycle_label = getattr(args, "cycle", None)
    if cycle_label and any(c.get("label") == cycle_label for c in catalog.cycles()):
        # Refuse before comparing or recording anything (rechecked inside the transaction).
        raise ValueError(f"cycle {cycle_label!r} is already recorded")
    candidates = (
        parse_discoveries(
            args.file.read_text()
            if args.file.suffix == ".jsonl"
            else json.loads(args.file.read_text())
        )
        if args.file
        else discoveries_from_run(
            args.run, args.domain, promote=tuple(getattr(args, "promote", []) or [])
        )
    )
    keys = tuple(args.scope_key)
    warnings = (
        [] if keys else ["NO_SCOPE_KEY: ideas from different scopes may be proposed as equivalent"]
    )
    state = catalog.state()
    priors = [
        Discovery.model_validate(e["revisions"][-1]["discovery"])
        for e in state["discoveries"].values()
        if e["status"] != "retired"
    ]
    prefilter = None
    comparator: Any
    if args.comparator == "structured":
        comparator = StructuredComparator(scope_keys=keys)
    elif args.comparator == "lexical":
        comparator = LexicalComparator()
    else:
        if not (args.command_config and args.allow_remote):
            raise ValueError("provider comparison needs --command-config and --allow-remote")
        planned = len(candidates) * min(args.top_k, len(priors) + len(candidates))
        if planned > args.max_calls:
            raise ValueError(
                f"provider comparison could need {planned} calls; --max-calls is {args.max_calls}"
            )
        from howl_provider_core import CommandConfig

        from howldream.providers import RemoteCommandProvider

        comparator = ProviderComparator(
            RemoteCommandProvider(CommandConfig.read(args.command_config)), keys
        )
        prefilter = StructuredComparator(scope_keys=keys)
    existing = set(state["relationships"])
    report = []
    relationships: dict[str, Relationship] = {}
    for candidate in candidates:
        # Earlier candidates in the same batch are priors for later ones.
        results = compare_to_catalog(candidate, priors, comparator, args.top_k, prefilter)
        priors.append(candidate)
        report.append(
            {
                "candidate": candidate.id,
                "title": candidate.title,
                "comparisons": [r.to_dict() for r in results],
            }
        )
        for r in results:
            relation = RELATION_FOR.get(r.classification)
            if not relation or r.match_id == candidate.id:
                continue
            rel = Relationship(
                source=candidate.id,
                type=relation,
                target=r.match_id,
                rationale=r.rationale[:3900],
                review_state="proposed",
                comparator={**r.comparator, "classification": r.classification, "score": r.score},
            )
            # Never re-propose a key that already exists: that would overwrite a human review.
            if rel.key not in existing and rel.key not in relationships:
                relationships[rel.key] = rel
    recorded: dict[str, Any] = {}
    if args.record:
        # Candidates are always kept, even when they look like duplicates.
        recorded = catalog.add(candidates, args.actor)
        recorded["proposed_relationships"] = catalog.relate(
            list(relationships.values()), args.actor
        )
    calls = getattr(comparator, "calls", 0)
    cycle = None
    if getattr(args, "cycle", None):
        from howldream.novelty import cycle_summary

        cycle = cycle_summary(report)
        catalog.record_cycle(args.cycle, cycle, args.actor)
        if not args.record:
            warnings.append(
                "CYCLE_WITHOUT_RECORD: candidates were not added, so the next cycle cannot see them"
            )
    return {
        "cycle": cycle,
        "comparator": args.comparator,
        "provider_calls": calls,
        "warnings": warnings,
        "results": report,
        "recorded": recorded,
    }
