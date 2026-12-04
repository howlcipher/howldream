# HowlDream improvements: Claude Opus WoW Forever mission

## Initial state

- `main` at `95ce731` (howldream 0.4.5). Baseline gate in a clean worktree with
  `PYTHONPATH` set to `howl-provider-core/src@4931128`: ruff, ruff format and mypy clean;
  pytest **331 passed, 10 skipped, 1 deselected** (`test_quickstart`, venv path drift, issue #6).
- Engineering happened in worktree `howldream-claude-eng` so live dogfood runs kept importing
  unmodified code. Commits are stacked and SSH-signed (verified `G`), then fast-forwarded into
  `mission/claude-opus-beyond-meta`.

## Traceability

| Finding | Severity | Root cause | Change | Commit | Regression tests | Review |
| --- | --- | --- | --- | --- | --- | --- |
| HDC-OBS-01 interrupted runs lose all completed calls; SIGTERM/SIGHUP kill silently | P1 | single `persist()` after the loop; default signal handlers | fsynced, `flock`ed `checkpoint.jsonl`; persist PARTIAL on interrupt and re-raise; `howldream recover`; CLI SIGTERM/SIGHUP → `SystemExit`; atomic JSON writes | `184dbdf` | `tests/test_run_checkpoint_recovery.py` (25, incl. real SIGKILL/SIGTERM/SIGHUP) | 2 rounds, 11 + 2 findings, all fixed |
| HDC-OBS-03 progress hid outcomes | P2 | progress printed only before calls | per-call `ok in Ns (k IDEA lines)` / `failed: CATEGORY` | `184dbdf` | `test_progress_reports_each_call_outcome` | as above |
| HDC-OBS-06 phrase-only cluster merges invisible | P2 | leading-phrase link merges templated headers | `similarity_basis`, `merge_basis`, `phrase_only_merge_ratio`, `CLUSTER_MERGES_PHRASE_LINK_ONLY`; clusters unchanged | `f8a6401` | `tests/test_cluster_merge_basis.py` (9) + 60k-pair equivalence fuzz by reviewer | 1 round, 3 should-fix + 2 nits fixed; 6/6 reviewer mutants killed |
| HDC-OBS-04 rate limits burn the call budget | P2 | only session/auth failures stopped a run | two consecutive `RATE_LIMIT` stop the run; every provider stop records `stop_reason: PROVIDER_<CATEGORY>`; stop line in progress | `e92d273` | `tests/test_provider_stop.py` (12, incl. HTTP 429 path) | 1 round; should-fix changed first-failure stop to two consecutive |
| HDC-OBS-07 `LedgerPriorArt` flags everything, wrong class | P2 | "any 2 tokens" clause; first match wins | ≥2 shared tokens covering ≥50% of the entry (or a named one-token entry); most-shared entry wins | `bce9b80` | `tests/test_ledger_prior_art.py` (8) | 1 round, 3 should-fix + nits fixed |

Every fix was mutation-checked: the protecting test fails when the fix is removed.

## Measured effect

| Measure | Before | After | Evidence |
| --- | --- | --- | --- |
| Generations recoverable after interrupting a 3-call run at call 3 | 0 of 2 | 2 of 2 | `evidence/repro_interrupt_loss_BEFORE.txt`, test suite |
| Live Opus run hard-killed during call 2 | (Phase A: empty directory) | `howldream recover` → PARTIAL run with the completed 181 s call | `post_improvement/KILL_RECOVER_RESULT.txt` |
| Same Phase B clustering through the CLI | no signal | identical clusters + `CLUSTER_MERGES_PHRASE_LINK_ONLY`, ratio 1.0 | `post_improvement/CLUSTER_BEFORE_AFTER.txt` |
| `LedgerPriorArt` on 65 curator-labeled ideas: new ideas flagged | 13/13 | 1/13 | `evidence/ledger_prior_art_{BEFORE,AFTER}.txt` |
| … wrong-class matches | 58 | 2 | same |
| … confirmed rediscoveries flagged (recall cost) | 28/28 | 17/28 | same |
| Doomed calls after a persistent rate limit | up to 3 | 1 (stops on the 2nd) | `tests/test_provider_stop.py` |

The rate-limit stop could not be exercised live without provoking an account limit on
purpose, so its post-improvement evidence is the test suite only.

## Rejected approaches

- **Corpus-frequent token suppression** and **frequent leading-bigram suppression** in
  clustering, and a **Jaccard floor on the phrase link**: each helped one label set and hurt
  the other (`evidence/CLUSTERING_EVALUATION.md`). Shipping any of them would overfit.
- **Retry with backoff on rate limits inside Dream:** adds sleeps and duplicates provider
  policy; deferred in favor of stopping and recording why.
- **Stopping on the first rate limit:** the reviewer showed a single HTTP 429 from a
  per-minute quota would kill a run; replaced by two consecutive failures.
- **Deleting the checkpoint before persisting:** would reopen the crash window; the checkpoint
  is instead excluded from the integrity index and removed after a valid persist.

## Deferred work (backlog, `issues.md`)

#8 persistent discovery catalog · #9 pluggable semantic comparator · #10 per-idea origin in
`cluster --external` · #11 evidence freshness · #12 structured candidate output · #13 provider
child orphaned on hard kill, per-call cap and error message (howl-provider-core) · #14 resume
from checkpoint. Existing #6 (venv drift) recurred.

## Tests

| Gate | Baseline (`95ce731`) | Final (`bce9b80` + mission docs) |
| --- | --- | --- |
| ruff check / format | clean | clean |
| mypy | clean | clean |
| pytest (`-k "not quickstart"`) | 331 passed, 10 skipped | see the final gate line in the mission commit message |

`test_quickstart` fails in every environment checked (mine and three reviewers') because
`.venv/bin/howldream` is missing: issue #6, environmental, not changed here.

## Remaining risks

- Clustering and prior-art matching remain lexical; the new signals make failures visible
  but do not fix mechanical dedup (#9).
- Recovery rebuilds analysis with the current implementation (flagged with
  `RECOVERY_IMPLEMENTATION_CHANGED` when it differs).
- A hard kill still orphans the provider's child process until #13 lands.
- Nothing is pushed or merged to `main`; integration needs authorization (see the final report).

## Commits

`184dbdf` · `f8a6401` · `e92d273` · `bce9b80` (engineering), plus the mission documentation
commit on `mission/claude-opus-beyond-meta`.
