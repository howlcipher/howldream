"""Versioned evidence: freshness, supersession and conflicts (backlog #11).

WoW missions kept feeding models talents that had been removed (Dark Pact, Earth Shield)
because nothing recorded that the grounding had changed.
"""

import json
from datetime import UTC, datetime, timedelta

import pytest

from howldream.artifacts import load_run
from howldream.catalog import DiscoveryCatalog, EvidenceLink, parse_discoveries
from howldream.engine import CHECKPOINT_NAME, recover_run, run
from howldream.evidence_registry import (
    EvidenceRecord,
    EvidenceRegistry,
    UnknownEvidenceError,
    content_hash,
)
from howldream.schema import Experiment, Generation, ProviderConfig

OLD = {
    "id": "warlock-talents",
    "text": "Dark Pact drains pet mana.",
    "retrieved_at": "2026-11-01T00:00:00+00:00",
    "applies_to_version": "1.59",
}
NEW = {
    "id": "warlock-talents",
    "text": "Dark Pact was removed.",
    "retrieved_at": "2026-12-02T00:00:00+00:00",
    "applies_to_version": "1.60.1",
}


def _registry(tmp_path):
    reg = EvidenceRegistry.create(tmp_path / "reg", "ws")
    reg.register([EvidenceRecord.model_validate(OLD), EvidenceRecord.model_validate(NEW)], "t")
    return reg


def _refs():
    return EvidenceRecord.model_validate(OLD).ref, EvidenceRecord.model_validate(NEW).ref


def test_versions_are_content_addressed_and_idempotent(tmp_path):
    reg = _registry(tmp_path)
    old, new = _refs()
    assert reg.register([EvidenceRecord.model_validate(OLD)], "t") == {
        "registered": [],
        "unchanged": [old],
    }
    assert reg.resolve("warlock-talents") == new  # latest registered
    assert reg.resolve(old[:-4]) == old  # prefix match
    with pytest.raises(UnknownEvidenceError):
        reg.resolve("missing")


def test_newer_is_not_automatically_authoritative(tmp_path):
    reg = _registry(tmp_path)
    old, _ = _refs()
    status = reg.status(old)
    assert status["flags"] == ["NEWER_VERSION_REGISTERED"]
    assert "superseded_by" not in status


def test_explicit_supersession_and_conflicts_are_kept(tmp_path):
    reg = _registry(tmp_path)
    old, new = _refs()
    reg.supersede(old, new, "patch 1.60 removed Dark Pact", "t")
    status = reg.status(old)
    assert "SUPERSEDED" in status["flags"] and status["superseded_by"] == new
    reg.conflict(new, old, "guides disagree", "t")
    assert reg.status(new)["flags"] == ["CONFLICTED"]
    assert reg.status(new)["conflicts_with"] == [old]
    with pytest.raises(ValueError, match="itself"):
        reg.supersede(new, new, "x", "t")


def test_freshness_is_a_per_record_policy(tmp_path):
    reg = EvidenceRegistry.create(tmp_path / "reg", "ws")
    aging = {**NEW, "id": "prices", "freshness": {"policy": "max_age_days", "max_age_days": 30}}
    timeless = {**NEW, "id": "physics", "freshness": {"policy": "none"}}
    reg.register(
        [EvidenceRecord.model_validate(aging), EvidenceRecord.model_validate(timeless)], "t"
    )
    later = datetime(2026, 12, 2, tzinfo=UTC) + timedelta(days=45)
    assert reg.status("prices", now=later)["flags"] == ["STALE"]
    assert reg.status("physics", now=later)["current"] is True


def test_check_reports_unregistered_and_old_versions(tmp_path):
    reg = _registry(tmp_path)
    old, new = _refs()
    reg.supersede(old, new, "patch", "t")
    evidence = [
        EvidenceRecord.model_validate(OLD).to_evidence(),
        EvidenceRecord.model_validate({**NEW, "text": "edited locally"}).to_evidence(),
        EvidenceRecord.model_validate({**NEW, "id": "unknown"}).to_evidence(),
    ]
    flags = [row["flags"] for row in reg.check_evidence(evidence)]
    assert "SUPERSEDED" in flags[0]
    assert flags[1] == ["UNREGISTERED_VERSION"]
    assert flags[2] == ["UNREGISTERED"]


