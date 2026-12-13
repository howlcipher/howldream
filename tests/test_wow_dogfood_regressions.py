"""Regression tests covering defects uncovered during the WoW Forever dogfooding mission."""

import json
import subprocess
import sys
import urllib.request
from pathlib import Path

import pytest

from howldream.artifacts import load_run, save_run
from howldream.contracts import ExplorationRequest
from howldream.discovery import analyze_discovery, compact_families, similarity
from howldream.engine import apply_provider_override, explore, replay
from howldream.interop import export_candidate
from howldream.participation import cluster_external
from howldream.prior_art import (
    CommandPriorArt,
    LedgerPriorArt,
    MockPriorArt,
    PriorArtMatch,
    WebSearchPriorArt,
)
from howldream.providers import (
    CAPABILITIES,
    HTTPProvider,
    MockProvider,
    RemoteCommandProvider,
    Response,
    make_provider,
)
from howldream.schema import Experiment, ProviderConfig


def _cli_cmd(*args: str) -> list[str]:
    return [sys.executable, "-m", "howldream.cli", *args]


def _command_cfg(tmp_path: Path, name: str, script: str, *, remote: bool = True) -> Path:
    cfg = tmp_path / name
    cfg.write_text(
        json.dumps(
            {
                "argv": [sys.executable, "-c", script],
                "remote": remote,
                "model": "echo-cmd",
                "adapter": "generic-json",
                "timeout_seconds": 10,
            }
        )
    )
    return cfg


def test_compact_families_drops_digits_and_scaffolding_keeps_topic_order():
    candidates = [
        {
            "id": "c/0/0",
            "text": (
                "IDEA: Variant 1 Dwarf Rogue (Level 60, 51 pts at 1h mace) — "
                "Shinobi Poison Saboteur using Shank and Venom"
            ),
        }
    ]
    labels = compact_families(candidates)
    assert len(labels) == 1
    tokens = labels[0].split(", ")
    assert tokens[:5] == ["dwarf", "rogue", "1h", "mace", "shinobi"]
    for bad in ("1", "51", "60", "variant", "level", "pts", "at"):
        assert bad not in tokens


def test_clustering_separates_prefix_collisions_and_groups_subset_paraphrases():
    short_a = "IDEA: Gnome Rogue lockpicking stealth scout"
    short_b = "IDEA: Gnome Rogue gadget burst duelist"
    assert similarity(short_a, short_b) < 0.5

    prefix3_a = "IDEA: Alliance Dwarf Rogue stealth scavenger trapper"
    prefix3_b = (
        "IDEA: Alliance Dwarf Rogue engineering bomber sapper with explosives "
        "and gadgets and mining"
    )
    assert similarity(prefix3_a, prefix3_b) < 0.5

    subset_a = "IDEA: Dwarf Rogue Shinobi Poison Saboteur"
    subset_b = (
        "IDEA: Poison-layering Saboteur using Shank, Venom, Sap, Distract, Vanish, "
        "Preparation, and Engineering bombs as a Dwarf Rogue Shinobi"
    )
    assert similarity(subset_a, subset_b) >= 0.5

    discovery = cluster_external(
        {
            "objective": "World of Warcraft Forever Level 60 Alliance builds",
            "origin": {"component": "test-specialist", "provider": "test", "model": "fixture"},
            "ideas": [
                "IDEA: IDEA: Dwarf Warrior Stoneform Weaponmaster Counter-Juggernaut",
                "Idea: Dwarf Shaman Voltaic Totem-Projector with Windfury imbues",
                "IDEA: Line one mechanics\nIDEA: Line two continued",
                "IDEA: Gnome Mage Coldflame Spellblade weaving Frost Nova and Comprehension",
                "IDEA: Gnome Mage Wand Tempo Controller weaving Quickening and Spirit gear",
            ],
        }
    )
    assert discovery["cluster_count"] == 5
    assert discovery["warnings"] == []
    assert discovery["context_echo_ratio"] == 0.0
    assert discovery["units"][0]["text"] == (
        "IDEA: Dwarf Warrior Stoneform Weaponmaster Counter-Juggernaut"
    )
    assert discovery["units"][1]["text"] == (
        "IDEA: Dwarf Shaman Voltaic Totem-Projector with Windfury imbues"
    )
    assert discovery["units"][2]["text"] == "IDEA: Line one mechanics Line two continued"


