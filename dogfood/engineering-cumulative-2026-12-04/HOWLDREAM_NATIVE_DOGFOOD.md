# HowlDream native dogfood (cumulative creative intelligence mission)

All runs are native HowlDream (`howldream explore` / `resume` / `catalog`), strictly
sequential, with outputs in `runs/` and the catalogs in `catalogs/`. Claude ran as
`claude-opus-5-5` at medium effort (`operator/claude_opus_medium.json`). AGY ran as
`gemini-4-hydrogen-medium` (`operator/agy_hydrogen_medium.json`); AGY does not report an
observed model, so its records say `unknown`. All numbers below were recomputed from the run
artifacts.

Costs are the CLI-reported `total_cost_usd` for Claude: $6.40 across all Claude runs below.
AGY reported no cost.

## Dogfood A: WoW Forever, catalog migration and native cycles

**Migration.** The curated history (162 concepts: Hydrogen Mission I, Claude Phase A, Claude
builds, Hydrogen Mission II partial) became `catalogs/wow`:
- 162 discoveries, each with its own origin; 29 have no recorded model and are marked so;
- 283 proposed `related_but_distinct` relationships;
- the chain verifies (445 events), and a second import changed nothing.

Class coverage was thinnest for Druid (5), Paladin (6) and Warrior (7), and thickest for
Priest (34).

**First native pass: an operator error, kept as evidence.** The requests used
`purpose: discovery`, which deliberately sends no evidence to generation. The talent sheet
never reached the model.

| Run | Status | Calls | Structured builds | Talent-legal |
| --- | --- | --- | --- | --- |
| Warlock `hd-20261204-221453` | COMPLETE | 4 | 19 | **0 / 19** |
| Priest `hd-20261204-222227` | PARTIAL (rate limit) | 4 | 14 | **0 / 14** |
| Shaman `hd-20261204-222627` | PARTIAL, `PROVIDER_RATE_LIMIT` | 2 | 0 | – |

The validator's errors were real: rank caps exceeded (Fel Concentration 5/3), talents that
do not exist ("Improved Healthstone"), unmet row prerequisites. The rate limit came from
review agents running on the same account at the same time; HowlDream stopped after two
consecutive rate limits and kept every completed call. The run said nothing about the
withheld evidence, which led to `EVIDENCE_WITHHELD_FROM_GENERATION` (d7e7832).

**Grounded rerun (`purpose: development`).**

| Run | Status | Calls | Structured builds | Talent-legal |
| --- | --- | --- | --- | --- |
| Warlock `hd-20261205-172908` | COMPLETE | 4 | 16 | **16 / 16** |
| Priest `hd-20261205-173836` | PARTIAL, `INTERRUPTED` | 3 | 9 | **9 / 9** |
| Shaman | not run | – | – | – |

With the talent sheet sent, all 25 builds were structurally legal, against 0 of 33 without
it. Novelty provenance for each run records `catalog-aware`, the class filter and the
injected family count (Warlock 28, Priest 34, Shaman 27 in the first pass). The operator
then stopped all WoW character runs: Priest was interrupted cleanly (PARTIAL, persisted, no
orphaned process) and Shaman never started. The interrupted Priest run has no exploration
envelope, because the envelope is written only when `explore` finishes.

## Dogfood B: software architecture, two sessions

**Problem:** one source of truth for provider-call accounting across the run loop, crash
recovery and resume. This is HowlDream's own audit finding A1/A2, with the current design
supplied as evidence. Output was structured (`approach`, `mechanism`, `invariants`,
`failure_modes`, `migration_cost`) with 0 invalid items in either session.

| Session | Policy | Builds | Approaches |
| --- | --- | --- | --- |
| s1 `hd-20261205-174436` | independent | 21 | other 6, write-ahead-intent-log 4, event-sourced-ledger 4, idempotency-keys 4, derived-from-checkpoint 3, external-transactional-store **0** |
| s2 `hd-20261205-174833` | gap-directed on s1's catalog (21 families injected, 1 directive) | 21 | external-transactional-store **9**, derived-from-checkpoint 6, other 5, event-sourced-ledger **1** |

