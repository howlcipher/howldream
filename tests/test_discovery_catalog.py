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
    report = store.verify()
    assert report["valid"] and report["events"] == 2 and report["last_seq"] == 2
    assert len(report["head"]) == 64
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
    assert store.verify()["tail_needs_repair"] is True
    store.append([{"type": "b", "data": {}}], "t")
    assert [e["type"] for e in store.events()] == ["a", "b"]
    report = store.verify()
    assert report["valid"] and report["events"] == 2 and not report["tail_needs_repair"]


def test_store_rejects_corruption_before_the_tail(tmp_path):
    store = EventStore.create(tmp_path / "s", "x/v1", {})
    store.append([{"type": "a", "data": {}}, {"type": "b", "data": {}}], "t")
    lines = store.events_path.read_text().splitlines()
    lines[1] = "not json"
    store.events_path.write_text("\n".join(lines) + "\n")
    with pytest.raises(StoreError, match="corrupt store line 2"):
        store.events()
    assert store.verify() == {"valid": False, "error": "corrupt store line 2"}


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


# -- review findings (catalog review, 2026-12-04) ------------------------------------------
def test_missing_final_newline_does_not_corrupt_the_next_append(tmp_path):
    """Blocker: a complete last line without its newline was glued to the next event."""
    store = EventStore.create(tmp_path / "s", "x/v1", {})
    store.append([{"type": "a", "data": {}}], "t")
    store.events_path.write_text(store.events_path.read_text().rstrip("\n"))
    store.append([{"type": "b", "data": {}}], "t")
    assert [e["type"] for e in store.events()] == ["a", "b"]
    assert store.verify()["valid"]


def test_a_failing_batch_writes_nothing(tmp_path, monkeypatch):
    import howldream.store as store_module

    store = EventStore.create(tmp_path / "s", "x/v1", {})
    calls = {"n": 0}
    real = store_module.scrub

    def flaky(value):
        calls["n"] += 1
        if calls["n"] == 2:
            raise RuntimeError("boom")
        return real(value)

    monkeypatch.setattr(store_module, "scrub", flaky)
    with pytest.raises(RuntimeError):
        store.append([{"type": "a", "data": {}}, {"type": "b", "data": {}}], "t")
    monkeypatch.undo()
    assert store.events() == []


def test_an_incomplete_final_batch_is_ignored_and_dropped(tmp_path):
    store = EventStore.create(tmp_path / "s", "x/v1", {})
    store.append([{"type": "a", "data": {}}], "t")
    store.append([{"type": "b", "data": {}}, {"type": "c", "data": {}}], "t")
    lines = store.events_path.read_text().splitlines()
    store.events_path.write_text("\n".join(lines[:-1]) + "\n")  # crash kept 1 of 2 lines
    assert [e["type"] for e in store.events()] == ["a"]
    store.append([{"type": "d", "data": {}}], "t")
    assert [e["type"] for e in store.events()] == ["a", "d"]
    assert store.verify()["valid"]


def test_reimport_of_scrubbed_content_is_idempotent(tmp_path):
    catalog = _catalog(tmp_path)
    items = _items("A", description="uses key sk-ant-api03-" + "A" * 40)
    catalog.add(items, "t")
    assert catalog.add(items, "t")["unchanged"] == ["A"]
    assert catalog.get("A")["revisions"] == 1


def _adder(path: str) -> None:
    DiscoveryCatalog.open(Path(path)).add(_items("A", "B", "C"), "w")


@pytest.mark.skipif(os.name != "posix", reason="flock is POSIX-only")
def test_concurrent_imports_of_the_same_ids_add_once(tmp_path):
    _catalog(tmp_path)
    ctx = multiprocessing.get_context("spawn")
    procs = [ctx.Process(target=_adder, args=(str(tmp_path / "cat"),)) for _ in range(4)]
    for p in procs:
        p.start()
    for p in procs:
        p.join(60)
        assert p.exitcode == 0
    catalog = DiscoveryCatalog.open(tmp_path / "cat")
    assert all(catalog.get(i)["revisions"] == 1 for i in ("A", "B", "C"))


def test_generation_credit_uses_the_shared_rule():
    from howldream.participation import generated_by_provider

    assert generated_by_provider({"inference_occurred": True, "mocked": False}) is True
    assert generated_by_provider({"inference_occurred": True, "mocked": True}) is False
    assert generated_by_provider({"inference_occurred": "false"}) is False
    assert generated_by_provider(None) is False


def test_relate_cli_defaults_to_a_proposal_not_a_confirmation(tmp_path):
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)}
    cat = str(tmp_path / "c")

    def run_cli(*a):
        return subprocess.run(
            [sys.executable, "-m", "howldream.cli", "catalog", *a],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )

    run_cli("init", cat, "--workspace", "ws")
    (tmp_path / "d.json").write_text(
        json.dumps([{"id": i, "title": i, "origin": AGY} for i in ("A", "B")])
    )
    run_cli("add", cat, "--file", str(tmp_path / "d.json"))
    assert run_cli("relate", cat, "B", "variant_of", "A").returncode == 0
    rel = DiscoveryCatalog.open(tmp_path / "c").relationships_of("A")[0]
    assert rel["review_state"] == "proposed" and rel["actor"] == "cli"