def test_discovery_mode_does_not_flag_withheld_evidence_or_topic_header(tmp_path):
    class FixedProvider:
        capabilities = CAPABILITIES

        def generate(self, prompt, condition, index, temperature, seed):
            return Response(
                (
                    "IDEA: Dwarf Rogue | Shinobi Poison Saboteur | Stoneform poison layering.\n"
                    "IDEA: Dwarf Rogue | Parry-Riposte Bleed Attrition | Blacksmithing stones.\n"
                    "IDEA: Gnome Mage | Comprehension Spellblade | Frost Nova wand tempo."
                ),
                "live-test",
                execution={"actual_provider": "test", "mocked": False, "inference_occurred": True},
            )

    request = ExplorationRequest(
        request_id="wow-disc-echo",
        objective="Discover Dwarf Rogue and Gnome Mage concepts",
        purpose="discovery",
        evidence_refs=[
            {
                "id": "rules",
                "text": "Dwarf Rogue Stoneform Shinobi poison Gnome Mage Frost Nova Comprehension.",
                "facts": {"cap": "60"},
            }
        ],
    )
    path, _ = explore(request, tmp_path, FixedProvider())
    discovery = load_run(path)["discovery"]
    assert discovery["evidence_echo_ratio"] == 0.0
    assert discovery["context_echo_ratio"] == 0.0
    assert discovery["warnings"] == []


def test_export_atomic_unit_handles_whitespace_empty_and_duplicate_ideas(tmp_path):
    class EdgeMultiProvider:
        capabilities = CAPABILITIES

        def generate(self, prompt, condition, index, temperature, seed):
            return Response(
                (
                    "IDEA: Dwarf Rogue Poison Shinobi\n"
                    "IDEA: Dwarf Rogue Poison Shinobi\n"
                    "  IDEA: Gnome Mage Wand Tempo\n"
                    "IDEA:   \n"
                    "ASSUMPTION: Needs testing on PvP realm\n"
                ),
                "fixture-multi",
            )

    request = ExplorationRequest(request_id="wow-multi", objective="Alliance builds")
    path, _ = explore(request, tmp_path, EdgeMultiProvider())
    units = [
        u
        for u in load_run(path)["discovery"]["units"]
        if u["candidate_id"].endswith("/candidates/0/0")
    ]
    assert len(units) == 3

    first_unit = next(u for u in units if u["id"].endswith("/idea/1"))
    exported = export_candidate(path, first_unit["id"])
    assert "Dwarf Rogue Poison Shinobi" in exported.unresolved_issues
    assert "Needs testing on PvP realm" in exported.unresolved_issues
    assert not any("Gnome Mage Wand Tempo" in item for item in exported.unresolved_issues)


def test_dream_dag_skips_empty_nightmare_challenge_and_paired_includes_it(tmp_path):
    class Fixture:
        capabilities = CAPABILITIES

        def generate(self, prompt, condition, index, temperature, seed):
            return Response("IDEA: Alpha design branch", "fixture")

    dream_dir, _ = explore(
        ExplorationRequest(request_id="dream-only", objective="test", requested_mode="dream"),
        tmp_path / "d",
        Fixture(),
    )
    dream_env = json.loads((dream_dir / "exploration_envelope.json").read_text())
    assert all(
        node["node_type"] != "NIGHTMARE_CHALLENGE"
        for node in dream_env["descent_dag"]["nodes"].values()
    )

    paired_dir, _ = explore(
        ExplorationRequest(request_id="paired-run", objective="test", requested_mode="paired"),
        tmp_path / "p",
        Fixture(),
    )
    paired_env = json.loads((paired_dir / "exploration_envelope.json").read_text())
    assert any(
        node["node_type"] == "NIGHTMARE_CHALLENGE"
        for node in paired_env["descent_dag"]["nodes"].values()
    )


