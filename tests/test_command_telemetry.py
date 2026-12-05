"""Verify persisted command telemetry with offline synthetic responses."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from howldream.artifacts import load_run


@pytest.mark.parametrize("adapter", ["generic-json", "raw-text"])
def test_command_telemetry_survives_run_persistence(tmp_path, adapter):
    experiment = tmp_path / "experiment.json"
    experiment.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "name": "command_telemetry",
                "objective": "Compare queue estimates",
                "hypothesis": "A second approach is available",
                "baseline": {"candidates": 1},
                "generation": {"candidates": 1},
            }
        )
    )
    text = "IDEA: Compare queue estimates against observed wait times."
    usage = {"input_tokens": 12, "output_tokens": 8, "cached_input_tokens": 4}
    reported = {
        "text": text,
        "model": "fixture-reported",
        "provider": "fixture-provider",
        "usage": usage,
        "inference_occurred": True,
        "cost": 0.25,
        "request_id": "fixture-request",
    }
    structured = adapter == "generic-json"
    response = json.dumps(reported) if structured else text
    profile = tmp_path / "provider.json"
    profile.write_text(
        json.dumps(
            {
                "argv": [sys.executable, "-c", f"print({response!r})"],
                "remote": True,
                "adapter": adapter,
                "model": "fixture-requested",
            }
        )
    )

    process = subprocess.run(
        [
            sys.executable,
            "-m",
            "howldream.cli",
            "run",
            str(experiment),
            "--command-config",
            str(profile),
            "--allow-remote",
            "--output",
            str(tmp_path / "runs"),
        ],
        env={**os.environ, "HOWL_FORBID_LOCAL_INFERENCE": "1"},
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert process.returncode == 0, process.stderr
    artifacts = load_run(Path(json.loads(process.stdout)["path"]))
    assert artifacts["manifest"]["authority"] == "NONE"
    assert artifacts["manifest"]["call_count"] == 2
    assert artifacts["manifest"]["observed_models"] == (["fixture-reported"] if structured else [])
    assert len(artifacts["baseline"]) == len(artifacts["candidates"]) == 1
    for row in artifacts["baseline"] + artifacts["candidates"]:
        execution = row["execution"]
        assert row["text"].strip() == text
        assert row["model"] == ("fixture-reported" if structured else "unknown")
        assert row["usage"] == (usage if structured else None)
        assert row["latency_seconds"] >= 0
        assert execution["adapter"] == adapter
        assert execution["requested_model"] == "fixture-requested"
        assert execution["model"] == (reported["model"] if structured else None)
        assert execution["actual_provider"] == (reported["provider"] if structured else "command")
        assert execution["usage"] == (usage if structured else None)
        assert execution["cost"] == (reported["cost"] if structured else None)
        assert execution["request_id"] == (reported["request_id"] if structured else None)
        assert execution["inference_occurred"] is (True if structured else None)
