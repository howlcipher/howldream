"""Versioned evidence registry: freshness, supersession and conflicts for grounding.

Grounding goes stale. A mission can keep feeding a model facts that a newer source has
corrected, and nothing notices. The registry records each version of a piece of evidence
(identified by ``id@hash``, with its text snapshot so historical runs stay replayable),
explicit supersession and conflict relationships, and a per-record freshness policy.

It never rewrites anything and never decides truth: a newer source is not assumed to be
more authoritative, conflicts are kept side by side, and discoveries that relied on
evidence that changed are *reported* for review, not edited. Evidence text is untrusted
data; it is passed to providers only inside the experiment's evidence field, under the
same "untrusted input" instructions as before.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

from howldream.artifacts import scrub
from howldream.evidence import EvidenceProvenance
from howldream.schema import Evidence
from howldream.store import EventStore, StoreError, write_private

SCHEMA = "howldream.evidence_registry/v1"
ID_PATTERN = r"^[a-zA-Z0-9_./-]{1,100}$"


def content_hash(text: str, facts: dict[str, str] | None = None) -> str:
    return sha256(
        json.dumps({"text": text, "facts": facts or {}}, sort_keys=True).encode()
    ).hexdigest()


class Freshness(BaseModel):
    model_config = ConfigDict(extra="forbid")

    policy: Literal["none", "until_superseded", "max_age_days"] = "until_superseded"
    max_age_days: int | None = Field(default=None, ge=1, le=36500)

    @model_validator(mode="after")
    def days_match_policy(self) -> Freshness:
        if (self.policy == "max_age_days") != (self.max_age_days is not None):
            raise ValueError("max_age_days is required with, and only with, policy max_age_days")
        return self


def parse_time(value: str) -> datetime:
    """ISO 8601; a value without a timezone is UTC."""
    parsed = datetime.fromisoformat(value)
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


class EvidenceRecord(BaseModel):
    """One version of a piece of evidence."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=ID_PATTERN)
    text: str = Field(default="", max_length=50000)
    facts: dict[str, str] = Field(default_factory=dict)
    provenance: EvidenceProvenance = Field(default_factory=EvidenceProvenance)
    retrieved_at: str
    applies_to_version: str | None = Field(default=None, max_length=200)
    domain: str = Field(default="general", max_length=120)
    scope: str = Field(default="", max_length=2000)
    freshness: Freshness = Field(default_factory=Freshness)
    limitations: list[str] = Field(default_factory=list, max_length=50)

    @field_validator("retrieved_at")
    @classmethod
    def iso_time(cls, value: str) -> str:
        try:
            parse_time(value)
        except ValueError:
            raise ValueError("retrieved_at must be an ISO 8601 date or datetime") from None
        return value

    @property
    def hash(self) -> str:
        return content_hash(self.text, self.facts)

    @property
    def ref(self) -> str:
        return f"{self.id}@{self.hash[:12]}"

    def to_evidence(self) -> Evidence:
        """The run-facing view: the existing experiment Evidence model."""
        return Evidence(id=self.id, text=self.text, facts=self.facts, provenance=self.provenance)


class UnknownEvidenceError(KeyError):
    """A referenced evidence version is not registered."""