def test_empty_candidates_null_observation_and_budget_starvation_cases(tmp_path):
    class SucceedingFixture:
        capabilities = CAPABILITIES

        def generate(self, prompt, condition, index, temperature, seed):
            return Response("IDEA: Baseline only concept", "fixture")

    # Zero-budget run still records null observation_kind and budget warning.
    z_dir, z_res = explore(
        ExplorationRequest(request_id="zero-budget", objective="t", budget={"max_calls": 0}),
        tmp_path / "zero",
        SucceedingFixture(),
    )
    assert z_res.provenance.observation_kind is None
    z_manifest = load_run(z_dir)["manifest"]
    assert "EXPLORATION_BUDGET_INSUFFICIENT_FOR_CANDIDATES" in z_manifest["warnings"]

    # Budget consumed entirely on baseline (max_calls=1, max_candidates=2 -> base_count=1).
    b_dir, b_res = explore(
        ExplorationRequest(
            request_id="base-only",
            objective="t",
            budget={"max_candidates": 2, "max_calls": 1},
        ),
        tmp_path / "base",
        SucceedingFixture(),
    )
    assert b_res.provenance.observation_kind is None
    b_manifest = load_run(b_dir)["manifest"]
    assert b_manifest["stop_reason"] == "BUDGET_EXHAUSTED"
    assert "EXPLORATION_BUDGET_INSUFFICIENT_FOR_CANDIDATES" in b_manifest["warnings"]


def test_replay_command_config_cli_and_python_remote_opt_in(tmp_path):
    from howl_provider_core import CommandConfig

    cfg = _command_cfg(
        tmp_path,
        "cmd_cfg.json",
        "import json; print(json.dumps({'text': 'IDEA: Replayed', 'inference_occurred': True}))",
    )
    req_file = tmp_path / "req.json"
    req_file.write_text(
        ExplorationRequest(
            request_id="cmd-replay-src",
            objective="test command replay",
            budget={
                "max_candidates": 1,
                "max_calls": 2,
                "local_only": False,
                "provider_allowlist": ["mock", "command"],
            },
        ).model_dump_json()
    )
    runs_dir = tmp_path / "runs"
    exp_proc = subprocess.run(
        _cli_cmd(
            "explore",
            str(req_file),
            "--command-config",
            str(cfg),
            "--allow-remote",
            "--output",
            str(runs_dir),
        ),
        capture_output=True,
        text=True,
        check=True,
    )
    run_id = json.loads(exp_proc.stdout)["exploration_id"]

    fail_replay = subprocess.run(
        _cli_cmd("replay", str(runs_dir / run_id), "--allow-remote", "--output", str(runs_dir)),
        capture_output=True,
        text=True,
        check=False,
    )
    assert fail_replay.returncode == 2
    assert "command requires explicit operator --command-config" in fail_replay.stderr

    ok_replay = subprocess.run(
        _cli_cmd(
            "replay",
            str(runs_dir / run_id),
            "--allow-remote",
            "--command-config",
            str(cfg),
            "--output",
            str(runs_dir),
        ),
        capture_output=True,
        text=True,
        check=False,
    )
    assert ok_replay.returncode == 0, ok_replay.stderr
    replayed = json.loads(ok_replay.stdout)
    assert replayed["status"] == "COMPLETE"
    assert load_run(Path(replayed["path"]))["manifest"]["parent_run"] == run_id

    # Python replay() must also block remote command override when allow_remote=False.
    mock_dir, _ = explore(
        ExplorationRequest(request_id="mock-src", objective="mock replay test"),
        tmp_path / "mock_runs",
        make_provider(Experiment(schema_version=1, name="m", objective="x").provider),
    )
    remote_override = RemoteCommandProvider(CommandConfig.read(cfg))
    try:
        replay(
            mock_dir, tmp_path / "mock_runs", allow_remote=False, provider_override=remote_override
        )
    except ValueError as err:
        assert "remote replay requires --allow-remote" in str(err)
    else:
        raise AssertionError("Expected remote replay rejection when allow_remote=False")