def _experiment(evidence):
    return Experiment(
        schema_version=1,
        name="ev",
        objective="warlock resource engines",
        mode="dream",
        baseline=Generation(candidates=1, temperature=0.2),
        generation=Generation(candidates=1, temperature=1.1),
        max_calls=2,
        evidence=evidence,
        provider=ProviderConfig(kind="mock"),
    )


def test_runs_report_stale_grounding_without_changing_it(tmp_path):
    reg = _registry(tmp_path)
    old, new = _refs()
    reg.supersede(old, new, "patch", "t")
    old_evidence = EvidenceRecord.model_validate(OLD).to_evidence()
    path = run(_experiment([old_evidence]), tmp_path / "runs", evidence_registry=tmp_path / "reg")
    artifacts = load_run(path)
    assert "EVIDENCE_SUPERSEDED:warlock-talents" in artifacts["manifest"]["warnings"]
    assert artifacts["manifest"]["evidence_status"][0]["superseded_by"] == new
    assert artifacts["experiment"]["evidence"][0]["text"] == OLD["text"]  # not swapped
    assert "Dark Pact drains pet mana." in artifacts["candidates"][0]["prompt"]


def test_evidence_status_survives_crash_recovery(tmp_path, monkeypatch):
    from howldream import engine

    reg = _registry(tmp_path)
    old, new = _refs()
    reg.supersede(old, new, "patch", "t")

    class Died(BaseException):
        pass

    monkeypatch.setattr(engine, "persist", lambda *_a, **_k: (_ for _ in ()).throw(Died()))
    with pytest.raises(Died):
        run(
            _experiment([EvidenceRecord.model_validate(OLD).to_evidence()]),
            tmp_path / "runs",
            evidence_registry=tmp_path / "reg",
        )
    monkeypatch.undo()
    path = next((tmp_path / "runs").iterdir())
    assert (path / CHECKPOINT_NAME).exists()
    recover_run(path)
    assert load_run(path)["manifest"]["evidence_status"][0]["flags"][0] == "SUPERSEDED"


def test_affected_discoveries_are_reported_not_edited(tmp_path):
    reg = _registry(tmp_path)
    old, new = _refs()
    reg.supersede(old, new, "patch", "t")
    catalog = DiscoveryCatalog.create(tmp_path / "cat", "ws")
    item = parse_discoveries(
        [{"id": "battery", "title": "Pet mana battery", "origin": {"component": "agy"}}]
    )[0]
    item = item.model_copy(
        update={
            "evidence_refs": [
                EvidenceLink(evidence_id="warlock-talents", content_hash=content_hash(OLD["text"]))
            ]
        }
    )
    catalog.add([item], "t")
    rows = reg.affected_discoveries(catalog)
    assert [r["discovery"] for r in rows] == ["battery"]
    assert "SUPERSEDED" in rows[0]["evidence"]["flags"]
    assert catalog.get("battery")["revisions"] == 1  # untouched


def test_snapshot_cli_feeds_experiments(tmp_path):
    from argparse import Namespace

    from howldream.evidence_registry import run_cli

    _registry(tmp_path)
    out = tmp_path / "ledger.json"
    result, code = run_cli(
        Namespace(
            evidence_action="snapshot", registry=tmp_path / "reg", keys=["warlock-talents"], out=out
        )
    )
    assert code == 0 and result["evidence"] == 1
    ledger = json.loads(out.read_text())
    assert ledger[0]["text"] == NEW["text"]
    assert out.stat().st_mode & 0o777 == 0o600
    _experiment(ledger)  # validates as experiment evidence


def test_registry_scrubs_and_verifies(tmp_path):
    reg = EvidenceRegistry.create(tmp_path / "reg", "ws")
    reg.register(
        [EvidenceRecord.model_validate({**NEW, "id": "s", "text": "key sk-ant-api03-" + "B" * 40})],
        "t",
    )
    assert "sk-ant-api03" not in reg.store.events_path.read_text()
    assert reg.store.verify()["valid"]
