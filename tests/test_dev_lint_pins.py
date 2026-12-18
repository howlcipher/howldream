"""CI lint tools are pinned so a new upstream release cannot fail main on unchanged code.

mypy 2.5 broke main on 2026-12-18 with no code change (fixed in PR 35). The dev extra must
keep the lint tools and the stubs mypy reads at exact versions, and CI must not install
any of them outside the pins. To raise a pin deliberately, see CONTRIBUTING.md
"Raising the lint tool pins".
"""

import re
import tomllib
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PINNED = {
    "mypy": "2.5.0",
    "ruff": "0.17.8",
    "flake8": "7.5.0",
    "types-pyyaml": "6.0.12.20261217",
}
_NAME = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)")


def _normalize(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _requirement_name(requirement: str) -> str:
    match = _NAME.match(requirement)
    assert match, f"unparseable requirement {requirement!r}"
    return _normalize(match.group(1))


def _dev_extra() -> list[str]:
    with open(ROOT / "pyproject.toml", "rb") as f:
        data = tomllib.load(f)
    return data["project"]["optional-dependencies"]["dev"]


def _run_scripts() -> list[str]:
    path = ROOT / ".github" / "workflows" / "ci.yml"
    workflow = yaml.safe_load(path.read_text(encoding="utf-8"))
    return [
        step["run"]
        for job in workflow["jobs"].values()
        for step in job.get("steps", [])
        if isinstance(step, dict) and isinstance(step.get("run"), str)
    ]


def _installed_names(script: str) -> set[str]:
    names: set[str] = set()
    for line in script.splitlines():
        words = line.split()
        if "pip" not in " ".join(words[:3]) or "install" not in words:
            continue
        for word in words[words.index("install") + 1 :]:
            word = word.strip("'\"")
            if word.startswith(("-", ".")) or "/" in word:
                continue
            match = _NAME.match(word)
            if match:
                names.add(_normalize(match.group(1)))
    return names


def test_lint_tools_are_exactly_pinned_in_dev_extra():
    requirements = _dev_extra()
    for name, version in PINNED.items():
        matches = [r for r in requirements if _requirement_name(r) == name]
        assert len(matches) == 1, f"{name} must appear exactly once in the dev extra"
        pinned = re.sub(r"\s+", "", matches[0]).split("==", 1)
        assert len(pinned) == 2 and pinned[1] == version, (
            f"{name} must be pinned with =={version} in the dev extra, found {matches[0]!r}"
        )


def test_ci_installs_the_dev_extra():
    assert any(".[dev]" in script for script in _run_scripts()), "CI must install '.[dev]'"


def test_ci_does_not_install_lint_tools_outside_the_pins():
    for script in _run_scripts():
        leaked = _installed_names(script) & set(PINNED)
        assert not leaked, f"CI installs {sorted(leaked)} outside the dev extra pins: {script!r}"


def test_install_scanner_matches_exact_names_only():
    assert _installed_names("pip install -U mypy") == {"mypy"}
    scanned = _installed_names("python -m pip install ruff-lsp flake8-bugbear")
    assert scanned == {"ruff-lsp", "flake8-bugbear"}
    script = "echo hi\npip install --upgrade pip setuptools\npip install 'ruff==1'"
    assert _installed_names(script) == {"pip", "setuptools", "ruff"}
    assert _installed_names("pip install -e '.[dev]'") == set()
