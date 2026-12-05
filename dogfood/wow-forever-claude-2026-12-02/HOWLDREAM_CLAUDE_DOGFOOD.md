# HowlDream dogfooding retrospective: Claude Opus WoW Forever mission

Mission directory: `dogfood/wow-forever-claude-2026-12-02/` (branch `mission/claude-opus-beyond-meta`).
Engineering: worktree `howldream-claude-eng`, stacked signed commits `184dbdf`, `f8a6401`,
`e92d273`, `bce9b80`, fast-forwarded into `mission/claude-opus-beyond-meta`. See
`HOWLDREAM_CLAUDE_IMPROVEMENTS.md` for the change-by-change trace.

## 1. Setup and provenance

| Item | Value |
| --- | --- |
| Application | howldream 0.4.5, starting commit `95ce731` (main) |
| Provider core | sibling `howl-provider-core@4931128` via `PYTHONPATH` (the venv's editable install points at a stale mount path; issues.md #6, recurring) |
| Orchestrator | Claude Code; started on Claude Sonnet 5.5, then Claude Opus 5.5 for the rest of the session (the mission asked for Opus) |
| Dream generator | Claude Opus 5.5 (`claude-opus-5-5`) through the **native** command provider and the existing `claude-json` adapter: `claude -p --model claude-opus-5-5 --effort high --output-format json --tools "" --strict-mcp-config --setting-sources "" --no-session-persistence` (profiles in `operator/`). Every run manifest records `observed_models: ["claude-opus-5-5"]`. |
| Reasoning setting | `max` attempted first; both first calls ran to the 600 s per-call cap (see OBS-02). `high` used for all kept runs. |
| Synthesis, curation, research, review | Claude Opus subagents (Claude Code `Agent`), not HowlDream. Recorded as external orchestration (Section 4). |
| Baseline tests | ruff, ruff format, mypy clean; pytest 331 passed, 10 skipped, 1 deselected (`test_quickstart`, venv drift) |
| Concurrent activity | An Antigravity (AGY Hydrogen) "Mission II" session was live in the main checkout the whole time. All Claude work used separate worktrees; Mission II files were only read. |

Native runs (artifacts under `phase_a/runs`, `phase_c/runs`; logs under `*/logs`):

| Phase | Run | Request | Status | Notes |
| --- | --- | --- | --- | --- |
| A | `hd-20261203-035407-2a8488211977` | Night Elf Priest | COMPLETE 6/6 | |
| A | `hd-20261203-035513-9a0a4350faee` | Broader classes | COMPLETE 6/6 | |
| A | `hd-20261203-040541-616991f14653` | Human Warlock | PARTIAL 4/6 | 2 × RATE_LIMIT |
| A | `hd-20261203-040541-162b7709f672` | Dwarf Shaman | PARTIAL 5/6 | 1 × RATE_LIMIT |
| A | `hd-20261203-035407-6d6cc5cc3959`, `hd-20261203-035513-bb48accddddc` | Warlock, Shaman at `--effort max` | **empty directories** | first calls hit the 600 s cap; SIGINT left nothing (OBS-01) |
| C | `hd-20261203-153441-b0c533034ee9` | Human Warlock | COMPLETE 4/4 | talent sheet as evidence |
| C | `hd-20261203-153441-8d2e83495b66` | Night Elf Priest | COMPLETE 4/4 | |
| C | `hd-20261203-155010-742ba00d1238` | Dwarf Shaman | PARTIAL 1/4 | 3 × RATE_LIMIT; retried as `hd-20261203-205522-c65cf4cd40e9` |
| C | `hd-20261203-155010-3d882776ae94` | Rogue/Mage | PARTIAL 1/4 | 3 × RATE_LIMIT |

## 2. What worked

- **Native Claude integration needed no code.** The command provider plus the existing
  `claude-json` adapter ran Opus with full execution metadata (usage, thinking tokens,
  latency, actual model). Provenance is exact: every candidate records the observed model.
- **Previous improvements held.** `--progress`, `cluster --external` prefix normalization,
  `trace`, replay guards and the Mission I discovery fixes all behaved as documented. Failure
  classification is correct: account limits came back as `RATE_LIMIT`, retryable.
- **Evidence-bearing development mode is the single best lever for grounded output.** Phase A
  (`purpose: discovery`, mechanics only in the objective) produced frequent structural errors:
  off-by-one tier gates (Venom at 20, Call of Thunder at 20, Searing Light at 15), Prayer of
  Mending with 21 Holy, invented talent names. Phase C (`purpose: development` with the verified
  talent sheet as an evidence record) gave a complete rank allocation in 59 of 63 ideas, and **all 59 were fully legal 51-point
  allocations** (the other 4 omitted the allocation; `phase_c/*_allocation_check.json`). This is the clearest dogfood result of the mission.
- **The Phase A/B/C structure preserved creative independence.** Phase A never saw the
  historical portfolio; the curator then found 0 copies, 60 independent rediscoveries
  (convergence evidence), 31 meaningful variants and 13 genuinely new engines.
- **Artifacts are honest about uncertainty.** Opus marked "tier placement unverified" and
  emitted `UNKNOWN:` lines instead of inventing values.

## 3. Findings

Severity: P0 security/data loss, P1 major blocker, P2 meaningful deficiency, P3 minor.

### HDC-OBS-01 · P1 · Interrupted runs lose every completed generation — **Fixed** (`184dbdf`)
- **Expected:** completed provider calls survive an interruption.
- **Actual:** `engine.run()` kept everything in memory and wrote nothing until the end.
- **Evidence:** SIGINT on two live Opus runs after ~10 minutes left empty run directories
  (`phase_a/logs/max_effort_timeouts_sigint/EVIDENCE.txt`); offline repro
  `scripts/repro_interrupt_loss.py` → 2 completed calls, 0 recoverable
  (`evidence/repro_interrupt_loss_BEFORE.txt`).
- **Impact:** paid remote generations lost; on this host (which has crashed under load) any
  crash during a long run loses it all. Independent review also found SIGTERM/SIGHUP killed the
  process without any persistence.
- **Cause:** single `persist()` at the end of `run()`; Python's default SIGTERM/SIGHUP handlers.
- **Resolution:** fsynced, locked checkpoint per call; interrupt persistence; `howldream recover`;
  signal handlers in the CLI. Source: `engine.py` (`Checkpoint`, `run`, `recover_run`), `cli.py`.

### HDC-OBS-02 · P3 · High-reasoning remote calls exceed the fixed 600 s cap — **Documented**
- Max-effort Opus calls on a ~10 KB prompt ran past 600 s; the cap lives in howl-provider-core
  (`timeout_seconds` ≤ 600) and the exploration `budget.max_duration_seconds` (≤ 600) is a
  per-call timeout, not a run budget. The provider-core error `command timeout/output limit out
  of range` does not state the range. Operators should use `--effort high` (60–125 s/call here).
  Backlog: allow an operator-reviewed higher cap and print limits in the error (provider-core).

### HDC-OBS-03 · P2 · `--progress` hid call outcomes — **Fixed** (`184dbdf`)
- Progress named each call but never its result; the two 600 s timeouts were invisible until
  the end. Now prints `call N ok in Ns (k IDEA lines)` or `call N failed: CATEGORY (retryable=…)`.

### HDC-OBS-04 · P2 · Rate limits did not stop a run — **Fixed** (`e92d273`)
- Four runs hit an account rate limit (shared with this session's own subagents) and kept
  issuing calls that failed in ~1 s, up to 3 in a row (`phase_c` shaman and rogue/mage).
  Two consecutive `RATE_LIMIT` failures now stop the run (an isolated HTTP 429 still costs
  one call; review finding); every provider stop records `stop_reason: PROVIDER_<CATEGORY>`.

### HDC-OBS-05 · P3 · `budget.max_tokens` not applied to command providers — **Documented**
- Requests set 4096; Opus produced up to 10,228 output tokens per call. CLI providers have no
  token flag in the profile; the budget field is silently advisory there.

### HDC-OBS-06 · P2 · Clustering merges distinct mechanics in templated text — **Partly addressed** (`f8a6401`), root cause in backlog
- `cluster --external` put 20 mechanically distinct priest builds in one cluster. Against an
  independent curator, 660 of 710 merged pairs were different mechanisms; every merge came from
  the leading-phrase link because each idea opened with the same header.
- Three fixes were evaluated on two label sets and rejected (each helped one, hurt the other):
  `evidence/CLUSTERING_EVALUATION.md`. Shipped: `merge_basis`, `phrase_only_merge_ratio`,
  `CLUSTER_MERGES_PHRASE_LINK_ONLY` (fires here and on 5 of 9 Mission I runs).
- Root fix needs a pluggable semantic or fingerprint comparator (backlog).

### HDC-OBS-07 · P2 · `LedgerPriorArt` flags everything, often against the wrong class — **Fixed** (`bce9b80`)
- Against the curator: flagged 65 of 65 Claude dream units as prior art, including all 13
  genuinely new ones; 58 of 65 matches pointed at a different class
  (`evidence/ledger_prior_art_BEFORE.txt`, `evidence/ledger_prior_art_AFTER.txt`, `scripts/eval_ledger_prior_art.py`). Cause: "any 2 shared tokens" clause plus
  first-match iteration. Not reachable from the CLI today, so the impact is on API users and
  on any future `--prior-art-ledger` option. After the fix: new ideas flagged 1/13, wrong-class
  matches 2; recall cost: confirmed rediscoveries flagged 17/28 (was 28/28).

### HDC-OBS-08 · P2 · No persistent cross-session discovery catalog — **Backlog**
- `explored_families` must be assembled by hand each mission; nothing in HowlDream records
  what earlier missions found. Claude Code supplied it: historical curator agent,
  `historical/historical_catalog.json`, `scripts/assemble.py`. Hydrogen's in-progress
  Mission II repeated 6 of its 9 concepts from Mission I with no dedup (curator evidence).

### HDC-OBS-09 · P2 · `cluster --external` takes one origin per batch — **Backlog**
- Cross-model comparison needs per-idea provenance (Claude vs Hydrogen units in one batch);
  the payload forced `origin.model: "mixed"`.

### HDC-OBS-10 · P2 · Stale grounding propagates silently — **Backlog**
- Mission I's grounding said Dark Pact, Earth Shield and relocating Totemic Projection exist.
  They do not in Forever 1.60.1. The Phase A brief inherited them and 5 Phase A units became
  structurally invalid; Binding Heal (also removed) appeared in 6. HowlDream has no notion of
  evidence freshness or supersession. Supplying verified data (Phase C) fixed it in practice.

### HDC-OBS-11 · P3 · The line template cannot carry a full build — **Documented (by design)**
- `line_experiment/v2` emits IDEA/ASSUMPTION lines. Long-form structured builds (51-rank
  allocations, effectiveness tables, profession analysis) were produced by Claude Code
  synthesis agents from native dream units, then validated by `scripts/talent_check.py` and
  rendered by `scripts/build_reports.py`. A typed "structured candidate" output mode would let
  Dream own this step.

### HDC-OBS-12 · P3 · Venv editable path drift (recurring #6)
- `.venv` editable installs point at `/run/media/howlcipher/...`; `howl_provider_core` is not
  importable and `.venv/bin/howldream` is missing, so `test_quickstart` stays deselected.

### HDC-OBS-13 · P3 · Parallel missions share one dogfood tree with no coordination
- Two agents ran overlapping missions against the same repository. Nothing in HowlDream or the
  repo marks a mission directory as owned; isolation relied on Claude choosing a worktree.

### HDC-OBS-14 · P2 · A hard kill orphans the provider's child process — **Backlog** (issues.md #13)
- During the post-improvement SIGKILL test, the in-flight `claude -p` call kept running under
  the container subreaper after the harness died and had to be stopped by hand. SIGKILL cannot
  be intercepted, so the fix belongs in howl-provider-core (`PR_SET_PDEATHSIG` or a watchdog).

### Operator notes (not HowlDream defects)
- `claude -p --bare` fails without an API key (skips keychain); the reviewed profile instead
  uses `--setting-sources "" --strict-mcp-config --tools ""` to keep the generator isolated
  from user settings, hooks and tools.
- The account rate limit is shared between the dream generator and the orchestrator's own
  subagents; heavy parallel synthesis starved native runs.

## 4. Capabilities Claude Code supplied externally

1. Talent-data research and a structural legality checker (`research/`, `scripts/talent_check.py`).
2. Historical cataloging and mechanical fingerprinting (curator agent → `historical/`).
3. Mechanical novelty classification and shortlisting (Phase B curator agent).
4. Long-form synthesis into the canonical schema (four Opus synthesis agents → `synthesis/`).
5. Canonical assembly, validation and report/explorer generation (`scripts/assemble.py`,
   `scripts/build_reports.py`).
6. Clustering evaluation harness (`scripts/eval_clustering.py`, `scripts/clustering_eval/`).
7. Independent engineering review (three reviewer agents, five rounds in total).

## 5. Compared with the Hydrogen mission (Mission I)

| Aspect | Mission I (AGY Hydrogen) | This mission (Claude Opus) |
| --- | --- | --- |
| Provider wiring | External `agy_command_bridge.py`; later `agy-json` adapter added to provider-core | Native `claude-json` adapter, no bridge |
| Latency | xhigh ~10 min / 4 calls; medium 60–125 s | max > 600 s / call; high 50–125 s |
| Recurring deficiencies | mega-clusters (OBS-17/18), grounding drift (OBS-13) | both recurred (HDC-OBS-06, -10) |
| Mission I fixes | trace, replay, prefix, progress | all worked |
| Data loss | not observed | observed (HDC-OBS-01), fixed |

Differences in creative output are compared in `WOW_FOREVER_CROSS_MODEL_COMPARISON.md`.

## 6. General-purpose capabilities HowlDream still needs

1. Persistent discovery catalog with provenance per concept, fed by runs and external batches
   and queried for `explored_families` and prior art (HDC-OBS-08, -07).
2. Pluggable semantic or fingerprint comparator for clustering and dedup (HDC-OBS-06).
3. Per-idea origin in `cluster --external` (HDC-OBS-09).
4. Evidence freshness and supersession (HDC-OBS-10).
5. Structured candidate output with schema validation hooks (HDC-OBS-11).
6. Run resume from a checkpoint (recovery now exists; resuming generation does not).

## 7. Post-improvement dogfooding

| Workflow | Before | After (improved code) | Evidence |
| --- | --- | --- | --- |
| Live Opus run killed mid-flight | SIGINT left empty run directories (Phase A) | SIGKILL during call 2; `howldream recover` rebuilt a valid PARTIAL run with the completed 181 s call, `call_count_basis: completed_calls_from_checkpoint` | `post_improvement/KILL_RECOVER_RESULT.txt`, `post_improvement/runs/` |
| Phase B clustering via the CLI | 58 clusters, no signal | identical 58 clusters, `merge_basis` on 86 merges, ratio 1.0, `CLUSTER_MERGES_PHRASE_LINK_ONLY` | `post_improvement/CLUSTER_BEFORE_AFTER.txt` |
| Prior-art matching against the historical catalog | 65/65 flagged, 58 wrong class | 30 flagged (1 of 13 new), 2 wrong class, 23 name a curator-related concept | `evidence/ledger_prior_art_AFTER.txt` |
| Progress output | call starts only | call outcome lines (seen live: `call 1 ok in 181s (4 IDEA lines)`) | `post_improvement/logs/kill.err` |
| Rate-limit stop | 3 doomed calls in a row | stops on the 2nd; not exercised live (would require provoking a limit) | `tests/test_provider_stop.py` |

**Can the application now…**
- *Preserve previous discoveries?* Within a run, yes, including across crashes. Across
  missions, still no (#8); this mission's catalog is a JSON artifact assembled outside Dream.
- *Recognize equivalent concepts?* Partly. Prior-art matching is far less noisy, but
  lexical similarity cannot reliably separate mechanics (#9).
- *Distinguish meaningful variants?* No native support; done by the curator agent.
- *Direct dreaming toward unexplored opportunities?* Yes, through `explored_families`,
  development-mode evidence and diversity memory; Phase C showed it works when supplied.
- *Preserve model provenance?* Yes per run; not per idea in external batches (#10).
- *Produce consistent structured outputs?* Line output yes; long-form builds still need
  external synthesis (#12).
- *Recover from interruptions?* Yes (new).
- *Operate with less external assistance?* Somewhat: recovery, rate-limit handling and
  progress no longer need operator babysitting; catalog, novelty judgment and synthesis
  still do.