**Findings:**
- **Gap direction moved the search.** The approach s1 never produced became the most
  frequent in s2, and the approaches s1 had covered receded.
- **s2 produced designs s1 lacked:**
  - interval-valued `[proven, possible]` call counts instead of a single number;
  - provider-side reconciliation of unknown calls through client request tags;
  - a fixed-width positional attempt file;
  - an SQLite ledger whose triggers enforce append-only writes and the budget.
- **s1 repeated itself.** "Write-ahead intent/outcome log with a single fold" appears four
  times in near-identical words.
- **Novelty cycles are optimistic.** The structured comparator recorded new shares of 0.857
  (s1) and 0.619 (s2). It cannot see paraphrases, so these shares overstate novelty: s1's
  four write-ahead variants count as distinct.
- **The provider comparator was refused.** Its budget check said s2 would need 63 calls
  (21 candidates × top-3) against a cap of 9, and it refused before spending any. The guard
  worked; the operator cap was unrealistic. The comparison finished with the offline
  structured comparator.

## Dogfood C: an unrelated domain, Claude versus AGY

**Problem:** low-cost outreach to homebound patrons for a two-person rural library with no
budget increase. The identical request (`requests/dogfood_c/library.json`, structured
`channel` / `staff_hours_per_week` / `first_step` / `risks`) went to each provider in turn.

| Provider | Status | Calls | Records | Builds | Latency per call |
| --- | --- | --- | --- | --- | --- |
| Claude `hd-20261205-175431` | COMPLETE | 4 | 4 | 31 | 27–61 s |
| AGY `hd-20261205-175741` | PARTIAL (2 rate limits between successes) | 4 | 2 | 8 | 24–29 s |
| AGY resume 1 `hd-20261205-175945` | PARTIAL | 2 | 3 (2 carried) | 12 | 31 s |
| AGY resume 2 `hd-20261205-180027` | PARTIAL | 1 | 3 (3 carried) | 12 | – |

**Findings:**
- **Both providers respected the schema** (0 invalid items) and the constraints: they
  suggested landline-first channels, protected reading privacy with sealed bags and proxy
  consent, and kept staff hours to 1–5 per week.
- **Overlap.** By the structured comparator (offline, no paraphrase recall), 2 of AGY's 8
  first-run ideas relate to Claude's and 6 are new. Reading them side by side, nearly every
  AGY idea has a Claude counterpart: porch drop-off of sealed bags, books by mail, riding
  along with partner organizations, a dial-a-story line, clinic recovery kits, trusted
  proxies. This is the author's reading; the author is Claude, so treat it as biased. The
  structured share understates overlap, the same blind spot as Dogfood B.
- **Breadth.** Claude produced more ideas per call (31 versus 8 from four calls),
  including some AGY did not reach: community radio reading slots, homebound oral-history
  contributors, playback device kits and supervised student phone readers.
- **Resume, dogfooded on real data.** Resume first refused AGY's PARTIAL run because it had
  no `stop_reason` (rate limits between successes trigger no stop rule). That gap was fixed
  (ca73c67). Two resumes then carried 2 and 3 slots without replaying them and filled one
  more slot. AGY kept rate-limiting the last slot, so the AGY dataset ends at 3 of 4 slots.

## Engineering defects found by this dogfood and fixed

| Found | Fix |
| --- | --- |
| A focused WoW explore received the newest families of all classes | `--catalog-filter` (50c263b) |
| Structured fields were invisible to scope keys, dimensions and filters | `--promote` (8188a8a) |
| Discovery purpose silently withheld the talent sheet | `EVIDENCE_WITHHELD_FROM_GENERATION` (d7e7832) |
| Resume refused PARTIAL runs that had failed slots and no stop | ca73c67 |
| Deleting a provider-core worktree under a running job | Recovered with a symlink; the reaper's direct-launch fallback covered the gap |

## Limits of this evidence

- Small samples: one or two runs per condition, medium effort.
- Comparisons used the offline structured comparator, which cannot detect paraphrases.
- Claude authored the requests and also judged the Claude-versus-AGY overlap.
- Shaman was never run grounded, and AGY's data is incomplete because of its rate limit.
