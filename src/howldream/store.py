"""Append-only, hash-chained JSON Lines event store shared by persistent registries.

One store is one directory holding ``events.jsonl`` (a header line, then events) and a
lock file. Writers hold an exclusive ``flock`` while appending and fsync every event, so
concurrent writers never interleave and a crash loses at most the event being written.
Readers tolerate one truncated final line (an interrupted write) and reject corruption
anywhere else. Each event carries the SHA-256 of the previous line's digest plus its own
canonical body, so edits to history are detectable with ``verify``. Nothing is ever
rewritten: revisions, retirements and relationship reviews are new events.

This is integrity evidence against accidents and casual edits, not cryptographic
attestation: anyone who can write the file can rebuild a consistent chain.
"""

from __future__ import annotations

import json
import os
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from typing import Any

from howldream.artifacts import scrub

try:
    import fcntl
except ImportError:  # pragma: no cover - non-POSIX: no advisory locking
    fcntl = None  # type: ignore[assignment]

EVENTS = "events.jsonl"
LOCK = ".lock"
GENESIS = "0" * 64


class StoreError(ValueError):
    """A store is missing, foreign, corrupt or was modified out of band."""


def _canonical(value: dict) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _chain(previous: str, body: dict) -> str:
    return sha256((previous + _canonical(body)).encode()).hexdigest()


def now() -> str:
    return datetime.now(UTC).isoformat()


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
        path.mkdir(parents=True, exist_ok=True)
        path.chmod(0o700)
        store = cls(path, schema)
        header = scrub(
            {"kind": "header", "schema": schema, "created_at": now(), "metadata": metadata}
        )
        header["digest"] = _chain(GENESIS, header)
        try:
            with store.events_path.open("x") as handle:
                handle.write(json.dumps(header) + "\n")
                handle.flush()
                os.fsync(handle.fileno())
        except FileExistsError:
            raise StoreError(f"a store already exists at {path}") from None
        store.events_path.chmod(0o600)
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
    def _lines(self) -> tuple[list[dict], bool]:
        text = self.events_path.read_text()
        rows = text.split("\n")
        records: list[dict] = []
        truncated = False
        for number, raw in enumerate(rows):
            if not raw.strip():
                continue
            try:
                record = json.loads(raw)
            except json.JSONDecodeError:
                if number == len(rows) - 1 and not text.endswith("\n"):
                    truncated = True
                    continue
                raise StoreError(f"corrupt store line {number + 1}") from None
            if not isinstance(record, dict):
                raise StoreError(f"corrupt store line {number + 1}")
            records.append(record)
        if not records or records[0].get("kind") != "header":
            raise StoreError("store is missing its header")
        return records, truncated

    def header(self) -> dict:
        return self._lines()[0][0]

    def events(self) -> list[dict]:
        return self._lines()[0][1:]

    def verify(self) -> dict:
        """Recompute the hash chain; report the first mismatch and any truncated tail."""
        records, truncated = self._lines()
        previous = GENESIS
        for index, record in enumerate(records):
            body = {k: v for k, v in record.items() if k != "digest"}
            expected = _chain(previous, body)
            if record.get("digest") != expected:
                return {"valid": False, "first_bad_line": index + 1, "events": len(records) - 1}
            previous = expected
        return {"valid": True, "events": len(records) - 1, "truncated_tail": truncated}

    # -- writing ---------------------------------------------------------------------
    @contextmanager
    def _locked(self) -> Iterator[None]:
        lock_path = self.path / LOCK
        with lock_path.open("a") as lock:
            if fcntl is not None:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                if fcntl is not None:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_UN)

    def append(self, events: list[dict], actor: str) -> list[dict]:
        """Append events atomically with respect to other writers; return them as stored."""
        stored: list[dict] = []
        with self._locked():
            records, truncated = self._lines()
            if truncated:
                # Drop a half-written tail before continuing the chain.
                good = "".join(json.dumps(r) + "\n" for r in records)
                temporary = self.events_path.with_name(f".{EVENTS}.tmp")
                temporary.write_text(good)
                temporary.chmod(0o600)
                os.replace(temporary, self.events_path)
            previous = records[-1]["digest"]
            sequence = len(records) - 1
            with self.events_path.open("a") as handle:
                for event in events:
                    sequence += 1
                    body = scrub({**event, "seq": sequence, "at": now(), "actor": actor})
                    body["digest"] = _chain(previous, body)
                    previous = body["digest"]
                    handle.write(json.dumps(body) + "\n")
                    stored.append(body)
                handle.flush()
                os.fsync(handle.fileno())
        return stored
