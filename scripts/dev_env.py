"""Create or check a checkout-local development environment.

Virtual environments are not relocatable: console-script shebangs and editable-install
`.pth` files store absolute paths. A venv created under one mount path (for example a
host path) breaks when the same checkout is used under another (for example a container
bind mount): `howldream` is "missing" and the sibling provider core is not importable.

    python3 scripts/dev_env.py check [--venv PATH]
    python3 scripts/dev_env.py create [--venv PATH] [--siblings] [--local-provider-core]

`create` builds a fresh venv for the current checkout path and installs `.[dev]` from
the pinned dependencies. `--siblings` also installs sibling checkouts of the Howl
ecosystem (`../howlcreate`, `../howlproof`) when they exist, so the cross-repo
integration tests run instead of skipping. `--local-provider-core` installs
`../howl-provider-core` in editable mode instead of the pinned release.
`check` reports stale paths and exits 1 when the venv must be recreated.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIBLINGS = ("howlcreate", "howlproof")


def _scripts_dir(env: Path) -> Path:
    return env / ("Scripts" if sys.platform == "win32" else "bin")


def stale_paths(env: Path) -> list[str]:
    """Absolute paths recorded in the venv that no longer exist on this filesystem view."""
    problems: list[str] = []
    for script in sorted(_scripts_dir(env).glob("*")):
        if not script.is_file():
            continue
        try:
            first = script.read_bytes().split(b"\n", 1)[0]
        except OSError:
            continue
        if first.startswith(b"#!/"):
            interpreter = first[2:].decode(errors="replace").split()[0]
            if not Path(interpreter).exists():
                problems.append(f"{script.name}: interpreter {interpreter} does not exist")
    for pth in sorted(env.glob("lib*/python*/site-packages/__editable__*.pth")):
        for line in pth.read_text().splitlines():
            line = line.strip()
            if line.startswith("/") and not Path(line).exists():
                problems.append(f"{pth.name}: editable path {line} does not exist")
    return problems


def check(env: Path) -> dict:
    python = _scripts_dir(env) / "python"
    report = {"venv": str(env), "exists": env.is_dir(), "stale": [], "howldream": None}
    if not report["exists"]:
        report["advice"] = f"no venv; run: python3 scripts/dev_env.py create --venv {env}"
        return report
    report["stale"] = stale_paths(env)
    if python.is_symlink() and not python.exists():
        report["stale"].append(f"{python.name}: symlink target {python.resolve()} does not exist")
    elif python.exists():
        probe = subprocess.run(
            [
                str(python),
                "-c",
                "import howldream, howl_provider_core; print(howldream.__version__)",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        report["howldream"] = probe.stdout.strip() or None
        if probe.returncode:
            report["stale"].append("howldream or howl_provider_core is not importable")
    if report["stale"]:
        report["advice"] = (
            "this venv was created at another path and is not relocatable; recreate it: "
            f"python3 scripts/dev_env.py create --venv {env}"
        )
    return report


def create(env: Path, siblings: bool, local_provider_core: bool) -> int:
    if env.exists() and any(env.iterdir()):
        report = check(env)
        if not report["stale"]:
            print(json.dumps({**report, "status": "exists and is healthy"}))
            return 0
        raise SystemExit(
            f"{env} exists with stale paths; move it aside or pass another --venv "
            "(refusing to delete an existing environment)"
        )
    venv.EnvBuilder(with_pip=True, clear=False).create(env)
    python = str(_scripts_dir(env) / "python")
    pip = [python, "-m", "pip", "install", "-q"]
    subprocess.run([*pip, "--upgrade", "pip"], check=True)
    subprocess.run([*pip, "-e", f"{ROOT}[dev]"], check=True, cwd=ROOT)
    extras: list[str] = []
    if local_provider_core and (ROOT.parent / "howl-provider-core").is_dir():
        extras += ["-e", str(ROOT.parent / "howl-provider-core")]
    if siblings:
        extras += [
            arg
            for name in SIBLINGS
            if (ROOT.parent / name).is_dir()
            for arg in ("-e", str(ROOT.parent / name))
        ]
    if extras:
        subprocess.run([*pip, *extras], check=True, cwd=ROOT)
    report = check(env)
    print(json.dumps(report, indent=2))
    return 1 if report["stale"] else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="action", required=True)
    for name in ("check", "create"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--venv", type=Path, default=ROOT / ".venv")
        if name == "create":
            cmd.add_argument("--siblings", action="store_true")
            cmd.add_argument("--local-provider-core", action="store_true")
    args = parser.parse_args(argv)
    env = args.venv.resolve()
    if args.action == "check":
        report = check(env)
        print(json.dumps(report, indent=2))
        return 1 if report["stale"] or not report["exists"] else 0
    return create(env, args.siblings, args.local_provider_core)


if __name__ == "__main__":
    raise SystemExit(main())
