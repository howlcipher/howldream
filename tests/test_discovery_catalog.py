"""Persistent discovery catalog and its event store (backlog #8)."""

import json
import multiprocessing
import os
import subprocess
import sys
from pathlib import Path

import pytest

from howldream.catalog import (
    Discovery,
    DiscoveryCatalog,
    Origin,
    Relationship,
    discoveries_from_run,
    parse_discoveries,
)
from howldream.engine import run
from howldream.schema import Evidence, Experiment, Generation, ProviderConfig
from howldream.store import EventStore, StoreError

AGY = {"component": "agy", "provider": "google", "observed_model": "gemini-4-hydrogen"}


def _items(*ids: str, **extra) -> list[Discovery]:
    return parse_discoveries([{"id": i, "title": f"idea {i}", **extra} for i in ids], AGY)


def _catalog(tmp_path: Path) -> DiscoveryCatalog:
    return DiscoveryCatalog.create(tmp_path / "cat", "ws-1", "test workspace")


# -- event store -----------------------------------------------------------------------
def test_store_refuses_to_overwrite_and_checks_schema(tmp_path):
    EventStore.create(tmp_path / "s", "x/v1", {})
    with pytest.raises(StoreError, match="already exists"):
        EventStore.create(tmp_path / "s", "x/v1", {})
    with pytest.raises(StoreError, match="not 'y/v1'"):
        EventStore.open(tmp_path / "s", "y/v1")
    with pytest.raises(StoreError, match="no y/v1 store"):
        EventStore.open(tmp_path / "absent", "y/v1")


def test_store_chain_detects_edits_to_history(tmp_path):
    store = EventStore.create(tmp_path / "s", "x/v1", {})
    store.append([{"type": "a", "data": {"n": 1}}, {"type": "a", "data": {"n": 2}}], "t")
    assert store.verify() == {"valid": True, "events": 2, "truncated_tail": False}
    lines = store.events_path.read_text().splitlines()
    lines[1] = lines[1].replace('"n": 1', '"n": 9')
    store.events_path.write_text("\n".join(lines) + "\n")
    assert store.verify()["valid"] is False
    assert store.verify()["first_bad_line"] == 2


def test_store_tolerates_and_repairs_a_truncated_tail(tmp_path):
    store = EventStore.create(tmp_path / "s", "x/v1", {})
    store.append([{"type": "a", "data": {}}], "t")
    with store.events_path.open("a") as handle:
        handle.write('{"type": "a", "da')  # a write cut short by a crash
    assert store.verify()["truncated_tail"] is True
    store.append([{"type": "b", "data": {}}], "t")
    assert [e["type"] for e in store.events()] == ["a", "b"]
    assert store.verify() == {"valid": True, "events": 2, "truncated_tail": False}


def test_store_rejects_corruption_before_the_tail(tmp_path):
    store = EventStore.create(tmp_path / "s", "x/v1", {})
    store.append([{"type": "a", "data": {}}, {"type": "b", "data": {}}], "t")
    lines = store.events_path.read_text().splitlines()
    lines[1] = "not json"
    store.events_path.write_text("\n".join(lines) + "\n")
    with pytest.raises(StoreError, match="corrupt store line 2"):
        store.events()


def test_store_is_private_and_refuses_symlinks(tmp_path):
    store = EventStore.create(tmp_path / "s", "x/v1", {})
    assert store.events_path.stat().st_mode & 0o777 == 0o600
    (tmp_path / "link").symlink_to(tmp_path / "s")
    with pytest.raises(StoreError, match="symlink"):
        EventStore.open(tmp_path / "link", "x/v1")


def test_store_scrubs_secrets(tmp_path):
    store = EventStore.create(tmp_path / "s", "x/v1", {})
    store.append([{"type": "a", "data": {"note": "key sk-ant-api03-" + "A" * 40}}], "t")
    assert "sk-ant-api03" not in store.events_path.read_text()
    assert store.verify()["valid"]


def _writer(path: str, worker: int) -> None:
    store = EventStore.open(Path(path), "x/v1")
    for n in range(20):
        store.append([{"type": "w", "data": {"worker": worker, "n": n}}], f"w{worker}")


@pytest.mark.skipif(os.name != "posix", reason="flock is POSIX-only")
def test_concurrent_writers_never_interleave_or_break_the_chain(tmp_path):
    EventStore.create(tmp_path / "s", "x/v1", {})
    ctx = multiprocessing.get_context("spawn")
    procs = [ctx.Process(target=_writer, args=(str(tmp_path / "s"), w)) for w in range(4)]
    for p in procs:
        p.start()
    for p in procs:
        p.join(60)
        assert p.exitcode == 0
    store = EventStore.open(tmp_path / "s", "x/v1")
    events = store.events()
    assert len(events) == 80
    assert [e["seq"] for e in events] == list(range(1, 81))
    assert store.verify()["valid"]