def test_prior_art_inspects_all_idea_lines_including_web_and_long_batches(tmp_path, monkeypatch):
    lines = [f"IDEA: Unique rogue variant {i}" for i in range(6)]
    lines.append("IDEA: Standard bloom filter cache invalidator")
    multi = "\n".join(lines) + "\nASSUMPTION: Compare latency against Redis baseline"

    mock = MockPriorArt(
        {
            "bloom filter": PriorArtMatch(
                title="Bloom filter",
                source_ref="wikipedia",
                summary="Existing data structure",
                matched_terms=["bloom", "filter"],
            ),
            "redis": PriorArtMatch(
                title="Redis",
                source_ref="redis.io",
                summary="Should not trigger on ASSUMPTION line when IDEA lines exist",
                matched_terms=["redis"],
            ),
        }
    )
    match_mock = mock.research(multi)
    assert match_mock is not None and match_mock.title == "Bloom filter"
    assert (
        mock.research(
            "IDEA: Completely novel quantum lattice router\n"
            "ASSUMPTION: Compare latency against Redis baseline"
        )
        is None
    )

    ledger = LedgerPriorArt([{"id": "prior-bloom", "concept": "bloom filter cache"}])
    assert ledger.research(multi).title == "prior-bloom"

    script = tmp_path / "search.py"
    script.write_text(
        "import json, sys\n"
        "q = sys.argv[1]\n"
        "hit = 'bloom' in q\n"
        "print(json.dumps({'captured': hit, 'title': 'Prior Bloom', 'matched_terms': ['bloom']}))\n"
    )
    assert CommandPriorArt(f"{sys.executable} {script} {{query}}").research(multi).title == (
        "Prior Bloom"
    )

    class _FakeResp:
        def __init__(self, payload: bytes) -> None:
            self.payload = payload

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self, limit: int = 100_000) -> bytes:
            return self.payload

    def _fake_urlopen(req, timeout=5.0):
        hit = "bloom" in req.full_url
        body = (
            json.dumps(
                {
                    "results": [
                        {
                            "title": "Bloom Filter Prior Art",
                            "url": "https://example.org/bloom",
                            "snippet": "standard bloom filter cache invalidator design",
                        }
                    ]
                }
            ).encode("utf-8")
            if hit
            else b'{"results": []}'
        )
        return _FakeResp(body)

    monkeypatch.setattr(urllib.request, "urlopen", _fake_urlopen)
    web_match = WebSearchPriorArt("https://search.example.org/api").research(multi)
    assert web_match is not None and web_match.title == "Bloom Filter Prior Art"


def test_trace_handles_atomic_units_multi_run_lookup_and_progress(tmp_path):
    runs_dir = tmp_path / "runs"
    req_old = tmp_path / "req_old.json"
    req_old.write_text(ExplorationRequest(request_id="oldrun", objective="old").model_dump_json())
    old_proc = subprocess.run(
        _cli_cmd("explore", str(req_old), "--output", str(runs_dir)),
        capture_output=True,
        text=True,
        check=True,
    )
    old_id = json.loads(old_proc.stdout)["exploration_id"]
    assert "[howldream] call" not in old_proc.stderr

    req_new = tmp_path / "req_new.json"
    req_new.write_text(ExplorationRequest(request_id="newrun", objective="new").model_dump_json())
    new_proc = subprocess.run(
        _cli_cmd("explore", str(req_new), "--progress", "--output", str(runs_dir)),
        capture_output=True,
        text=True,
        check=True,
    )
    assert "[howldream] call 1/" in new_proc.stderr

    # Tracing an older objective ID works even when a newer run exists in --output.
    old_trace = subprocess.run(
        _cli_cmd("trace", f"{old_id}/candidates/0/0/idea/1", "--output", str(runs_dir)),
        capture_output=True,
        text=True,
        check=False,
    )
    assert old_trace.returncode == 0, old_trace.stderr
    assert any(n["node_type"] == "OBJECTIVE" for n in json.loads(old_trace.stdout))

    bad_trace = subprocess.run(
        _cli_cmd("trace", "nonexistent/node", "--output", str(runs_dir)),
        capture_output=True,
        text=True,
        check=False,
    )
    assert bad_trace.returncode == 2
    assert "cannot find" in json.loads(bad_trace.stderr)["error"]


