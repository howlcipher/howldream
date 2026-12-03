# HowlDream Dogfooding Retrospective — World of Warcraft: Forever Mission

**Date:** 2026-12-02  
**Application Under Test:** `howldream 0.4.5` (baseline commit [`d055a28d`](file:///run/host/run/media/system/tallgeese/dev/howldream/README.md))  
**Orchestrator & Subject Model:** AGY (`gemini-4-hydrogen-xhigh`, `gemini-4-hydrogen-high`, `gemini-4-hydrogen-medium`)  
**Evidence Root:** [dogfood/wow-forever-2026-12-02/](file:///run/host/run/media/system/tallgeese/dev/howldream/dogfood/wow-forever-2026-12-02/)

---

## 1. Executive Summary & Capability Attribution

Using HowlDream on a genuine multi-cycle creative game-design assignment (40+ unconventional Alliance builds in World of Warcraft: Forever) demonstrated both strong architectural discipline and concrete friction points in clustering, discovery diagnostics, unit export, replay ergonomics, and ecosystem integration.

### Honest Attribution Boundary (No False Credit)

| Capability | Provided By HowlDream (`0.4.5`) | Provided By Operator / External (`agy`, AGY Subagents, `howl-provider-core`) |
| --- | --- | --- |
| **Native Cycles 1A–1D & Cycles 5–6 Prompting, Parsing, `CITE/FACT/CALC/UNKNOWN/IDEA` Scaffolding & Replayable Artifacts** | Yes (`explore`, `dream`, `wake`, `compare`, `export`, `review`, `trace`, `validate`) | Actual creative text authoring performed by `gemini-4-hydrogen` via reviewed operator stdin-to-`-p` Python bridge ([agy_command_bridge.py](file:///tmp/howldream-wow-operator/agy_command_bridge.py)), faithfully attributed inside `participation` (`GENERATED`, `inference_occurred: true`, `origin_provider: "agy"`). |
| **Live Web Research on 2026 WoW Forever Mechanics** | No native web search | Orchestrated by AGY (`search_web`), curated into [wow_forever_evidence.json](file:///run/host/run/media/system/tallgeese/dev/howldream/dogfood/wow-forever-2026-12-02/wow_forever_evidence.json) and [WOW_FOREVER_MECHANICS_GROUNDING.md](file:///run/host/run/media/system/tallgeese/dev/howldream/dogfood/wow-forever-2026-12-02/WOW_FOREVER_MECHANICS_GROUNDING.md). |
| **Deep 6-Section Character Portfolios (`BUILD-01`..`BUILD-40`) & Cross-Class Transfer Synthesis** | Clustered `24` specialist `IDEA:` units via `howldream cluster --external` (`hdx-85446a380698`, `generated_by_howldream: 0`) and expanded selected seeds in Cycles 5 & 6 | Authored by five domain specialist subagents (`Rogue`, `Mage`, `Hybrid`, `Remaining`, `Cross-Pollination`), explicitly excluded from `GENERATED` credit. |
| **Deterministic Authority Isolation, Hashing, Provenance & Claim Extraction** | Full native implementation across `contracts.py`, `verification.py`, `participation.py`, `artifacts.py` | Operator supplied `wow_forever_evidence.json` and `wow_forever_conventional_meta.json`. |

---

## 2. Baseline Verification Results (Pre-Dogfood Snapshot `d055a28`)

| Check | Outcome | Observed Details |
| --- | --- | --- |
| `ruff format --check src tests scripts` | **PASS** | `51 files already formatted` |
| `ruff check src tests scripts` | **PASS** | `All checks passed!` |
| `flake8 src tests --max-line-length=100 --extend-ignore=E203,W503` | **PASS** | Clean |
| `mypy` | **PASS** | `Success: no issues found in 21 source files` |
| `HOWL_FORBID_LOCAL_INFERENCE=1 ... pytest -q -rs` | **1 FAIL / 321 PASS / 8 SKIP** | `tests/test_quickstart.py::test_readme_quickstart_exploration_is_offline_and_bounded` failed (`FileNotFoundError: .../.venv/bin/howldream` due to `/run/media/howlcipher/tallgeese` vs `/run/host/run/media/system/tallgeese` mount drift `[OBS-01]`); 8 skips due to missing `howlproof` in default venv. |
| `tests/test_imagination_pipeline.py` (with `HOWLPROOF_PYTHON`) | **2 PASS** | Clean (`1.05s`) |
| `bandit -r src -ll` | **PASS** | `0` medium/high, `12` low, `5582` LOC |
| `benchmark run` / `evaluate dreamvalue` / `validate` / `run` self-detection / `build` | **PASS** | Clean offline runs + wheel/sdist build |
| `pip_audit --skip-editable` | **FAIL (exit 1)** | `19` CVEs across `certifi 2026.7.22`, `filelock 3.32.6`, `msgpack 1.2.2`, `urllib3 2.7.0` (`[OBS-03]`) |
| `scripts/check_site.py` | **FAIL** | Missing Playwright `chromium_headless_shell-1234` (`~/.cache/ms-playwright` has `1223`, `1243`, `1255`) (`[OBS-03]`) |
| `howlplane doctor --creative --json` | **FAIL** | `cli.howldream` missing on PATH due to broken `.venv/bin/howldream` shebang (`[OBS-01]`) |

---

## 3. Chronological Dogfooding Execution Matrix

| Cycle / Artifact | Command / Mode | Effort / Duration | Outcome & Key Metrics | Observations Triggered |
| --- | --- | --- | --- | --- |
| **Fail Repro** (`hd-20261202-211200-11ddf7fb71dc`) | `explore` w/ direct `agy` profile | `high` · `0.20s` | `PARTIAL`, `exit_code: 2`, 0 candidates (`repro_runs/`) | `[OBS-02]`, `[OBS-05]`, `[OBS-06]` |
| **Cycle 1A** (`hd-20261202-211220-17b3b5f9ccf2`) | `explore` (`purpose: discovery`, Rogue focus) | `xhigh` · `609s` (4 calls) | `COMPLETE`, 15 units, `4` clusters, `repeated_family_ratio: 0.733`, `evidence_echo_ratio: 1.0`, `DISCOVERY_ANCHORING_HIGH` | `[OBS-07]`–`[OBS-15]` |
| **Cycle 1B** (`hd-20261202-212359-a4e1a613de05`) | `explore` (`purpose: discovery`, Mage/Warlock) | `high` · `95s` (3 calls) | `COMPLETE`, 10 units, `2` clusters, `repeated_family_ratio: 0.800`, `evidence_echo_ratio: 0.0` | `[OBS-07]`, `[OBS-09]`, `[OBS-17]` |
| **Cycle 1C** (`hd-20261202-212544-274ef1f6c0a0`) | `explore` (`purpose: discovery`, Shaman/Hybrids) | `high` · `126s` (3 calls) | `COMPLETE`, 10 units, `5` clusters, `repeated_family_ratio: 0.500`, `evidence_echo_ratio: 0.900`, `DISCOVERY_ANCHORING_HIGH` | `[OBS-07]`–`[OBS-09]`, `[OBS-17]` |
| **Cycle 1D** (`d64edae40c8e` -> `569082e53a71`) | `dream` -> `wake` -> `compare` (Professions) | `high` · `119s` + `0.05s` | `GENERATED` -> `COMPLETE`, 33 units across 2 candidates, `3` clusters, `repeated_family_ratio: 0.909` | `[OBS-18]`, `[OBS-19]` |
| **Replay Repro** | `replay d64edae40c8e --allow-remote` | `exit 2` | Failed: `"command requires explicit operator --command-config; not artifact config"` | `[OBS-16]` |
| **External Cluster** (`hdx-85446a380698`) | `cluster --external` (`24` specialist `IDEA`s) | deterministic | `11` clusters, `repeated_family_ratio: 0.542`, `context_echo_ratio: 0.625`, `DISCOVERY_ANCHORING_HIGH` | `[OBS-09]`, `[OBS-20]`, `[OBS-21]` |
| **Cycle 5** (`hd-20261202-214543-759fd1b3f36a`) | `explore --from-candidate` (`c1a_exported_unit.json` + evidence) | `medium` · `66s` (3 calls) | `COMPLETE`, 15 units, `3` clusters (`repeated: 0.8`), 8 base / 18 exp `supported_claims`; `trace` dir path -> `[]` | `[OBS-09]`, `[OBS-12]`, `[OBS-22]`, `[OBS-23]` |
| **Cycle 6** (`hd-20261202-214656-055d603f142a`) | `explore --from-candidate` (`c6_selected_mage_decoy_unit.json` + evidence) | `medium` · `58s` (3 calls) | `COMPLETE`, 18 units, `3` clusters (`repeated: 0.833`), 9 base / 16 exp `supported_claims`, `parent_run: hdx-85446a380698` | `[OBS-09]`, `[OBS-20]` |

---

## 4. Defect & Improvement Backlog (Prioritized)

### P1 — High-Impact Core Correctness & Reliability (Remediate in HowlDream Now)

1. **`[OBS-16]` `howldream replay` cannot replay any `command`-provider run (even with `--allow-remote`)**
   - **Location:** [src/howldream/cli.py](file:///run/host/run/media/system/tallgeese/dev/howldream/src/howldream/cli.py#L33-L44), [src/howldream/engine.py](file:///run/host/run/media/system/tallgeese/dev/howldream/src/howldream/engine.py#L555-L569)
   - **Evidence:** Replaying `hd-20261202-212803-d64edae40c8e` (`replay_available: true`) fails exit 2 with `{"error": "command requires explicit operator --command-config; not artifact config"}` because `replay` subparser omits `--command-config` and `engine.replay()` ignores operator `provider_override`.
   - **Fix:** Add `--command-config` to `replay` in `cli.py` and accept `provider: Provider | None = None` in `replay()` while keeping stored `CommandConfig` non-executable without explicit operator config.

2. **`[OBS-07]` + `[OBS-09]` + `[OBS-18]` Broken Discovery Clustering & `diversity_memory` Family Labels**
   - **Location:** [src/howldream/discovery.py](file:///run/host/run/media/system/tallgeese/dev/howldream/src/howldream/discovery.py#L47-L123)
   - **Evidence:**
     - `compact_families()` sorts tokens alphabetically (`sorted(concept_tokens(text))[:8]`), feeding `diversity_memory` prompts with `"1h, 51, 60, anti, at..."`, causing Hydrogen to repeat archetypes verbatim across iterations.
     - `leading_phrases(a, 8)` forces similarity `0.5` on ANY single shared bigram inside the first 8 content words — collapsing 8 completely distinct characters (`Dwarf Warrior`, `Dwarf Shaman`, `Human Paladin`, `Night Elf Druid`, `Gnome Priest`) into `cluster-1` in `hdx-85446a380698` solely on `("level", "60")`, collapsing 5 Rogues on `("dwarf", "rogue")`, collapsing 6 Mages on `("gnome", "mage")`, and collapsing Cycle 1D builds into `("concept", "1..3")` while splitting true duplicates (`0/2/idea/1`).
   - **Fix:** Strip numeric/label scaffolding (`concept`, `variant`, pure digits, short prepositions like `at`/`vs`) from `concept_tokens` / `compact_families`, order `compact_families` by meaningful phrase/token order (not ASCII digits), and require stronger lexical support (higher Jaccard or multiple shared content bigrams / non-generic prefix) rather than letting one arbitrary 2-word opening phrase override near-zero overlap to `0.5`.

3. **`[OBS-08]` + `[OBS-21]` False `DISCOVERY_ANCHORING_HIGH` Alarms**
   - **Location:** [src/howldream/discovery.py](file:///run/host/run/media/system/tallgeese/dev/howldream/src/howldream/discovery.py#L161-L181)
   - **Evidence:** Cycle 1A (`purpose: "discovery"`, `evidence: []` withheld from prompts) flagged `evidence_echo_ratio: 1.0` (`15/15` units!) and `DISCOVERY_ANCHORING_HIGH` solely because units mentioned domain nouns present in withheld `evidence_refs`. `hdx-85446a380698` (`cluster --external`, `evidence_echo_ratio: 0.0`, `context_token_overlap: 0.025`) fired `DISCOVERY_ANCHORING_HIGH` because `"Level 60"` in the objective matched `"Level 60"` in ideas (`context_echo_ratio: 0.625`).
   - **Fix:** Tighten echo/anchoring detection (require meaningful phrase/token overlap rather than a single generic 2-word objective bigram on low-overlap units, and handle `purpose == "discovery"` vs external clustering transparently so withheld evidence does not falsely report prompt anchoring).

4. **`[OBS-20]` `cluster_external()` Duplicates `"IDEA:"` Prefix (`"IDEA: IDEA: ..."`)**
   - **Location:** [src/howldream/participation.py](file:///run/host/run/media/system/tallgeese/dev/howldream/src/howldream/participation.py)
   - **Evidence:** `hdx-85446a380698` and exported candidate [c6_selected_mage_decoy_unit.json](file:///run/host/run/media/system/tallgeese/dev/howldream/dogfood/wow-forever-2026-12-02/external/c6_selected_mage_decoy_unit.json) contain `"IDEA: IDEA: ..."`.
   - **Fix:** Normalize existing `"IDEA:"` prefix before prepending `"IDEA: "`.

5. **`[OBS-14]` Single-`IDEA` Export Leaks All Sibling `IDEA:` Texts into `unresolved_issues`**
   - **Location:** [src/howldream/interop.py](file:///run/host/run/media/system/tallgeese/dev/howldream/src/howldream/interop.py#L40-L54)
   - **Evidence:** [c1a_exported_unit.json](file:///run/host/run/media/system/tallgeese/dev/howldream/dogfood/wow-forever-2026-12-02/c1a_exported_unit.json#L53-L57) copies all 5 sibling `IDEA` texts from the parent response into `unresolved_issues`.
   - **Fix:** Filter out sibling `IDEA:` claims from `unresolved_issues` when exporting a specific `unit["id"]`, keeping non-sibling batch `ASSUMPTION` items and the selected unit's own claims.

6. **`[OBS-06]` + `[OBS-12]` Integrity/Metadata Bugs in `exploration_envelope.json` & Budget Validation**
   - **Location:** [src/howldream/engine.py](file:///run/host/run/media/system/tallgeese/dev/howldream/src/howldream/engine.py#L721-L730)
   - **Evidence:**
     - `hd-20261202-211200-11ddf7fb71dc` (0 successful candidates) recorded `observation_kind: "EXTERNALLY_OBSERVED"`, and `max_candidates: 1, max_calls: 1` silently burned the entire call budget on `baseline` without warning.
     - `DescentDAG` unconditionally emitted `NIGHTMARE_CHALLENGE` nodes (`perturbations: []`) on every candidate in pure `dream` runs (`211220`, `214543`, `055d603f`).
   - **Fix:** Omit `NIGHTMARE_CHALLENGE` nodes when `perturbations` is empty / `requested_mode == "dream"` (connect `CANDIDATE -> WAKE_VERIFICATION` directly); record `"UNOBSERVED"` or non-empty check for `observation_kind` when `candidates` is empty and emit explicit budget warning when `max_calls <= base_count`.

### P2 — Important Quality & UX Improvements (Remediate Where Low-Risk)

7. **`[OBS-10]` Multi-`IDEA` Prior-Art Research Only Inspects Line 1**: `prior_art.extract_idea_line()` stops at the first `IDEA:` line in multi-idea responses; collect distinct propositions across `IDEA:` lines (`prior_art.py` / `engine.py`).
8. **`[OBS-11]` + `[OBS-23]` CLI Progress & `trace` Lookup Ergonomics**: Multi-minute sequential `explore` runs print nothing until completion (making stalls indistinguishable from progress), and passing a run path or unknown node ID to `howldream trace` returns `[]` with exit 0 instead of raising an informative error or resolving `--run-dir` cleanly.
9. **`[OBS-01]` Cross-Mount Editable Entrypoint & `test_quickstart.py` Brittle Subprocess Path**: Under container/host mount differences (`/run/host/...` vs `/run/media/...`), `Path(sys.executable).parent / "howldream"` fails `test_quickstart.py`; resolve via `python -m howldream.cli` or `shutil.which` fallback only if entrypoint fails / add `__main__.py`! *(Root `.venv` path drift remains an environment action outside git history.)*

### Out-of-Repo / Ecosystem & Host Findings (Documented Only — Do Not Silently Bypass)

- **`[OBS-02]` + `[OBS-05]` Sibling `howl-provider-core` Gaps:** Missing `agy-json` adapter & CLI `-p` argument delivery mode; `classify_failure()` substring-matches `--print-timeout` usage help and misclassifies immediate `exit_code: 2` CLI usage errors as `TIMEOUT` / `RETRYABLE`. Logged for `howl-provider-core` backlog rather than mutating a separate repo silently out-of-scope.
- **`[OBS-03]` Stale `.venv` CVEs (19 CVEs) & Missing Playwright Browser Revision (`1234`):** Documented for host `.venv` refresh (`issues.md` / `ROADMAP.md`).
- **`[OBS-13]` Discovery Mode Prompt Drift vs Grounded Development:** Withholding all evidence in `purpose: "discovery"` caused Vanilla-era pretraining drift (`Dwarf Gun`, `Human Sword Skill`, `NE Nature Resist`); documented best practice: supply compact rule/exclusion anchors in `constraints` or `wow_forever_evidence.json` with `purpose: "development"`.
- **`[OBS-15]` `agy --effort xhigh` Token Economics:** Spent ~18k–27k thinking tokens per call (~10m for 4 calls); switching to `high` / `medium` cut runtime to ~60–125s cleanly.

---

## 5. What Worked Exceptionally Well Today

1. **Non-Authority Discipline Holds Under Real Creative Loads:** Every generated output, exported candidate (`howl.candidate/v1`), and reviewed artifact remained `UNVERIFIED` / `ADVISORY` (`executable: false`) with zero self-issued approvals or simulation fabrication.
2. **Honest Participation Provenance (`participation.py`):** Native `explore` runs accurately recorded `GENERATED` + `CLUSTERED` + `origin_provider: "agy"` + token usage + elapsed seconds, while `cluster --external` (`hdx-85446a380698`) accurately recorded `generated_by_howldream: 0` + `CLUSTERED` + `RANKED`.
3. **`dream` -> `wake` -> `compare` Decoupling & Evidence Verification:** Two-phase execution (`d64edae40c8e` -> `569082e53a71`) and `CITE:` / `FACT:` / `CALC:` / `UNKNOWN:` extraction (`759fd1b3f36a`, `055d603f142a`) verified grounded facts deterministically against `wow_forever_evidence.json` (`8->18` and `9->16` supported claims, `0` contradictions).
