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

from howldream.store import EventStore, StoreError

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
        return f"{self.source}|{self.type}|{self.target}"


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
    def state(self) -> dict[str, Any]:
        discoveries: dict[str, dict] = {}
        relationships: dict[str, dict] = {}
        for event in self.store.events():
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
                relationships[Relationship.model_validate(data).key] = {
                    **data,
                    "seq": event["seq"],
                    "actor": event["actor"],
                }
        return {"discoveries": discoveries, "relationships": relationships}

    def get(self, discovery_id: str) -> dict:
        entry = self.state()["discoveries"].get(discovery_id)
        if entry is None:
            raise KeyError(discovery_id)
        current = entry["revisions"][-1]["discovery"]
        return {
            "discovery": current,
            "status": entry["status"],
            "revisions": len(entry["revisions"]),
            "history": entry,
        }

    # -- writes ------------------------------------------------------------------------
    def add(self, discoveries: list[Discovery], actor: str) -> dict[str, list[str]]:
        """Add or revise discoveries; identical content is a no-op (idempotent import)."""
        existing = self.state()["discoveries"]
        result: dict[str, list[str]] = {"added": [], "revised": [], "unchanged": []}
        events = []
        seen: set[str] = set()
        for discovery in discoveries:
            if discovery.id in seen:
                raise ValueError(f"duplicate id {discovery.id} in one import")
            seen.add(discovery.id)
            payload = json.loads(discovery.model_dump_json())
            prior = existing.get(discovery.id)
            if prior and prior["revisions"][-1]["discovery"] == payload:
                result["unchanged"].append(discovery.id)
                continue
            result["revised" if prior else "added"].append(discovery.id)
            events.append({"type": "discovery", "data": payload})
        if events:
            self.store.append(events, actor)
        return result

    def set_status(self, discovery_id: str, status: str, reason: str, actor: str) -> None:
        if status not in STATUSES:
            raise ValueError(f"status must be one of {STATUSES}")
        self.get(discovery_id)
        self.store.append(
            [{"type": "status", "data": {"id": discovery_id, "status": status, "reason": reason}}],
            actor,
        )

    def relate(self, relationships: list[Relationship], actor: str) -> list[str]:
        """Record relationships; both ends must exist (referential integrity)."""
        known = self.state()["discoveries"]
        events = []
        for rel in relationships:
            missing = [i for i in (rel.source, rel.target) if i not in known]
            if missing:
                raise KeyError(f"unknown discovery id(s): {', '.join(missing)}")
            if rel.source == rel.target:
                raise ValueError("a discovery cannot relate to itself")
            events.append({"type": "relationship", "data": json.loads(rel.model_dump_json())})
        self.store.append(events, actor)
        return [r.key for r in relationships]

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
        """Portable snapshot: header, current discoveries with status and revision count."""
        state = self.state()
        return {
            "schema": SCHEMA,
            "workspace": self.workspace,
            "discoveries": [
                {
                    **e["revisions"][-1]["discovery"],
                    "_status": e["status"],
                    "_revisions": len(e["revisions"]),
                }
                for _, e in sorted(state["discoveries"].items())
            ],
            "relationships": sorted(state["relationships"].values(), key=lambda r: r["seq"]),
            "verification": self.store.verify(),
        }


def parse_discoveries(payload: Any, default_origin: dict | None = None) -> list[Discovery]:
    """Accept a list or {"discoveries": [...]}; an item without origin uses default_origin."""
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
        if str(origin.get("component", "")).strip().lower() == "howldream" or origin.get(
            "generated_by_howldream"
        ):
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


def discoveries_from_run(
    run_dir: Path, domain: str, actor_component: str = "howldream"
) -> list[Discovery]:
    """Turn a native run's discovery units into candidate discoveries with exact provenance."""
    from howldream.artifacts import load_run

    run = load_run(run_dir)
    by_candidate = {c["id"]: c for c in run["baseline"] + run["candidates"]}
    units = run.get("discovery", {}).get("units", [])
    out = []
    for unit in units:
        candidate = by_candidate.get(unit["candidate_id"], {})
        execution = candidate.get("execution") or {}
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
                    observed_model=candidate.get("model")
                    if execution.get("inference_occurred")
                    else None,
                    run_id=run["manifest"]["run_id"],
                    candidate_id=unit["id"],
                    import_source=str(run_dir),
                    generated_by_howldream=bool(execution.get("inference_occurred")),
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
    add.add_argument("--actor", default="operator")
    imp = actions.add_parser("import-run", help="register a native run's idea units")
    imp.add_argument("catalog", type=Path)
    imp.add_argument("run_dir", type=Path)
    imp.add_argument("--domain", default="general")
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
    rel.add_argument("--review-state", choices=REVIEW_STATES, default="confirmed")
    rel.add_argument("--actor", default="operator")
    status = actions.add_parser("status")
    status.add_argument("catalog", type=Path)
    status.add_argument("id")
    status.add_argument("status", choices=STATUSES)
    status.add_argument("--reason", default="")
    status.add_argument("--actor", default="operator")
    exp = actions.add_parser("export")
    exp.add_argument("catalog", type=Path)
    exp.add_argument("--format", choices=("json", "jsonl"), default="json")
    exp.add_argument("--out", type=Path)
    ver = actions.add_parser("verify")
    ver.add_argument("catalog", type=Path)


def run_cli(args: Any) -> tuple[Any, int]:
    """Execute a catalog action; return (JSON-serializable result, exit code)."""
    action = args.catalog_action
    try:
        if action == "init":
            catalog = DiscoveryCatalog.create(args.catalog, args.workspace, args.description)
            return {"catalog": str(args.catalog), "workspace": catalog.workspace}, 0
        catalog = DiscoveryCatalog.open(args.catalog)
        if action == "add":
            items = parse_discoveries(json.loads(args.file.read_text()))
            return catalog.add(items, args.actor), 0
        if action == "import-run":
            items = discoveries_from_run(args.run_dir, args.domain)
            return {**catalog.add(items, "howldream import-run"), "run": str(args.run_dir)}, 0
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
                args.out.write_text(text)
                return {"out": str(args.out), "discoveries": len(data["discoveries"])}, 0
            return data if args.format == "json" else data["discoveries"], 0
        if action == "verify":
            result = catalog.store.verify()
            return result, 0 if result["valid"] else 1
    except KeyError as missing:
        raise ValueError(f"unknown discovery id: {missing.args[0]}") from None
    except StoreError as error:
        raise ValueError(str(error)) from None
    raise ValueError(f"unknown catalog action {action}")