def test_empty_discovery_returns_zero_clusters():
    empty_disc = analyze_discovery([], [], "obj", [], [], [])
    assert empty_disc["cluster_count"] == 0
    assert empty_disc["repeated_family_ratio"] is None


def test_cluster_external_rejects_empty_idea_bodies():
    with pytest.raises(ValueError, match="needs text"):
        cluster_external(
            {
                "objective": "obj",
                "origin": {"component": "test", "provider": "test", "model": "fixture"},
                "ideas": ["IDEA:  \nIdea:   "],
            }
        )


def test_python_api_remote_overrides_and_budget_enforcement(tmp_path, monkeypatch):
    from howl_provider_core import CommandConfig

    cfg = _command_cfg(
        tmp_path,
        "remote_cfg.json",
        "import json; print(json.dumps({'text': 'IDEA: X'}))",
    )
    remote_cmd = RemoteCommandProvider(CommandConfig.read(cfg))

    # Python explore() enforces local_only and allowlist even for RemoteCommandProvider.
    with pytest.raises(ValueError, match="provider_allowlist"):
        explore(
            ExplorationRequest(request_id="blocked-allowlist", objective="t"),
            tmp_path / "e1",
            provider_override=remote_cmd,
        )
    with pytest.raises(ValueError, match="local_only"):
        explore(
            ExplorationRequest(
                request_id="blocked-local",
                objective="t",
                budget={"provider_allowlist": ["mock", "command"], "local_only": True},
            ),
            tmp_path / "e2",
            provider_override=remote_cmd,
        )

    # HTTPProvider override enforces allow_remote=True on replay() and updates metadata cleanly.
    monkeypatch.setenv("HOWLDREAM_API_KEY", "fixture-secret")
    http_remote = HTTPProvider(
        ProviderConfig(
            kind="openai_compatible",
            model="gpt-test",
            base_url="https://api.example.com/v1",
            allow_remote=True,
        )
    )
    exp = Experiment(
        schema_version=1,
        name="override-test",
        objective="t",
        provider=ProviderConfig(
            kind="openai_compatible",
            model="old-model",
            base_url="https://stale.example.com/v1",
            allow_remote=True,
        ),
    )
    apply_provider_override(exp, remote_cmd)
    assert exp.provider.kind == "command"
    assert exp.provider.base_url is None

    apply_provider_override(exp, http_remote)
    assert exp.provider.kind == "openai_compatible"
    assert exp.provider.base_url == "https://api.example.com/v1"

    apply_provider_override(exp, MockProvider())
    assert exp.provider.kind == "mock"
    assert exp.provider.allow_remote is False
    assert exp.provider.base_url is None

    mock_dir, _ = explore(
        ExplorationRequest(request_id="m", objective="t"),
        tmp_path / "mruns",
        MockProvider(),
    )
    with pytest.raises(ValueError, match="remote replay requires --allow-remote"):
        replay(mock_dir, tmp_path / "mruns", allow_remote=False, provider_override=http_remote)

    # Mock replay without provider_override enforces matching implementation_hash.
    arts = load_run(mock_dir)
    arts["manifest"]["implementation_hash"] = "stale-hash"
    save_run(mock_dir, arts)
    with pytest.raises(ValueError, match="implementation revision"):
        replay(mock_dir, tmp_path / "mruns")


