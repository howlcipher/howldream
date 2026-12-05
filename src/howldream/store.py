"""Append-only, hash-chained JSON Lines event store shared by persistent registries.

One store is one directory holding ``events.jsonl`` (a header line, then events) and a
lock file. A write is a *transaction*: under an exclusive ``flock`` the writer re-reads
the current records, decides which events to add, and appends them as a single write
followed by fsync, so concurrent writers never interleave or act on stale state, and a
batch is never half-applied by an exception. After a crash, readers tolerate one
incomplete final line; the next write repairs the tail (including a complete final line
whose newline was lost) with a durable atomic rewrite before appending.

Each event carries the SHA-256 of the previous digest plus its own canonical body, so
edits to history are detectable with ``verify``. This is integrity evidence against
accidents and casual edits, not cryptographic attestation: anyone who can write the file
can rebuild a consistent chain, and removing trailing events is undetectable unless a
consumer pinned the reported ``head`` digest.
"""

from __future__ import annotations

import json
import os
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from typing import Any
from uuid import uuid4

from howldream.artifacts import scrub

try:
    import fcntl
except ImportError:  # pragma: no cover - non-POSIX: no advisory locking
    fcntl = None  # type: ignore[assignment]

EVENTS = "events.jsonl"
LOCK = ".lock"
GENESIS = "0" * 64
_NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)


class StoreError(ValueError):
    """A store is missing, foreign, corrupt or was modified out of band."""


def _canonical(value: dict) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _chain(previous: str, body: dict) -> str:
    return sha256((previous + _canonical(body)).encode()).hexdigest()


def now() -> str:
    return datetime.now(UTC).isoformat()


def write_private(path: Path, text: str) -> None:
    """Durably and atomically replace ``path`` with ``text`` (0600, never via a symlink)."""
    temporary = path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _NOFOLLOW, 0o600)
    try:
        with os.fdopen(fd, "w") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        if path.is_symlink():
            raise StoreError(f"refusing to replace symlink {path}")
        os.replace(temporary, path)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise
    directory = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def _parse(text: str) -> tuple[list[dict], bool]:
    """Records plus whether the tail needs repair (incomplete line or missing newline)."""
    rows = text.split("\n")
    records: list[dict] = []
    needs_repair = bool(text) and not text.endswith("\n")
    for number, raw in enumerate(rows):
        if not raw.strip():
            continue
        try:
            record = json.loads(raw)
        except json.JSONDecodeError:
            if number == len(rows) - 1 and not text.endswith("\n"):
                continue  # an interrupted final write
            raise StoreError(f"corrupt store line {number + 1}") from None
        if not isinstance(record, dict):
            raise StoreError(f"corrupt store line {number + 1}")
        records.append(record)
    if not records or records[0].get("kind") != "header":
        raise StoreError("store is missing its header")
    return records, needs_repair


def committed(events: list[dict]) -> list[dict]:
    """Drop a final batch that has fewer events than it declared."""
    if not events:
        return events
    last = events[-1].get("batch")
    size = events[-1].get("batch_size")
    if last is None or not isinstance(size, int):
        return events
    tail = [e for e in events if e.get("batch") == last]
    return events if len(tail) == size else [e for e in events if e.get("batch") != last]


