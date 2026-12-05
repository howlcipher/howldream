# HowlDream integration report

## 1. Prior reviewed work into local main (mission start, 2026-12-04)

Local `main` was fast-forwarded from `95ce731` (then `origin/main`) to `cb2278a`: 8 signed
commits from the earlier Claude Opus WoW mission. Each had an independent review on
record, and the integration review returned "safe" with nits, which were fixed in `cb2278a`.

| Commit | Change |
| --- | --- |
| `184dbdf` | persist interrupted runs; checkpoint recovery (`howldream recover`) |
| `f8a6401` | record cluster merge basis; flag phrase-only merging |
| `e92d273` | stop runs on persistent rate limits and record why |
| `bce9b80` | prior-art ledger matching by containment |
| `d3c8d10` | Claude Opus WoW Forever mission docs and backlog (#8–#14) |
| `409fc0a` | dogfood wrapper path |
| `1461824` | `scripts/dev_env.py`: detect relocated venvs, build checkout-local environments (backlog #6) |
| `cb2278a` | integration review nits |

Before the merge, unlicensed third-party tooltip text (timesaver.gg, gamingcy) was removed
from the mission's research data, and the history was rewritten so that no commit reachable
from `main` contains it. The older local branches `mission/claude-opus-beyond-meta` and
`fix/*` still hold the pre-sanitization commits. **They were never pushed and must not be.**

## 2. Mission work: PR #26 (merged 2026-12-05)

- **Branch and merge:** `feat/discovery-catalog`, 26 commits on top of `cb2278a` (34 since `95ce731`, the previous `origin/main`). Merged as
  `0916f27` (<https://github.com/howlcipher/howldream/pull/26>).
- **Signatures:** every commit is SSH-signed (`%G?` = G).
- **Sanitization:** a scan of `origin/main..HEAD` before the push found no unsanitized
  third-party text in any commit.
- **Reviews:** independent reviews of the catalog and store, comparators, structured output,
  novelty, resume and the evidence registry. Every blocker and should-fix item was fixed with
  a regression test that fails when the fix is reverted, and the fixes were re-verified by
  the reviewer.

**CI history:**

| Run | Result | Cause | Fix |
| --- | --- | --- | --- |
| 1 | failed on 3.11–3.14 | resume tests picked up lock files in the output root; deep-schema size measured before the depth check (`RecursionError` on 3.11–3.13); a test assumed 3.14.4 JSON behaviour | `bfb1a18` |
| 2 | failed on 3.14 (3.13 cancelled by fail-fast) | CI's 3.14.7 parses 100k-deep JSON that 3.14.4 rejects | `6304f46` |
| 3 | **all green**: verify 3.11/3.12/3.13/3.14, ecosystem-integration, pages-qa, Devin Review | – | – |

On `main` after the merge, CI passed. The Pages deploy failed twice on GitHub's side
("Deployment failed, try again later", then duplicate artifacts on a re-run). A fresh
`workflow_dispatch` run succeeded, and <https://howlcipher.github.io/howldream/> returns
200.

**Local gate before the push:**
- format, ruff, flake8 (100 columns), mypy;
- pytest: 596 passed on 3.14.4, and 584 passed with 10 ecosystem skips on each of 3.11,
  3.13 and 3.14.7;
- the schema check, CLI examples, build, bandit and pip-audit.

**Process lessons.** The first local gate omitted flake8 and the Python matrix, and one step
read only `tail -1`, which hid a ruff failure. Gates now check every exit code and run the
CI matrix in throwaway uv environments.

## 3. howl-provider-core: PR #10 (merged 2026-12-05)

- **Merge:** `fix/child-lifecycle` (`c5762ef`, `5df98c3`, `0836f02`, all signed) merged as
  `4356301` (<https://github.com/howlcipher/howl-provider-core/pull/10>). CI was green on the
  PR and on `main`. Local `main` was fast-forwarded and the worktree removed.
- **Not released:** HowlDream still pins v0.2.1, so HowlDream installs do not get the reaper
  until a provider-core release and a pin bump (backlog #16 needs one too).

## 4. Follow-up: PR `feat/dogfood-results`

Dogfood B/C outputs, the grounded Dogfood A runs, the resume fix found in Dogfood C
(`ca73c67`), and the remaining deliverables. The merge result is recorded in
`HOWLDREAM_ENGINEERING_COMPLETION.md`.

## 5. Left untouched on purpose

- `dogfood/wow-forever-beyond-the-meta-2026-12-02/` in the main checkout belongs to AGY's
  stalled Mission II: untracked, never committed, never modified.
- The `howldream-claude` worktree (`integrate/2026-12-04`, merged) is kept because its
  `.venv` is the working test environment.