class EvidenceRegistry:
    def __init__(self, store: EventStore):
        self.store = store

    @classmethod
    def create(cls, path: Path, workspace: str) -> EvidenceRegistry:
        return cls(EventStore.create(path, SCHEMA, {"workspace": workspace}))

    @classmethod
    def open(cls, path: Path) -> EvidenceRegistry:
        return cls(EventStore.open(path, SCHEMA))

    # -- state -------------------------------------------------------------------------
    def state(self, events: list[dict] | None = None) -> dict[str, Any]:
        versions: dict[str, dict] = {}  # ref -> record data
        latest: dict[str, str] = {}  # id -> latest registered ref
        superseded: dict[str, dict] = {}  # ref -> {"by": ref, "reason": ...}
        conflicts: dict[str, list[dict]] = {}
        for event in self.store.events() if events is None else events:
            data = event.get("data", {})
            if event.get("type") == "evidence":
                ref = data["ref"]
                versions[ref] = {
                    **data["record"],
                    **({"_redacted": True} if data.get("redacted") else {}),
                }
                latest[data["record"]["id"]] = ref
            elif event.get("type") == "supersede" and data.get("old") in versions:
                superseded[data["old"]] = {
                    "by": data["new"],
                    "reason": data.get("reason", ""),
                    "seq": event["seq"],
                }
            elif event.get("type") == "conflict":
                for a, b in ((data["a"], data["b"]), (data["b"], data["a"])):
                    conflicts.setdefault(a, []).append(
                        {"with": b, "note": data.get("note", ""), "seq": event["seq"]}
                    )
        return {
            "versions": versions,
            "latest": latest,
            "superseded": superseded,
            "conflicts": conflicts,
        }

    def resolve(self, key: str, state: dict | None = None) -> str:
        """Accept ``id`` (latest version) or ``id@hashprefix``; return the full ref."""
        state = state or self.state()
        if "@" not in key:
            if key not in state["latest"]:
                raise UnknownEvidenceError(key)
            return state["latest"][key]
        if key in state["versions"]:
            return key
        matches = sorted(r for r in state["versions"] if r.startswith(key))
        if not matches:
            raise UnknownEvidenceError(key)
        if len(matches) > 1:
            raise ValueError(f"ambiguous evidence reference {key}: {', '.join(matches)}")
        return matches[0]

    # -- writes ------------------------------------------------------------------------
    def register(self, records: list[EvidenceRecord], actor: str) -> dict[str, list[str]]:
        """Register versions; re-registering identical content is a no-op."""
        result: dict[str, list[str]] = {"registered": [], "unchanged": []}
        prepared = []
        for record in records:
            raw = json.loads(record.model_dump_json())
            data = scrub(raw)
            # Scrubbing can redact ordinary prose ("password: ..."); the stored text then no
            # longer matches the version hash, so the version cannot be replayed from here.
            redacted = (data.get("text"), data.get("facts")) != (raw.get("text"), raw.get("facts"))
            prepared.append((record.ref, data, redacted))

        def build(events: list[dict]) -> list[dict]:
            known = set(self.state(events)["versions"])
            out = []
            for ref, data, redacted in prepared:
                if ref in known:
                    result["unchanged"].append(ref)
                    continue
                known.add(ref)  # duplicates within one call are stored once
                result["registered"].append(ref)
                out.append(
                    {
                        "type": "evidence",
                        "data": {
                            "ref": ref,
                            "record": data,
                            **({"redacted": True} if redacted else {}),
                        },
                    }
                )
            return out

        self.store.transact(build, actor)
        return result

    def supersede(self, old: str, new: str, reason: str, actor: str) -> dict:
        def build(events: list[dict]) -> list[dict]:
            state = self.state(events)
            old_ref, new_ref = self.resolve(old, state), self.resolve(new, state)
            if old_ref == new_ref:
                raise ValueError("evidence cannot supersede itself")
            if old_ref in state["superseded"]:
                raise ValueError(
                    f"{old_ref} is already superseded by {state['superseded'][old_ref]['by']}"
                )
            seen, cursor = set(), new_ref
            while cursor in state["superseded"] and cursor not in seen:
                seen.add(cursor)
                cursor = state["superseded"][cursor]["by"]
                if cursor == old_ref:
                    raise ValueError("supersession would create a cycle")
            return [
                {"type": "supersede", "data": {"old": old_ref, "new": new_ref, "reason": reason}}
            ]

        stored = self.store.transact(build, actor)
        return stored[0]["data"]

    def conflict(self, a: str, b: str, note: str, actor: str) -> dict:
        def build(events: list[dict]) -> list[dict]:
            state = self.state(events)
            ra, rb = self.resolve(a, state), self.resolve(b, state)
            if ra == rb:
                raise ValueError("evidence cannot conflict with itself")
            return [{"type": "conflict", "data": {"a": ra, "b": rb, "note": note}}]

        stored = self.store.transact(build, actor)
        return stored[0]["data"]

    # -- status ------------------------------------------------------------------------
    def status(self, key: str, now: datetime | None = None, state: dict | None = None) -> dict:
        state = state or self.state()
        ref = self.resolve(key, state)
        record = state["versions"][ref]
        flags: list[str] = []
        detail: dict[str, Any] = {
            "ref": ref,
            "id": record["id"],
            "retrieved_at": record["retrieved_at"],
        }
        if ref in state["superseded"]:
            flags.append("SUPERSEDED")
            detail["superseded_by"] = state["superseded"][ref]["by"]
            detail["reason"] = state["superseded"][ref]["reason"]
        if state["latest"].get(record["id"]) != ref:
            flags.append("NEWER_VERSION_REGISTERED")
            detail["latest"] = state["latest"][record["id"]]
        if record.get("_redacted"):
            detail["redacted"] = True
        policy = record.get("freshness", {})
        if policy.get("policy") == "max_age_days" and policy.get("max_age_days"):
            current = now or datetime.now(UTC)
            current = current if current.tzinfo else current.replace(tzinfo=UTC)
            try:
                retrieved = parse_time(record["retrieved_at"])
            except (ValueError, TypeError, KeyError):
                flags.append("FRESHNESS_UNKNOWN")  # records stored before validation
            else:
                if current - retrieved > timedelta(days=policy["max_age_days"]):
                    flags.append("STALE")
        if state["conflicts"].get(ref):
            flags.append("CONFLICTED")
            detail["conflicts_with"] = [c["with"] for c in state["conflicts"][ref]]
        return {**detail, "flags": flags, "current": not flags}

    def check_evidence(self, evidence: list[Evidence], now: datetime | None = None) -> list[dict]:
        """Status of the exact evidence versions a run is about to use (by id + content)."""
        state = self.state()
        report = []
        for item in evidence:
            ref = f"{item.id}@{content_hash(item.text, item.facts)[:12]}"
            if ref not in state["versions"]:
                known = item.id in state["latest"]
                report.append(
                    {
                        "id": item.id,
                        "ref": ref,
                        "flags": ["UNREGISTERED_VERSION" if known else "UNREGISTERED"],
                        "current": False,
                        **({"latest": state["latest"][item.id]} if known else {}),
                    }
                )
                continue
            report.append(self.status(ref, now, state))
        return report

    def affected_discoveries(self, catalog: Any, now: datetime | None = None) -> list[dict]:
        """Catalog discoveries whose linked evidence version is no longer current."""
        state = self.state()
        out = []
        for entry in catalog.state()["discoveries"].values():
            discovery = entry["revisions"][-1]["discovery"]
            for link in discovery.get("evidence_refs", []):
                key = link["evidence_id"] + (
                    f"@{link['content_hash'][:12]}" if link.get("content_hash") else ""
                )
                try:
                    status = self.status(key, now, state)
                except UnknownEvidenceError:
                    status = {"ref": key, "flags": ["UNREGISTERED"], "current": False}
                if not status["current"]:
                    out.append(
                        {
                            "discovery": discovery["id"],
                            "title": discovery["title"],
                            "evidence": status,
                        }
                    )
        return out


