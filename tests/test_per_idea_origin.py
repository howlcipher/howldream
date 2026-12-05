"""Mixed-provider external batches keep each idea's own provenance (backlog #10).

Claude Opus WoW mission: clustering Claude and Hydrogen ideas together forced a single
batch origin of "mixed", erasing which model wrote which idea.
"""

import pytest

from howldream.participation import cluster_external, export_external

BATCH = {"component": "mission-orchestrator", "provider": None, "model": None}
CLAUDE = {"component": "claude-code", "provider": "anthropic", "model": "claude-opus-5-5"}
HYDROGEN = {"component": "agy", "provider": "google", "model": "gemini-4-hydrogen"}


def _payload():
    return {
        "objective": "cache designs",
        "origin": BATCH,
        "ideas": [
            {"id": "c1", "text": "Prefetch hot keys during idle windows", "origin": CLAUDE},
            {"id": "h1", "text": "Write-behind buffer with crash journal", "origin": HYDROGEN},
            {"id": "b1", "text": "Admission filter using a count-min sketch"},
        ],
    }


def test_units_keep_their_own_origin_and_fall_back_to_batch():
    result = cluster_external(_payload())
    by_supplied = {u["supplied_id"]: u["origin"] for u in result["units"]}
    assert by_supplied["c1"]["model"] == "claude-opus-5-5"
    assert by_supplied["h1"]["model"] == "gemini-4-hydrogen"
    assert by_supplied["b1"]["component"] == "mission-orchestrator"


def test_participation_is_recorded_per_origin():
    result = cluster_external(_payload())
    clustered = [p for p in result["participation"] if p["operation"] == "CLUSTERED"]
    assert {(p["origin_model"], p["subject_count"]) for p in clustered} == {
        ("claude-opus-5-5", 1),
        ("gemini-4-hydrogen", 1),
        (None, 1),
    }
    assert result["generated_by_howldream"] == 0


def test_export_keeps_the_selected_units_origin():
    result = cluster_external(_payload())
    unit = next(u for u in result["units"] if u["supplied_id"] == "h1")
    handoff = export_external(result, unit["id"])
    assert handoff["provenance"]["origin"]["model"] == "gemini-4-hydrogen"


def test_idea_cannot_claim_howldream_origin():
    payload = _payload()
    payload["ideas"][0]["origin"] = {"component": "howldream"}
    with pytest.raises(ValueError, match="cannot claim howldream"):
        cluster_external(payload)


def test_origin_changes_the_discovery_identity():
    a = cluster_external(_payload())["discovery_id"]
    payload = _payload()
    payload["ideas"][0]["origin"] = HYDROGEN
    assert cluster_external(payload)["discovery_id"] != a
