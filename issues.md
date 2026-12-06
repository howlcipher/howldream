# Backlog

Known gaps and follow-up work, ranked highest-value first. Opened 2026-09-11 during
a full audit of the Milestone Four "controlled native ecosystem integration" claims
(0.4.0), which turned out to be significantly overstated relative to what actually
exists and is CI-exercised in the sibling repos. See `change_log.md` (0.4.1) for the
correction this backlog follows from. When picking up an item, re-verify its status
against the live repos before starting — this audit is a point-in-time snapshot.

## Ranked backlog

| # | Item | Status | Owner repo(s) |
| --- | --- | --- | --- |
| 1 | [Publish JSON Schema for the `howl.*` contracts](#1-publish-json-schema-for-the-howl-contracts) | Closed (2026-09-12) | howldream, howlframe |
| 2 | [Close the HowlPlane-side CI-exercise gap for `howldream`](#2-close-the-howlplane-side-ci-exercise-gap-for-howldream) | Closed (2026-09-12) | howlplane |
| 3 | [Merge the HowlFrame candidate_evaluator branch](#3-merge-the-howlframe-candidate_evaluator-branch) | Closed (2026-09-11) | howlframe |
| 4 | [Replace the one-off dogfood run with a repeatable, path-agnostic reproduction](#4-replace-the-one-off-dogfood-run-with-a-repeatable-path-agnostic-reproduction) | Open | howldream |
| 5 | [Sibling `howl-provider-core` CLI adapter & timeout classification gaps](#5-sibling-howl-provider-core-cli-adapter--timeout-classification-gaps-from-2026-12-02-dogfooding) | Closed locally (`howl-provider-core@4931128`, unpushed) | howl-provider-core |
| 6 | [Local environment `.venv` mount drift, dependency CVEs, & Playwright revision](#6-local-environment-venv-mount-drift-dependency-cves--playwright-revision-from-2026-12-02-dogfooding) | Closed (2026-12-03: root cause documented, `scripts/dev_env.py check/create`) | local env |
| 7 | [Optional `explore --from-candidate` + request-file config merging](#7-optional-explore---from-candidate--request-file-config-merging) | Open | howldream |
| 8 | [Persistent cross-session discovery catalog](#8-persistent-cross-session-discovery-catalog) | Closed (2026-12-05, `feat/discovery-catalog`: `catalog`, `explore --catalog --novelty-policy`) | howldream |
| 9 | [Pluggable semantic/fingerprint comparator for clustering and dedup](#9-pluggable-semanticfingerprint-comparator-for-clustering-and-dedup) | Partially implemented (comparators and comparebench landed; F1 above lexical on WoW labels and a CI benchmark are not met) | howldream |
| 10 | [Per-idea origin in `cluster --external`](#10-per-idea-origin-in-cluster---external) | Closed (2026-12-05, per-idea origin in `cluster --external`) | howldream |
| 11 | [Evidence freshness and supersession](#11-evidence-freshness-and-supersession) | Closed (2026-12-05, `evidence` registry; run warnings name the superseding version) | howldream |
| 12 | [Structured candidate output mode](#12-structured-candidate-output-mode) | Closed (2026-12-05, `output_schema`, repairs, validators, exports) | howldream |
| 13 | [Provider subprocess orphaned on hard kill; per-call cap and limit message](#13-provider-subprocess-orphaned-on-hard-kill-per-call-cap-and-limit-message) | Closed (released in howl-provider-core v0.3.0; HowlDream pins v0.3.0) | howl-provider-core |
| 14 | [Resume a run from its checkpoint](#14-resume-a-run-from-its-checkpoint) | Closed (2026-12-05, `howldream resume`) | howldream |
| 15 | [Single call ledger and slot runner in the engine](#15-single-call-ledger-and-slot-runner-in-the-engine) | Open (P2) | howldream |
| 16 | [Cap command calls at the exploration budget](#16-cap-command-calls-at-the-exploration-budget) | Open (P2) | howldream, howl-provider-core |
| 17 | [Prompt template version guard](#17-prompt-template-version-guard) | Closed (2026-12-05, `tests/test_template_version.py`) | howldream |
| 18 | [Minimum judged candidates before novelty trends](#18-minimum-judged-candidates-before-novelty-trends) | Open (P3) | howldream |
| 19 | [Cross-pollination novelty policy](#19-cross-pollination-novelty-policy) | Open (P3) | howldream |

## Details

### 1. Publish JSON Schema for the `howl.*` contracts

**Symptom:** `howl.exploration/v1`, `howl.candidate/v1`, `howl.assessment/v1`,
`howl.exploration_result/v1`, and `howl.development_result/v1` are defined only as
Pydantic models in `src/howldream/contracts.py`. There is no `.schema.json` (or
OpenAPI/protobuf) artifact anywhere in this repo or the sibling repos. Consumers
(HowlPlane, HowlCreate) get this contract only by directly importing the Python
package — confirmed by checking `howlplane/schemas/` (14 files, none matching) and
finding no equivalent schema files in howlcreate or howlrelay.

**Why it matters:** this is the structural root cause of items 2 above (the CI gaps)
— a consumer can't validate a `howl.candidate/v1` envelope without either importing
`howldream` directly (which is what's missing/untested today) or trusting an informal
dict-shape match (which is what HowlPlane's `DeterministicTestExplorationProvider`
and HowlRelay's file-reading adapter currently do). Compare to how HowlProof vendors
HowlPlane's JSON Schemas (`howlplane/schemas/*.schema.json`) and tests against them —
that pattern lets a consumer validate the contract without a Python dependency at all.

**Fix:** generate `.schema.json` files from the existing Pydantic models via
`model_json_schema()` (add a small `scripts/generate_schemas.py` and a CI check that
fails if the checked-in schemas drift from the models), publish them under e.g.
`schemas/` in this repo, and vendor copies into howlplane/howlcreate/howlrelay the way
HowlProof's schemas are vendored. This does not require any of the three consumers to
add a Python dependency on `howldream`.

**Acceptance:** a schema file exists per contract, is regenerated (not hand-edited),
and at least one sibling repo validates an envelope against the vendored copy in its
own test suite without importing `howldream`.

**Closed (2026-09-12):** `scripts/generate_schemas.py` generates all five
`schemas/howl.*.v1.schema.json` files from `src/howldream/contracts.py`
(`model_json_schema()`), with `--check` drift detection wired into `.github/workflows/ci.yml`.
`schemas/README.md` documents the authoritative source, the vendoring architecture
decision (vendored copies pinned to a commit — see that file for the full comparison),
and the versioning/evolution policy. The previously-untyped `provenance: dict[str, Any]`
field on all five envelopes was replaced with a typed (but deliberately
`additionalProperties: true`) `Provenance` model — see `AUTHORITY_INVARIANT.md` for why
that field alone stays open while the rest of each envelope stays closed.
`tests/test_authority_invariants.py` proves the authority/trust/execution-authority/
disposition/verification-status/schema-version invariants at both the Pydantic layer
and the generated-schema layer (100 tests, this repo). Acceptance criterion met:
`howlframe` (PR #41, merged) vendored the schemas (`contracts/howl/`, pinned to
`howldream@bd10b18`) and added a pure-Go `contract_test.go` that validates a real
envelope and rejects forged/malformed ones — no Python, no `howldream` import, no
network access at test time. `howlplane` also vendored `howl.exploration_result.v1`
(see item 2) as a second consumer. `howlcreate`/`howlrelay` are not yet vendored
consumers — lower priority now that the acceptance bar (at least one real,
independent consumer) is met; revisit if either repo needs schema validation for its
own reasons.

### 2. Close the HowlPlane-side CI-exercise gap for `howldream`

**Symptom:** `howlplane/src/control_plane/howldream_runner.py`'s
`NativeHowlDreamProvider.explore()` does a real `from howldream.contracts import
ExplorationRequest` / `from howldream.engine import explore`, but `howldream` is not
a declared dependency in HowlPlane's `pyproject.toml` and is not installed in
HowlPlane's CI (`test.yml` only runs `pip install .[all,dev]`). HowlPlane's own tests
(`tests/test_howldream_integration.py`) inject a `DeterministicTestExplorationProvider`
fake instead. This is the same class of gap as the HowlCreate↔HowlDream one this repo
just closed (see the 0.4.1 change log entry and the `ecosystem-integration` CI job),
but on the other repo and still open.

**Fix (owned by howlplane, mirror what this repo just did in `ecosystem-integration`
in `.github/workflows/ci.yml`):** add a CI job to howlplane that installs a pinned
`howldream` commit (`pip install "git+https://github.com/howlcipher/howldream.git@<ref>"`)
and asserts `NativeHowlDreamProvider.explore()` succeeds against the real package
before running its integration test suite.

**Acceptance:** HowlPlane's CI fails if the real `howldream` import breaks, not just
if the fake provider's contract shape changes.

**Closed (2026-09-12):** howlplane PR #101 (merged) added
`tests/test_howldream_live_integration.py`, marked `live` (deselected by default per
the pre-existing `HOWLPLANE_LIVE_PROVIDERS` gate in `tests/conftest.py`), driving
`NativeHowlDreamProvider.explore()` against a real `howldream` install and validating
the envelope against a vendored `howl.exploration_result/v1` schema copy. The
`nightly-python` job in `.github/workflows/test.yml` installs `howldream` pinned to
`bd10b18b7182e5216b494d728d015dbbba9b32d0` only in that step (never a `pyproject.toml`
dependency), gated behind the `HOWLPLANE_RUN_LIVE_TESTS` repo variable (now set to
`true`). Verified for real, not just locally: manually dispatched the workflow after
enabling the variable — GitHub Actions cloned and installed the pinned commit fresh
and all 3 live tests passed (run
https://github.com/howlcipher/howlplane/actions/runs/34676543712).

### 3. Merge the HowlFrame candidate_evaluator branch

**Symptom:** `apps/candidate_evaluator/candidate_evaluator.howl` and its compiled
`.hfbc` exist only on an unmerged howlframe branch
(`feat/milestone-four-candidate-evaluator`), not on `main`. Every "HowlFrame
integration" claim in this repo's docs currently describes an artifact that doesn't
ship. Until this merges, `docs/architecture.md`/`docs/ecosystem.md`/`README.md`
should keep describing the in-process Python fallback as what actually runs (updated
in the 0.4.1 correction).

**Fix:** owned by howlframe — merge (or explicitly abandon and document why) the
`feat/milestone-four-candidate-evaluator` branch. Not something this repo can fix
directly; tracked here so the correction in 0.4.1 doesn't get silently stale again
once it does merge (the docs should flip back to describing it as real at that point).

**Acceptance:** `candidate_evaluator.hfbc` is reachable from a fresh `howlframe`
clone's `main` branch; this repo's docs are updated to reflect it.

**Closed (2026-09-11, discovered 2026-09-12):** this session's recon initially
repeated the stale claim that this branch was unmerged — re-checking directly found
howlframe PR #40 (`feat/milestone-four-candidate-evaluator`) was already merged to
`main` on 2026-09-11T19:02:48Z, before this session began. Independently re-verified
rather than trusted: fetched `howlframe`'s current `main` (`55d4b15`) fresh and ran
`go test ./apps/candidate_evaluator/...` directly — all 5 subtests pass, including
`AuthorityEscalationAttemptRejected` and `ExecutiveAuthorityTypeRejected`. The
evaluator, its `.howl` source, and its test are reachable from a fresh clone of
`main`. `docs/architecture.md`, `docs/ecosystem.md`, and `README.md`'s "what actually
runs today" tables are updated accordingly in this same change.

### 4. Replace the one-off dogfood run with a repeatable, path-agnostic reproduction

**Symptom:** `dogfood/milestone_four/SUMMARY.md` and its backing run
(`hd-20260911-145551-873eea4f7922/`) were produced by `scripts/run_milestone_four_dogfood.py`
run once, manually, on this workstation. The 0.4.1 correction removed the
hardcoded sibling-checkout paths (`worktrees/howlframe-milestone-four`, etc.) in
favor of a `HOWLFRAME_HFBC_PATH` environment variable, so the script no longer
assumes a specific machine's directory layout — but it is still a manual script, not
a CI-gated or scheduled reproduction, and item 3 (HowlFrame not merged) means the
real bytecode path can't be exercised by anyone without a local howlframe build
today anyway.

**Fix:** once item 3 (HowlFrame merge) lands, re-run the dogfood script with
`HOWLFRAME_HFBC_PATH` pointed at a freshly built evaluator on a clean clone (not this
workstation) to confirm the fixed script is actually portable, and consider adding it
as a scheduled (not per-push) CI job so the evidence in `dogfood/milestone_four/`
stays reproducible rather than becoming another point-in-time claim.

**Acceptance:** the dogfood script runs successfully on a machine that is not this
one, producing an equivalent `SUMMARY.md`.

### 5. Sibling `howl-provider-core` CLI adapter & timeout classification gaps (from 2026-12-02 dogfooding)

**Symptom:** Running `agy` (`gemini-4-hydrogen-*`) directly through `CommandConfig` requires an
external Python wrapper because `howl-provider-core` only delivers prompts over `stdin`
(whereas `agy -p=<prompt>` takes an argument or stream-json) and lacks an `agy-json` JSON
adapter (`{"status": "SUCCESS", "response": "...", "usage": ...}`). Additionally,
`howl_provider_core.classify_failure()` substring-matches `"timeout"` inside `exit_code: 2` CLI
help/usage output containing `--print-timeout`, misclassifying an immediate usage error
(`0.195s` in `repro_runs/hd-20261202-211200-11ddf7fb71dc`) as `TIMEOUT` / `RETRYABLE`.

**Fix:** Owned by `howl-provider-core` — add optional `prompt_mode` (`stdin` / `arg_template`)
plus `agy-json` response extraction, and avoid classifying immediate non-timeout exit codes as
`TIMEOUT` merely for mentioning flag names like `--print-timeout`.

**Closed locally (2026-12-02, `howl-provider-core@4931128`, pending `git push`):** Added
`CommandConfig.prompt_mode` (`"stdin"` default or `"argv"` requiring `{prompt}` in `argv[1:]`,
using `stdin=DEVNULL`, rejecting NUL bytes and synthesized local flags, and wrapping `E2BIG` /
`OSError` cleanly), `AgyJSONAdapter` (`"agy-json"` registered in `ADAPTERS` and
`reported_metadata()`), and regex/CLI-usage boundary hardening in `classify_failure()` so
`--print-timeout` and `exit_code == 2` CLI usage output stay `PROCESS_FAILURE` (`NON_RETRYABLE`).
Verified with `howl-provider-core` checks (`ruff`, `flake8`, `74 passed`, `python -m build`) and
`howldream` tests (`331 passed, 10 skipped, 1 deselected` under `-k "not quickstart"` with
`PYTHONPATH` pointed at `howl-provider-core/src`).

### 6. Local environment `.venv` mount drift, dependency CVEs, & Playwright revision (`from 2026-12-02 dogfooding`)

**Symptom:** Cross-mount paths (`/run/media/howlcipher/tallgeese` vs container `/run/host/...`)
break `.venv/bin/howldream` shebangs (`tests/test_quickstart.py` and `howlplane doctor`);
`pip-audit --skip-editable` reports 19 CVEs across 4 stale `.venv` deps (`certifi`,
`filelock`, `msgpack`, `urllib3`); and `scripts/check_site.py` expects Chromium headless
shell `1234` while `~/.cache/ms-playwright/` holds `1223`/`1243`/`1255`.

**Fix:** Refresh `.venv` in the target host environment (`pip install -e '.[dev]'`, upgrade
transitive deps, and run `python -m playwright install chromium`) cleanly outside git commits.

**Partial update (2026-12-02):** Upgraded `.venv` wheels (`certifi-2026.11.20`, `filelock-4.3.2`,
`msgpack-1.2.4`, `urllib3-2.8.0`) clearing all 19 `pip-audit --skip-editable` CVEs with
`pip check` clean, and installed Playwright Chromium `1234` (`chromium_headless_shell-1234`) so
`scripts/check_site.py` passes across `375px`, `768px`, and `1440px`. Left host `.venv`
shebangs and editable `.pth` files pointed at `/run/media/howlcipher/tallgeese/dev/*` rather than
overwriting them for the container `/run/host/...` mount; run `test_quickstart.py` on the host
or via `python -m howldream` in the container.

**Resolved (2026-12-03):** root cause is that virtual environments are not relocatable.
The shared `.venv` was created at `/var/home/howlcipher/howldream/.venv` and used from
`/run/media/howlcipher/...`; inside the container the same checkout is
`/run/host/run/media/system/...`, so every shebang and editable path is dead. No repository
code was at fault, and `test_quickstart` is correct. Fix: `scripts/dev_env.py check` detects
the drift and `create` builds a checkout-local venv (`--siblings` adds howlcreate and
howlproof). A clean install from the pinned `howl-provider-core@v0.2.1` passes the full suite
with nothing deselected (398 passed, 0 skipped with siblings). The host `.venv` was left
untouched because it is valid on the host.

### 7. Optional `explore --from-candidate` + request-file config merging

**Symptom:** `cli.py` enforces `bool(args.target) == bool(args.from_candidate)`, preventing CLI
operators from pairing a base `request.json` (`constraints`, `purpose`, `budget.max_candidates`)
directly with `--from-candidate candidate.json`.

**Fix:** Allow optional request JSON template flags alongside `--from-candidate` in a follow-up
UX refinement while preserving candidate source-reference provenance.

## Claude Opus WoW Forever dogfooding (2026-12-03)

Evidence for items 8 to 14 lives in `dogfood/wow-forever-claude-2026-12-02/`
(`HOWLDREAM_CLAUDE_DOGFOOD.md`, `HOWLDREAM_CLAUDE_IMPROVEMENTS.md`, `evidence/`). Fixed in
the same mission: interrupted-run data loss and `howldream recover` (184dbdf), cluster merge
basis (f8a6401), rate-limit stop (e92d273), `LedgerPriorArt` matching (bce9b80).

### 8. Persistent cross-session discovery catalog

**Evidence:** every mission rebuilds `explored_families` by hand; Hydrogen's Mission II
repeated 6 of its first 9 concepts from Mission I with no dedup. Claude Code supplied the
catalog externally (`historical/historical_catalog.json`, `wow_forever_discovery_catalog.json`).
**Impact:** duplicate dreaming, manual curation, lost provenance. **Direction:** a versioned
catalog artifact (`howldream catalog add|list|families`) fed by run discovery units and
`cluster --external`, each concept with origin (component, provider, model, run), and an
`explore --catalog` option that seeds `explored_families` and a `LedgerPriorArt`.
**Depends on:** 9 for useful matching, 10 for provenance. **Done when:** a second mission
can seed its request from the first mission's catalog with one flag, and every catalog
entry names its generating model and run.

### 9. Pluggable semantic/fingerprint comparator for clustering and dedup

**Evidence:** `evidence/CLUSTERING_EVALUATION.md`: on 105 curator-labeled units, pairwise
precision 0.058; three lexical fixes each helped one label set and hurt the other.
`LedgerPriorArt` best Jaccard overlaps between new ideas (0.07–0.13) and rediscoveries
(0.08–0.20). **Impact:** clusters and prior-art flags cannot be trusted for mechanical
dedup on long, templated text. **Direction:** a comparator protocol (lexical default;
operator-configured command or embedding comparator; domain fingerprint extractor), with
the two label sets as a regression benchmark. **Done when:** pairwise F1 on both label sets
beats the lexical baseline and the benchmark runs in CI with the default comparator.

### 10. Per-idea origin in `cluster --external`

**Evidence:** clustering Claude and Hydrogen ideas together forced `origin.model: "mixed"`.
**Direction:** optional `origin` per idea, falling back to the batch origin; participation
records per origin. **Done when:** a mixed batch records each unit's provider and model and
existing single-origin payloads behave as before.

### 11. Evidence freshness and supersession

**Evidence:** Mission I grounding (Dark Pact, Earth Shield, Totemic Projection relocation)
propagated into new dreams; 5 Phase A units were invalid and Binding Heal appeared in 6.
**Direction:** evidence records carry `retrieved` and optional `supersedes`/`superseded_by`;
WAKE flags claims that rely on superseded evidence. **Done when:** a request mixing old and
corrected evidence warns and the report names the superseded record.

### 12. Structured candidate output mode

**Evidence:** `line_experiment/v2` cannot carry a 51-rank allocation or effectiveness table;
long-form builds were produced by external agents and validated by mission scripts.
**Direction:** an opt-in template that asks for a JSON object per candidate against a
request-supplied JSON Schema, validated before scoring; invalid output kept as a failure
record. **Done when:** a run with a schema yields schema-valid candidates or explicit
validation failures, never silent truncation.

### 13. Provider subprocess orphaned on hard kill; per-call cap and limit message

**Evidence:** SIGKILL of the harness left the in-flight `claude -p` running under the
container subreaper (killed manually). Max-effort Opus calls exceeded the fixed 600 s cap;
`command timeout/output limit out of range` does not state the range. **Direction
(howl-provider-core):** `PR_SET_PDEATHSIG` (Linux) or a watchdog for command children; an
operator-reviewed higher cap; print the allowed ranges. **Done when:** killing the parent
ends the child within a second and the limit error names its bounds.

### 14. Resume a run from its checkpoint

**Evidence:** recovery now preserves completed calls, but finishing an interrupted run means
starting a new one. **Direction:** `howldream resume RUN_DIR` continues remaining slots with
the recorded experiment, linking `parent_run`. **Done when:** resume after an interrupt
yields the remaining candidates with identical configuration and honest call accounting.

### 9 status note (2026-12-05)

Landed: `comparators.py` (lexical, structured, provider), the comparebench fixture with a
held-out split, and `scripts/eval_comparators.py`. Measured
(`dogfood/engineering-cumulative-2026-12-04/HOWLDREAM_COMPARATOR_EVALUATION.md`):
- The provider comparator scored equivalence precision and recall of 1.0 on comparebench.
- The structured comparator made no false duplicates but has no recall. On WoW its F1 is 0,
  below lexical (0.09 dev, 0.19 held-out).
- The provider comparator was not run on the WoW labels.

Still needed to close: provider or embedding F1 on both WoW label sets, and a comparator
benchmark job in CI.

## Cumulative creative intelligence mission (2026-12-04)

Evidence: `dogfood/engineering-cumulative-2026-12-04/` (architecture audit in
`HOWLDREAM_ARCHITECTURE.md`).

### 15. Single call ledger and slot runner in the engine

**Evidence:** call counts are derived three ways (live loop, `recover_run`, `resume_run`).
The resume review found four accounting defects (R1–R4) and its verification found two more.
**Direction:** a `CallLedger` (attempted, completed, possibly completed, carried) shared by
run, recover and resume, and a `SlotRunner` for one slot's generate, prior-art, accept and
repair steps. **Done when:** all three paths read counts from the ledger and the
resume/recovery suites pass unchanged.

### 16. Cap command calls at the exploration budget

**Evidence:** `ExplorationBudget.max_duration_seconds` (≤600) is not applied to command
calls. The operator profile timeout (≤3600 in the released provider-core v0.3.0, which HowlDream now pins) wins, and the manifest only
discloses it (`budget_enforcement`). **Direction:** a per-call timeout argument in
provider-core, with HowlDream passing `min(profile, budget)`. The release with the 3600 cap exists, but the per-call timeout argument is not yet implemented. **Done when:**
`budget_enforcement.per_call_timeout_seconds.limit` never exceeds the request budget.

### 17. Prompt template version guard

**Evidence:** the instruction text changed and `TEMPLATE_VERSION` stayed `v2` until a reviewer
noticed. **Direction:** a test pinning the template hash to the version. **Done when:** a
template change without a version bump fails CI.

### 18. Minimum judged candidates before novelty trends

**Evidence:** after unresolved comparisons are excluded, `new_share` can rest on one judged
candidate. **Direction:** report `judged` and suppress trend advice below a minimum.
**Done when:** a cycle with fewer than N judged candidates is reported but not trended.

### 19. Cross-pollination novelty policy

**Evidence:** the cumulative mission asked for cross-pollination. Only the diminishing-returns
advice mentions it; no policy combines families from different domains or scopes.
**Direction:** a `cross-pollinate` policy that injects untrusted summaries from a second domain
or filter as material to transfer, recorded in novelty provenance. **Done when:** an explore
can draw on another domain's catalog entries and the run records which ones.