def run_warnings(report: list[dict]) -> list[str]:
    return [f"EVIDENCE_{flag}:{row['id']}" for row in report for flag in row["flags"]]


# -- command line -------------------------------------------------------------------------
def add_cli(commands: Any) -> None:
    ev = commands.add_parser("evidence", help="versioned evidence registry")
    actions = ev.add_subparsers(dest="evidence_action", required=True)
    init = actions.add_parser("init")
    init.add_argument("registry", type=Path)
    init.add_argument("--workspace", required=True)
    reg = actions.add_parser("register", help="register versions from a JSON list of records")
    reg.add_argument("registry", type=Path)
    reg.add_argument("--file", type=Path, required=True)
    reg.add_argument("--actor", default="cli")
    sup = actions.add_parser("supersede")
    sup.add_argument("registry", type=Path)
    sup.add_argument("old")
    sup.add_argument("new")
    sup.add_argument("--reason", required=True)
    sup.add_argument("--actor", default="cli")
    con = actions.add_parser("conflict")
    con.add_argument("registry", type=Path)
    con.add_argument("a")
    con.add_argument("b")
    con.add_argument("--note", default="")
    con.add_argument("--actor", default="cli")
    st = actions.add_parser("status")
    st.add_argument("registry", type=Path)
    st.add_argument("key")
    chk = actions.add_parser("check", help="status of the evidence an experiment file uses")
    chk.add_argument("registry", type=Path)
    chk.add_argument("experiment", type=Path)
    aff = actions.add_parser("affected", help="catalog discoveries built on changed evidence")
    aff.add_argument("registry", type=Path)
    aff.add_argument("catalog", type=Path)
    snap = actions.add_parser("snapshot", help="write the Evidence list for given ids or refs")
    snap.add_argument("registry", type=Path)
    snap.add_argument("keys", nargs="+")
    snap.add_argument("--out", type=Path, required=True)
    ver = actions.add_parser("verify")
    ver.add_argument("registry", type=Path)