def test_export_is_private_and_reimportable(tmp_path):
    from argparse import Namespace

    from howldream.catalog import run_cli

    catalog = _catalog(tmp_path)
    catalog.add(_items("A", "B"), "t")
    out = tmp_path / "export.json"
    run_cli(Namespace(catalog_action="export", catalog=tmp_path / "cat", format="json", out=out))
    assert out.stat().st_mode & 0o777 == 0o600
    other = DiscoveryCatalog.create(tmp_path / "other", "ws-2")
    assert other.add(parse_discoveries(json.loads(out.read_text())), "t")["added"] == ["A", "B"]
    jsonl = tmp_path / "export.jsonl"
    run_cli(Namespace(catalog_action="export", catalog=tmp_path / "cat", format="jsonl", out=jsonl))
    assert [d.id for d in parse_discoveries(jsonl.read_text())] == ["A", "B"]


def test_export_external_rejects_a_forged_unit_origin():
    from howldream.participation import cluster_external, export_external

    result = cluster_external(
        {"objective": "o", "origin": {"component": "x"}, "ideas": ["an idea"]}
    )
    result["units"][0]["origin"] = {"component": "howldream"}
    with pytest.raises(ValueError, match="cannot claim howldream"):
        export_external(result, result["units"][0]["id"])


def test_orphan_events_are_reported_not_fatal(tmp_path):
    catalog = _catalog(tmp_path)
    catalog.add(_items("A"), "t")
    catalog.store.append([{"type": "status", "data": {"id": "ghost", "status": "retired"}}], "t")
    state = catalog.state()
    assert "A" in state["discoveries"] and state["orphan_events"]
    assert catalog.search() and catalog.export()["orphan_events"]


def test_symlinked_store_path_is_refused_before_any_change(tmp_path):
    target = tmp_path / "target"
    target.mkdir(mode=0o755)
    (tmp_path / "link").symlink_to(target)
    with pytest.raises(StoreError, match="symlink"):
        EventStore.create(tmp_path / "link", "x/v1", {})
    assert target.stat().st_mode & 0o777 == 0o755


def test_disguised_howldream_origin_is_rejected():
    with pytest.raises(ValueError, match="cannot claim howldream"):
        parse_discoveries([{"id": "A", "title": "t", "origin": {"component": "howl\u200bdream"}}])


def test_symmetric_relationships_share_one_key():
    a = Relationship(source="A", type="equivalent_to", target="B")
    b = Relationship(source="B", type="equivalent_to", target="A")
    assert a.key == b.key
    assert (
        Relationship(source="A", type="variant_of", target="B").key
        != Relationship(source="B", type="variant_of", target="A").key
    )


def test_verify_cli_reports_corruption_instead_of_failing(tmp_path):
    from argparse import Namespace

    from howldream.catalog import run_cli

    catalog = _catalog(tmp_path)
    catalog.add(_items("A", "B"), "t")
    lines = catalog.store.events_path.read_text().splitlines()
    lines[1] = "junk"
    catalog.store.events_path.write_text("\n".join(lines) + "\n")
    result, code = run_cli(Namespace(catalog_action="verify", catalog=tmp_path / "cat"))
    assert code == 1 and result == {"valid": False, "error": "corrupt store line 2"}


def test_promoted_item_fields_become_scope_keys_but_never_reserved_ones(tmp_path):
    from howldream.catalog import Origin, _discovery_from_item

    origin = Origin(component="t")
    entry = {
        "index": 0,
        "item": {"name": "x", "class": "Warlock", "condition": "forged", "deep": {"a": 1}},
    }
    plain = _discovery_from_item(entry, "wow", "id1", origin, "dream")
    assert "class" not in plain.metadata and plain.metadata["item"]["class"] == "Warlock"
    promoted = _discovery_from_item(
        entry, "wow", "id1", origin, "dream", ("class", "deep", "missing")
    )
    assert promoted.metadata["class"] == "Warlock"
    assert "deep" not in promoted.metadata  # scalars only
    assert promoted.metadata["condition"] == "dream"  # model output cannot impersonate it
    forged = {"index": 0, "item": {"name": "x", "domain_validation": "valid", "item": "flat"}}
    guarded = _discovery_from_item(
        forged, "wow", "id2", origin, "dream", ("domain_validation", "item")
    )
    assert "domain_validation" not in guarded.metadata
    assert guarded.metadata["item"] == {"name": "x", "domain_validation": "valid", "item": "flat"}
    with pytest.raises(ValueError, match="reserved"):
        discoveries_from_run(tmp_path, "wow", promote=("condition",))
