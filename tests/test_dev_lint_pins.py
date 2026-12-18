"""CI lint tools are pinned so a new upstream release cannot fail main on unchanged code.

mypy 2.5 broke main on 2026-12-18 with no code change (fixed in PR 35). The dev extra and
CI must keep mypy, ruff and flake8 at exact versions, and CI must not install them outside the
pins. To raise a pin deliberately, see CONTRIBUTING.md "Raising the lint tool pins".
"""

from pathlib import Path

try:
    import tomllib
except ImportError:  # pragma: no cover - Python 3.10 fallback
    import tomli as tomllib

ROOT = Path(__file__).resolve().parents[1]
PINNED = {"mypy": "2.5.0", "ruff": "0.17.8", "flake8": "7.5.0"}


def _dev_extra() -> list[str]:
    with open(ROOT / "pyproject.toml", "rb") as f:
        data = tomllib.load(f)
    return data["project"]["optional-dependencies"]["dev"]


def test_lint_tools_are_exactly_pinned_in_dev_extra():
    requirements = _dev_extra()
    for name, version in PINNED.items():
        matches = [r for r in requirements if r.split("[")[0].strip().startswith(name)]
        assert len(matches) == 1, f"{name} must appear exactly once in the dev extra"
        assert matches[0] == f"{name}=={version}", (
            f"{name} must be pinned with == in the dev extra, found {matches[0]!r}"
        )


def test_ci_does_not_install_lint_tools_outside_the_pins():
    workflow = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    for name in PINNED:
        for line in workflow.splitlines():
            stripped = line.strip()
            if stripped.startswith(("- run:", "run:")) and "pip" in stripped:
                assert name not in stripped.split("install", 1)[-1], (
                    f"CI installs {name} outside the dev extra pin: {stripped!r}"
                )
