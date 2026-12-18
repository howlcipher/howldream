"""One ledger of provider calls, shared by run, recovery and resume.

A run records every completed provider call as an entry: a generation (a slot's record), a
structured repair, or a provider error. The same entry mutates the run's artifacts whether
it was just recorded by a live run or is replayed from a checkpoint left by a terminated
process, so `run` and `recover_run` cannot drift apart. Resume reads the same persisted
ledger to decide which slots are carried and how many calls the parent spent.
"""

from collections.abc import Callable
from typing import Any

from howldream.artifacts import validate_candidate

GROUPS = ("baseline", "candidates")
# Generations kept before a slot is accepted despite a prior-art match.
MAX_REINVENTION_RETRIES = 3


def slot_completed(record: dict) -> bool:
    """A record that closed its slot (a rejected prior-art attempt did not)."""
    return (
        record.get("status") != "WHEEL_REINVENTED"
        or record.get("accepted") is True
        or record.get("retries", 0) >= MAX_REINVENTION_RETRIES
    )


def carried_slots(artifacts: dict) -> dict[tuple[str, int, int], dict]:
    """The completed slots of a persisted run, keyed (group, trial, index)."""
    return {
        (group, record["trial"], record["index"]): record
        for group in GROUPS
        for record in artifacts[group]
        if slot_completed(record)
    }


def recorded_calls(artifacts: dict) -> int:
    """Provider calls a persisted run recorded itself (carried slots were paid for earlier)."""
    own = [r for group in GROUPS for r in artifacts[group] if not r.get("carried_from")]
    return (
        len(own)
        + sum(1 for r in own if (r.get("structured") or {}).get("repaired") is True)
        + sum(
            1
            for e in artifacts["manifest"].get("errors", [])
            if e.get("code") in {"PROVIDER_FAILURE", "STRUCTURED_REPAIR_FAILURE"}
        )
    )


def entry_calls(entry: dict) -> int:
    """Provider calls one ledger entry represents."""
    kind = entry.get("kind")
    if kind == "generation":
        return 0 if entry.get("carried") is True else 1
    if kind == "repair":
        return 1 if entry.get("call") is True else 0
    return 1 if kind == "error" else 0


class CallLedger:
    """The calls of one run: attempted (live) and completed (recorded) alike.

    ``record`` is the live path: apply the entry, then hand it to ``sink`` (the checkpoint).
    ``apply`` alone is the replay path used by recovery, where ``validate`` guards against
    untrusted checkpoint content.
    """

    def __init__(
        self,
        artifacts: dict,
        experiment: Any,
        sink: Callable[[dict], None] | None = None,
        validate: bool = False,
    ):
        self.artifacts = artifacts
        self.experiment = experiment
        self.sink = sink
        self.validate = validate
        self.attempted = 0
        self.completed = 0
        self.redacted = False

    @property
    def manifest(self) -> dict:
        return self.artifacts["manifest"]

    def begin_call(self) -> int:
        """Count a provider call as attempted (before its outcome is known)."""
        self.attempted += 1
        return self.attempted

    def budget_exhausted(self) -> bool:
        return self.attempted >= self.experiment.max_calls

    def mark_budget_exhausted(self) -> None:
        if self.manifest.get("stop_reason") != "BUDGET_EXHAUSTED":
            self.manifest["stop_reason"] = "BUDGET_EXHAUSTED"
            self.manifest["errors"].append({"code": "BUDGET_EXHAUSTED"})

    def record(self, entry: dict) -> None:
        """Append, write the checkpoint, and only then note the explored family.

        A failed checkpoint write must not leave a family in the run's analysis context that
        the checkpoint (and so recovery) does not have.
        """
        self._apply(entry)
        if self.sink is not None:
            self.sink(entry)
        self._note_family(entry)

    def carry(self, group: str, prior: dict, parent: str | None) -> None:
        """Reuse a slot completed in the parent run: no provider call, no budget."""
        reused = {**prior, "carried_from": prior.get("carried_from") or parent}
        if prior.get("carried_from"):
            reused["carried_via"] = parent
        self.record({"kind": "generation", "group": group, "record": reused, "carried": True})

    def apply(self, entry: dict) -> None:
        """Replay one entry (recovery): record it and its family together."""
        self._apply(entry)
        self._note_family(entry)

    def _note_family(self, entry: dict) -> None:
        family = entry.get("family")
        explored = self.experiment.explored_families
        if entry.get("kind") == "generation" and isinstance(family, str) and family not in explored:
            explored.append(family)

    def _apply(self, entry: dict) -> None:
        self.redacted = self.redacted or entry.get("redacted") is True
        kind = entry.get("kind")
        if kind == "generation" and entry.get("group") in GROUPS:
            record = entry.get("record")
            if self.validate:
                validate_candidate(record)
            self.artifacts[entry["group"]].append(record)
        elif kind == "repair" and isinstance(entry.get("structured"), dict):
            repaired = next(
                (r for g in GROUPS for r in self.artifacts[g] if r["id"] == entry.get("record_id")),
                None,
            )
            if repaired is None:
                raise ValueError("checkpoint repair refers to an unknown record")
            repaired["structured"] = entry["structured"]
        elif kind == "error" and isinstance(entry.get("error"), dict):
            self.manifest["errors"].append(entry["error"])
        else:
            raise ValueError("unknown checkpoint entry")
        self.completed += entry_calls(entry)

    def stamp_attempted(self) -> None:
        self.manifest["call_count"] = self.attempted
        self.manifest["call_count_basis"] = "attempted_calls"

    def stamp_completed(self) -> None:
        self.manifest["call_count"] = self.completed
        self.manifest["call_count_basis"] = "completed_calls_from_checkpoint"