class EventStore:
    """A directory-backed event log with one schema identity."""

    def __init__(self, path: Path, schema: str):
        if path.is_symlink():
            raise StoreError("store path must not be a symlink")
        self.path = path
        self.schema = schema
        self.events_path = path / EVENTS

    # -- lifecycle -------------------------------------------------------------------
    @classmethod
    def create(cls, path: Path, schema: str, metadata: dict[str, Any]) -> EventStore:
        if path.is_symlink():
            raise StoreError("store path must not be a symlink")
        path.mkdir(parents=True, exist_ok=True)
        path.chmod(0o700)
        store = cls(path, schema)
        header = scrub(
            {"kind": "header", "schema": schema, "created_at": now(), "metadata": metadata}
        )
        header["digest"] = _chain(GENESIS, header)
        try:
            fd = os.open(store.events_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _NOFOLLOW, 0o600)
        except FileExistsError:
            raise StoreError(f"a store already exists at {path}") from None
        with os.fdopen(fd, "w") as handle:
            handle.write(json.dumps(header) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        return store

    @classmethod
    def open(cls, path: Path, schema: str) -> EventStore:
        store = cls(path, schema)
        if store.events_path.is_symlink() or not store.events_path.is_file():
            raise StoreError(f"no {schema} store at {path}")
        header = store.header()
        if header.get("schema") != schema:
            raise StoreError(f"{path} holds {header.get('schema')!r}, not {schema!r}")
        return store

    # -- reading ---------------------------------------------------------------------
    def records(self) -> list[dict]:
        if self.events_path.is_symlink():
            raise StoreError("events file must not be a symlink")
        return _parse(self.events_path.read_text())[0]

    def header(self) -> dict:
        return self.records()[0]

    def events(self) -> list[dict]:
        """Committed events: an incomplete final batch (crash mid-write) is ignored."""
        return committed(self.records()[1:])

    def verify(self) -> dict:
        """Recompute the chain; never raises on corruption, reports it instead."""
        try:
            text = self.events_path.read_text()
            records, needs_repair = _parse(text)
        except (StoreError, OSError) as error:
            return {"valid": False, "error": str(error)}
        previous = GENESIS
        for index, record in enumerate(records):
            body = {k: v for k, v in record.items() if k != "digest"}
            expected = _chain(previous, body)
            if record.get("digest") != expected:
                return {"valid": False, "first_bad_line": index + 1, "events": len(records) - 1}
            if index and record.get("seq") != index:
                return {"valid": False, "first_bad_line": index + 1, "error": "sequence gap"}
            previous = expected
        return {
            "valid": True,
            "events": len(records) - 1,
            "head": previous,
            "last_seq": len(records) - 1,
            "tail_needs_repair": needs_repair,
        }

    # -- writing ---------------------------------------------------------------------
    @contextmanager
    def _locked(self) -> Iterator[None]:
        fd = os.open(self.path / LOCK, os.O_RDWR | os.O_CREAT | _NOFOLLOW, 0o600)
        try:
            if fcntl is not None:
                fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            os.close(fd)  # closing releases the lock

    def transact(self, build: Callable[[list[dict]], list[dict]], actor: str) -> list[dict]:
        """Under the lock, ask ``build`` for events given the current records; append them.

        ``build`` sees committed state only, so check-then-act decisions (idempotence,
        referential integrity) cannot race with another writer.
        """
        with self._locked():
            text = self.events_path.read_text()
            records, needs_repair = _parse(text)
            kept = committed(records[1:])
            if len(kept) != len(records) - 1:
                # Drop an incomplete final batch before writing after it.
                records, needs_repair = [records[0], *kept], True
            events = build(kept)
            if not events:
                return []
            if needs_repair:
                write_private(self.events_path, "".join(json.dumps(r) + "\n" for r in records))
            previous = records[-1]["digest"]
            sequence = len(records) - 1
            stored: list[dict] = []
            batch = uuid4().hex[:16]
            for event in events:
                sequence += 1
                body = scrub(
                    {
                        **event,
                        "seq": sequence,
                        "at": now(),
                        "actor": actor,
                        "batch": batch,
                        "batch_size": len(events),
                    }
                )
                body["digest"] = _chain(previous, body)
                previous = body["digest"]
                stored.append(body)
            payload = "".join(json.dumps(b) + "\n" for b in stored)
            fd = os.open(self.events_path, os.O_WRONLY | os.O_APPEND | _NOFOLLOW)
            with os.fdopen(fd, "w") as handle:
                handle.write(payload)  # one write: a batch is never split by an exception
                handle.flush()
                os.fsync(handle.fileno())
            return stored

    def append(self, events: list[dict], actor: str) -> list[dict]:
        return self.transact(lambda _records: list(events), actor)
