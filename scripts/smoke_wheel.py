"""Install and exercise a HowlDream wheel in a clean environment."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def smoke(wheel: Path) -> None:
    env = {key: value for key, value in os.environ.items() if not key.startswith("PYTHON")}
    env["HOWL_FORBID_LOCAL_INFERENCE"] = "1"

    with TemporaryDirectory(prefix="howldream-wheel-") as directory:
        outside = Path(directory)
        virtualenv = outside / "venv"
        subprocess.run(
            [sys.executable, "-I", "-m", "venv", str(virtualenv)],
            cwd=outside,
            env=env,
            check=True,
            timeout=60,
        )
        scripts = virtualenv / ("Scripts" if os.name == "nt" else "bin")
        python = scripts / ("python.exe" if os.name == "nt" else "python")
        console = scripts / ("howldream.exe" if os.name == "nt" else "howldream")
        subprocess.run(
            [str(python), "-I", "-m", "pip", "install", "--disable-pip-version-check", str(wheel)],
            cwd=outside,
            env=env,
            check=True,
            timeout=180,
        )

        module = [str(python), "-I", "-m", "howldream"]
        launchers = (module, [str(console)])
        common = {"cwd": outside, "env": env, "timeout": 30}
        for launcher in launchers:
            subprocess.run([*launcher, "--help"], check=True, **common)

        module_interop = subprocess.check_output([*module, "interop", "--json"], **common)
        console_interop = subprocess.check_output([str(console), "interop", "--json"], **common)
        if json.loads(module_interop) != json.loads(console_interop):
            raise SystemExit("Installed module and console descriptors differ")

        experiment = outside / "experiment.json"
        experiment.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "name": "wheel_fixture",
                    "objective": "Compare two estimates",
                    "hypothesis": "The estimates may differ",
                }
            ),
            encoding="utf-8",
        )
        invalid = outside / "invalid.json"
        invalid.write_text("{}", encoding="utf-8")
        errors = []
        for launcher in launchers:
            validated = subprocess.check_output([*launcher, "validate", str(experiment)], **common)
            if json.loads(validated) != {
                "valid": True,
                "artifact_type": "experiment",
                "name": "wheel_fixture",
            }:
                raise SystemExit("Installed CLI did not validate the smoke fixture")
            result = subprocess.run(
                [*launcher, "validate", str(invalid)],
                check=False,
                capture_output=True,
                **common,
            )
            if result.returncode != 2 or result.stdout:
                raise SystemExit("Installed CLI failed to reject the invalid smoke fixture")
            errors.append(json.loads(result.stderr))
        if errors[0] != errors[1] or "error" not in errors[0]:
            raise SystemExit("Installed module and console errors differ")

        # DreamBench loads packaged fixtures, so this also checks wheel data.
        subprocess.run(
            [*module, "benchmark", "run", "dreambench", "--split", "development"],
            cwd=outside,
            env=env,
            check=True,
            timeout=30,
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path)
    args = parser.parse_args()
    smoke(args.wheel.resolve(strict=True))


if __name__ == "__main__":
    main()
