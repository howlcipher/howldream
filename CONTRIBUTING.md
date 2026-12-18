# Contributing

Keep experiments local-first and bounded. New behavior needs a failing contract
test before implementation. Never promote generated text into evidence, approval,
or execution authority. Classifier additions need failures and grounded controls.
Preserve uncertainty and scorer types.

Run README verification commands. Update README and change_log.md, use signed
conventional commits, and retain precise evidence. No paid credentials in CI.

## Development environment

Virtual environments are not relocatable: console-script shebangs and editable-install
paths are absolute. A `.venv` created under one mount path breaks when the same checkout
is opened under another (for example a host path and a container bind mount): the
`howldream` entry point and `howl_provider_core` appear to be missing and the README
quickstart test fails. Diagnose and rebuild per checkout path instead of editing paths:

```bash
python3 scripts/dev_env.py check                 # reports stale shebangs/editable paths
python3 scripts/dev_env.py create --venv .venv-local --siblings
.venv-local/bin/python -m pytest -q              # full suite, nothing deselected
```

`--siblings` installs `../howlcreate` and `../howlproof` when present so the cross-repo
integration tests run instead of skipping (set `HOWLPROOF_BIN` and `HOWLPROOF_PYTHON` to
that venv's `howlproof` and `python`). `--local-provider-core` uses `../howl-provider-core`
in editable mode instead of the pinned release. `create` never deletes an existing venv.


## Raising the lint tool pins

`mypy`, `ruff`, `flake8` and the `types-PyYAML` stubs mypy reads are pinned with `==` in the `dev` extra of `pyproject.toml`, and CI
installs them only through `pip install -e '.[dev]'`. An unpinned upgrade can fail `main`
on unchanged code, so new releases are adopted deliberately:

1. Change the version in `pyproject.toml` (`mypy==X`, `ruff==Y`, `flake8==Z`, `types-PyYAML==W`) and keep it exact.
2. Install it locally in a clean venv: `pip install -e '.[dev]'`.
3. Run the same gates CI runs and fix every finding in the same change:

   ```bash
   ruff format --check src tests scripts
   ruff check src tests scripts
   mypy
   flake8 src tests --max-line-length=100 --extend-ignore=E203,W503
   ```

4. Update the pinned versions in `tests/test_dev_lint_pins.py` to match, so the guard
   test keeps asserting the new pins.
5. Note the bump in `change_log.md` under Unreleased.

Do not add a separate `pip install` line for any of these tools to CI; it would bypass
the pins.