# -- catalog ---------------------------------------------------------------------------
def test_import_is_idempotent_and_revisions_are_kept(tmp_path):
    catalog = _catalog(tmp_path)
    assert catalog.add(_items("A", "B"), "t") == {
        "added": ["A", "B"],
        "revised": [],
        "unchanged": [],
    }
    assert catalog.add(_items("A", "B"), "t") == {
        "added": [],
        "revised": [],
        "unchanged": ["A", "B"],
    }
    revised = _items("A", "B", description="sharper mechanism")
    assert catalog.add(revised, "t")["revised"] == ["A", "B"]
    entry = catalog.get("A")
    assert entry["revisions"] == 2
    assert entry["history"]["revisions"][0]["discovery"]["description"] == ""
    assert entry["discovery"]["description"] == "sharper mechanism"


def test_duplicate_ids_in_one_import_are_rejected(tmp_path):
    with pytest.raises(ValueError, match="duplicate id A"):
        _catalog(tmp_path).add(_items("A") + _items("A"), "t")


def test_relationships_need_both_ends_and_keep_review_state(tmp_path):
    catalog = _catalog(tmp_path)
    catalog.add(_items("A", "B"), "t")
    catalog.relate([Relationship(source="B", type="variant_of", target="A", rationale="r")], "t")
    with pytest.raises(KeyError, match="Z"):
        catalog.relate([Relationship(source="B", type="evolves", target="Z")], "t")
    with pytest.raises(ValueError, match="itself"):
        catalog.relate([Relationship(source="A", type="evolves", target="A")], "t")
    catalog.relate(
        [Relationship(source="B", type="variant_of", target="A", review_state="rejected")], "t"
    )
    rels = catalog.relationships_of("A")
    assert len(rels) == 1 and rels[0]["review_state"] == "rejected"


def test_unknown_relationship_types_are_rejected():
    with pytest.raises(ValueError):
        Relationship(source="A", type="is_better_than", target="B")


def test_search_filters_and_status(tmp_path):
    catalog = _catalog(tmp_path)
    catalog.add(_items("A", entities=["cache"]) + _items("B", domain="education"), "t")
    catalog.set_status("A", "accepted", "reviewed", "t")
    assert [r["id"] for r in catalog.search(domain="education")] == ["B"]
    assert [r["id"] for r in catalog.search(status="accepted")] == ["A"]
    assert [r["id"] for r in catalog.search(entity="CACHE")] == ["A"]
    assert [r["id"] for r in catalog.search(model="gemini-4-hydrogen")] == ["A", "B"]
    assert catalog.search(query="idea A")[0]["id"] == "A"
    with pytest.raises(ValueError, match="status must be"):
        catalog.set_status("A", "deleted", "", "t")


def test_catalog_survives_restart_and_exports(tmp_path):
    catalog = _catalog(tmp_path)
    catalog.add(_items("A", "B"), "t")
    catalog.relate([Relationship(source="B", type="evolves", target="A")], "t")
    reopened = DiscoveryCatalog.open(tmp_path / "cat")
    data = reopened.export()
    assert reopened.workspace == "ws-1"
    assert [d["id"] for d in data["discoveries"]] == ["A", "B"]
    assert data["relationships"][0]["type"] == "evolves"
    assert data["verification"]["valid"]


def test_discoveries_are_never_evidence_and_externals_cannot_claim_howldream():
    with pytest.raises(ValueError):
        Discovery(id="A", title="t", origin=Origin(component="x"), trust="VERIFIED")
    with pytest.raises(ValueError, match="cannot claim howldream"):
        parse_discoveries([{"id": "A", "title": "t", "origin": {"component": "HowlDream"}}])


def test_import_run_keeps_exact_provenance_and_is_idempotent(tmp_path):
    exp = Experiment(
        schema_version=1,
        name="cat",
        objective="detect hallucination",
        mode="dream",
        baseline=Generation(candidates=1, temperature=0.2),
        generation=Generation(candidates=2, temperature=1.1),
        max_calls=3,
        evidence=[Evidence(id="s1", text="ledger", facts={})],
        provider=ProviderConfig(kind="mock"),
    )
    run_dir = run(exp, tmp_path / "runs")
    items = discoveries_from_run(run_dir, "research")
    assert items and all(d.origin.run_id == run_dir.name for d in items)
    # The mock catalog is authored fixture text: no inference, no generation credit.
    assert all(d.origin.generated_by_howldream is False for d in items)
    assert all(d.origin.observed_model is None for d in items)
    catalog = _catalog(tmp_path)
    first = catalog.add(items, "t")
    assert (
        catalog.add(discoveries_from_run(run_dir, "research"), "t")["unchanged"] == first["added"]
    )


def test_cli_round_trip(tmp_path):
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)}

    def cli(*args):
        out = subprocess.run(
            [sys.executable, "-m", "howldream.cli", "catalog", *args],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        return out.returncode, json.loads(out.stdout or out.stderr)

    cat = str(tmp_path / "c")
    assert cli("init", cat, "--workspace", "ws")[0] == 0
    (tmp_path / "d.json").write_text(json.dumps([{"id": "A", "title": "t", "origin": AGY}]))
    assert cli("add", cat, "--file", str(tmp_path / "d.json"))[1]["added"] == ["A"]
    code, err = cli("show", cat, "missing")
    assert code == 2 and "unknown discovery id" in err["error"]
    code, out = cli("export", cat, "--format", "jsonl", "--out", str(tmp_path / "x.jsonl"))
    assert code == 0 and out["discoveries"] == 1
    assert cli("verify", cat)[1]["valid"] is True
