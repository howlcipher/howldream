"""Relocated virtual environments are detected with an actionable repair (issue #6).

A venv created under one mount path stores absolute shebangs and editable paths; used
from another mount path, `howldream` and `howl_provider_core` silently disappear and the
README quickstart test fails. scripts/dev_env.py detects this without touching the venv.
"""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("dev_env", ROOT / "scripts" / "dev_env.py")
dev_env = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(dev_env)

pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="POSIX venv layout")


def _fake_venv(tmp_path: Path, interpreter: str, editable: str) -> Path:
    env = tmp_path / "venv"
    (env / "bin").mkdir(parents=True)
    (env / "bin" / "howldream").write_text(f"#!{interpreter}\nimport sys\n")
    (env / "bin" / "activate").write_text("# not a script with a shebang\n")
    site = env / "lib" / "python3.14" / "site-packages"
    site.mkdir(parents=True)
    (site / "__editable__.howldream-0.4.5.pth").write_text(editable + "\n")
    return env


def test_relocated_venv_reports_dead_shebangs_and_editable_paths(tmp_path):
    env = _fake_venv(
        tmp_path, "/nonexistent/old-mount/.venv/bin/python3", "/nonexistent/old-mount/src"
    )
    problems = dev_env.stale_paths(env)
    assert any("howldream: interpreter /nonexistent/old-mount" in p for p in problems)
    assert any("editable path /nonexistent/old-mount/src" in p for p in problems)
    assert not any(p.startswith("activate") for p in problems)


def test_healthy_paths_report_nothing(tmp_path):
    env = _fake_venv(tmp_path, sys.executable, str(ROOT / "src"))
    assert dev_env.stale_paths(env) == []


def test_check_cli_exits_nonzero_with_advice(tmp_path, capsys):
    env = _fake_venv(tmp_path, "/nonexistent/python3", "/nonexistent/src")
    assert dev_env.main(["check", "--venv", str(env)]) == 1
    report = json.loads(capsys.readouterr().out)
    assert report["stale"] and "recreate it" in report["advice"]


def test_check_missing_venv_advises_create(tmp_path, capsys):
    assert dev_env.main(["check", "--venv", str(tmp_path / "absent")]) == 1
    assert "dev_env.py create" in json.loads(capsys.readouterr().out)["advice"]


def test_create_refuses_to_overwrite_a_stale_venv(tmp_path):
    env = _fake_venv(tmp_path, "/nonexistent/python3", "/nonexistent/src")
    with pytest.raises(SystemExit, match="refusing to delete"):
        dev_env.create(env, siblings=False, local_provider_core=False)
    assert (env / "bin" / "howldream").exists()


def test_dangling_python_symlink_is_reported(tmp_path):
    env = _fake_venv(tmp_path, sys.executable, str(ROOT / "src"))
    (env / "bin" / "python").symlink_to(tmp_path / "gone" / "python3")
    report = dev_env.check(env)
    assert any("symlink target" in p for p in report["stale"])


def test_create_probes_imports_before_calling_a_venv_healthy(tmp_path, capsys):
    """A venv without stale paths but without howldream is not healthy."""
    env = _fake_venv(tmp_path, sys.executable, str(ROOT / "src"))
    (env / "bin" / "python").write_text("#!/bin/sh\nexit 1\n")
    (env / "bin" / "python").chmod(0o755)
    with pytest.raises(SystemExit, match="refusing to delete"):
        dev_env.create(env, siblings=False, local_provider_core=False)