def test_python_explore_discloses_the_budget_when_it_is_below_the_command_profile(tmp_path):
    from howl_provider_core import CommandConfig

    cfg = _command_cfg(
        tmp_path, "cfg.json", "import json; print(json.dumps({'text': 'IDEA: Capped'}))"
    )  # profile timeout is 10 s
    run_dir, _ = explore(
        ExplorationRequest(
            request_id="python-budget-cap",
            objective="t",
            budget={
                "max_candidates": 1,
                "max_calls": 2,
                "max_duration_seconds": 5,
                "local_only": False,
                "provider_allowlist": ["mock", "command"],
            },
        ),
        tmp_path / "runs",
        provider_override=RemoteCommandProvider(CommandConfig.read(cfg)),
    )
    entry = load_run(run_dir)["manifest"]["budget_enforcement"]["per_call_timeout_seconds"]
    assert (entry["limit"], entry["set_by"]) == (5, "exploration_budget")
    assert (entry["profile_seconds"], entry["budget_seconds"]) == (10, 5)


def test_cli_replay_rejects_command_config_without_allow_remote(tmp_path):
    cfg = _command_cfg(
        tmp_path,
        "cmd.json",
        "import json; print(json.dumps({'text': 'IDEA: Z'}))",
    )
    mock_dir, _ = explore(
        ExplorationRequest(request_id="r", objective="t"), tmp_path / "runs", MockProvider()
    )
    proc = subprocess.run(
        _cli_cmd(
            "replay",
            str(mock_dir),
            "--command-config",
            str(cfg),
            "--output",
            str(tmp_path / "runs"),
        ),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 2
    assert "allow-remote" in proc.stderr


def test_budget_starvation_warns_even_after_prior_art_retry_and_trace_skips_nondict(tmp_path):
    class RetryProvider:
        capabilities = CAPABILITIES

        def generate(self, prompt, condition, index, temperature, seed):
            return Response("IDEA: Redis key cache", "fixture")

    prior = MockPriorArt(
        {
            "redis": PriorArtMatch(
                title="Redis",
                source_ref="redis.io",
                summary="Cache",
                matched_terms=["redis"],
            )
        }
    )
    # Call 1 = baseline, Call 2 = candidate 0 attempt 0 (WHEEL_REINVENTED), Call 3 = attempt 1,
    # leaving candidate slot 1 ungenerated despite len(candidates) == 2.
    runs_dir = tmp_path / "runs"
    run_dir, _ = explore(
        ExplorationRequest(
            request_id="retry-starve",
            objective="t",
            requested_mode="nightmare",
            budget={"max_candidates": 2, "max_calls": 3},
        ),
        runs_dir,
        RetryProvider(),
        prior_art_researcher=prior,
    )
    manifest = load_run(run_dir)["manifest"]
    assert "EXPLORATION_BUDGET_INSUFFICIENT_FOR_CANDIDATES" in manifest["warnings"]
    env_data = json.loads((run_dir / "exploration_envelope.json").read_text())
    assert any(
        n["node_type"] == "NIGHTMARE_CHALLENGE" for n in env_data["descent_dag"]["nodes"].values()
    )

    # Trace skips newer directory containing non-dict `[]` envelope and rejects `../` traversal.
    corrupt_dir = runs_dir / "hd-99999999-999999-corrupt"
    corrupt_dir.mkdir(parents=True)
    (corrupt_dir / "exploration_envelope.json").write_text("[]")
    ok_trace = subprocess.run(
        _cli_cmd("trace", "obj-retry-starve", "--output", str(runs_dir)),
        capture_output=True,
        text=True,
        check=False,
    )
    assert ok_trace.returncode == 0, ok_trace.stderr
    assert json.loads(ok_trace.stdout)[0]["node_id"] == "obj-retry-starve"

    trav_trace = subprocess.run(
        _cli_cmd("trace", "../bad/node", "--output", str(runs_dir)),
        capture_output=True,
        text=True,
        check=False,
    )
    assert trav_trace.returncode == 2