def run_cli(args: Any) -> tuple[Any, int]:
    action = args.evidence_action
    try:
        if action == "init":
            EvidenceRegistry.create(args.registry, args.workspace)
            return {"registry": str(args.registry)}, 0
        if action == "verify":
            result = EventStore(args.registry, SCHEMA).verify()
            return result, 0 if result["valid"] else 1
        registry = EvidenceRegistry.open(args.registry)
        if action == "register":
            raw = json.loads(args.file.read_text())
            items = raw.get("evidence") if isinstance(raw, dict) else raw
            if not isinstance(items, list):
                raise ValueError("expected a list of evidence records or {'evidence': [...]}")
            try:
                records = [EvidenceRecord.model_validate(i) for i in items]
            except ValidationError as error:
                first = error.errors()[0]
                raise ValueError(
                    f"invalid evidence record: {first['msg']} at {list(first['loc'])}"
                ) from None
            return registry.register(records, args.actor), 0
        if action == "supersede":
            return registry.supersede(args.old, args.new, args.reason, args.actor), 0
        if action == "conflict":
            return registry.conflict(args.a, args.b, args.note, args.actor), 0
        if action == "status":
            return registry.status(args.key), 0
        if action == "check":
            from howldream.schema import read_experiment

            report = registry.check_evidence(read_experiment(args.experiment).evidence)
            return {"evidence": report, "warnings": run_warnings(report)}, 1 if run_warnings(
                report
            ) else 0
        if action == "affected":
            from howldream.catalog import DiscoveryCatalog

            rows = registry.affected_discoveries(DiscoveryCatalog.open(args.catalog))
            return rows, 1 if rows else 0
        if action == "snapshot":
            state = registry.state()
            redacted = [
                k
                for k in args.keys
                if state["versions"][registry.resolve(k, state)].get("_redacted")
            ]
            if redacted:
                raise ValueError(
                    "cannot snapshot redacted versions (stored text no longer matches the "
                    f"version hash, so a run would not reproduce it): {', '.join(redacted)}"
                )
            snapshot = [
                json.loads(
                    EvidenceRecord.model_validate(
                        {
                            k2: v
                            for k2, v in state["versions"][registry.resolve(k, state)].items()
                            if not k2.startswith("_")
                        }
                    )
                    .to_evidence()
                    .model_dump_json()
                )
                for k in args.keys
            ]
            write_private(args.out, json.dumps(scrub(snapshot), indent=2) + "\n")
            return {"out": str(args.out), "evidence": len(snapshot)}, 0
    except UnknownEvidenceError as missing:
        raise ValueError(f"unknown evidence: {missing.args[0]}") from None
    except StoreError as error:
        raise ValueError(str(error)) from None
    raise ValueError(f"unknown evidence action {action}")
