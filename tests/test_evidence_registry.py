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


# -- review findings (evidence registry review, 2026-12-04) ---------------------------------
def test_malformed_times_are_rejected_and_naive_now_is_accepted(tmp_path):
    with pytest.raises(ValueError, match="ISO 8601"):
        EvidenceRecord.model_validate({**OLD, "retrieved_at": "garbage"})
    with pytest.raises(ValueError, match="max_age_days"):
        EvidenceRecord.model_validate({**OLD, "freshness": {"policy": "max_age_days"}})
    with pytest.raises(ValueError, match="max_age_days"):
        EvidenceRecord.model_validate({**OLD, "freshness": {"policy": "none", "max_age_days": 3}})
    reg = EvidenceRegistry.create(tmp_path / "reg", "ws")
    aged = {
        **OLD,
        "retrieved_at": "2026-11-01",
        "freshness": {"policy": "max_age_days", "max_age_days": 7},
    }
    ref = EvidenceRecord.model_validate(aged).ref
    reg.register([EvidenceRecord.model_validate(aged)], "t")
    assert "STALE" in reg.status(ref, now=datetime(2026, 12, 4))["flags"]  # naive now is UTC


def test_a_legacy_bad_time_degrades_to_a_flag_not_a_crash(tmp_path):
    reg = _registry(tmp_path)
    state = reg.state()
    old, _ = _refs()
    state["versions"][old] = {
        **state["versions"][old],
        "retrieved_at": "garbage",
        "freshness": {"policy": "max_age_days", "max_age_days": 1},
    }
    assert "FRESHNESS_UNKNOWN" in reg.status(old, state=state)["flags"]


def test_redacted_versions_are_marked_and_cannot_be_snapshot(tmp_path):
    import argparse

    from howldream.evidence_registry import run_cli

    reg = EvidenceRegistry.create(tmp_path / "reg", "ws")
    secretish = {**OLD, "id": "doc", "text": "Set password: hunter2 in the docs."}
    ref = EvidenceRecord.model_validate(secretish).ref
    reg.register([EvidenceRecord.model_validate(secretish)], "t")
    assert reg.status(ref).get("redacted") is True
    args = argparse.Namespace(
        evidence_action="snapshot", registry=tmp_path / "reg", keys=[ref], out=tmp_path / "s.json"
    )
    with pytest.raises(ValueError, match="redacted"):
        run_cli(args)


def test_discovery_purpose_runs_do_not_warn_about_evidence_they_never_sent(tmp_path):
    reg = _registry(tmp_path)
    old, new = _refs()
    reg.supersede(old, new, "patch", "t")
    experiment = _experiment([EvidenceRecord.model_validate(OLD).to_evidence()])
    experiment.purpose = "discovery"
    manifest = load_run(run(experiment, tmp_path / "runs", evidence_registry=tmp_path / "reg"))[
        "manifest"
    ]
    assert manifest["evidence_status_scope"] == "supplied_not_sent_discovery_purpose"
    assert not any(w.startswith("EVIDENCE_SUPERSEDED") for w in manifest["warnings"])


def test_a_missing_registry_leaves_no_orphan_run_directory(tmp_path):
    with pytest.raises(Exception):  # noqa: B017 - StoreError or ValueError, either is fine
        run(
            _experiment([EvidenceRecord.model_validate(OLD).to_evidence()]),
            tmp_path / "runs",
            evidence_registry=tmp_path / "missing",
        )
    assert not (tmp_path / "runs").exists() or not any((tmp_path / "runs").iterdir())


def test_supersession_cycles_and_resupersession_are_refused(tmp_path):
    reg = _registry(tmp_path)
    old, new = _refs()
    reg.supersede(old, new, "patch", "t")
    with pytest.raises(ValueError, match="cycle"):
        reg.supersede(new, old, "revert", "t")
    third = {**NEW, "text": "Dark Pact returns."}
    reg.register([EvidenceRecord.model_validate(third)], "t")
    with pytest.raises(ValueError, match="already superseded"):
        reg.supersede(old, EvidenceRecord.model_validate(third).ref, "again", "t")


def test_ambiguous_prefixes_and_duplicate_records(tmp_path):
    reg = EvidenceRegistry.create(tmp_path / "reg", "ws")
    record = EvidenceRecord.model_validate(OLD)
    assert reg.register([record, record], "t")["registered"] == [record.ref]
    reg.register([EvidenceRecord.model_validate(NEW)], "t")
    with pytest.raises(ValueError, match="ambiguous"):
        reg.resolve("warlock-talents@")


def test_fact_key_order_does_not_change_the_version():
    assert content_hash("t", {"a": "1", "b": "2"}) == content_hash("t", {"b": "2", "a": "1"})


def test_discovery_purpose_warns_that_supplied_evidence_is_withheld(tmp_path):
    """Dogfood A: a discovery-purpose request silently dropped the talent sheet."""
    experiment = _experiment([EvidenceRecord.model_validate(OLD).to_evidence()])
    experiment.purpose = "discovery"
    artifacts = load_run(run(experiment, tmp_path / "runs"))
    assert any(
        w.startswith("EVIDENCE_WITHHELD_FROM_GENERATION") for w in artifacts["manifest"]["warnings"]
    )
    assert OLD["text"] not in artifacts["candidates"][0]["prompt"]
    experiment.purpose = "development"
    grounded = load_run(run(experiment, tmp_path / "runs2"))
    assert not any(w.startswith("EVIDENCE_WITHHELD") for w in grounded["manifest"]["warnings"])
