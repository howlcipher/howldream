# HowlDream engineering completion: cumulative creative intelligence

Mission: "Claude Opus — HowlDream: Cumulative Creative Intelligence" (2026-12-04 to 05).
Agent: Claude Opus 5.5 (Claude Code). HowlDream dreams; HowlProof proves. Nothing in this
work treats a generated idea, comparator verdict or validator result as true.

## Acceptance criteria

| # | Requirement | Status | Evidence |
| --- | --- | --- | --- |
| 1 | Integrate prior reviewed commits into local main | **Implemented** | `cb2278a`, then `main` = `0916f27`; `HOWLDREAM_INTEGRATION_REPORT.md` §1 |
| 2 | Repair the dev baseline (venv drift, quickstart) portably | **Implemented** | `scripts/dev_env.py`, issues.md #6 closed |
| 3 | Architectural audit | **Implemented** | `HOWLDREAM_ARCHITECTURE.md` §4 (A1–A8); follow-ups #15–#18 |
| 4 | Persistent, domain-independent discovery catalog | **Implemented** | `catalog.py`, `store.py`; `HOWLDREAM_DISCOVERY_CATALOG_GUIDE.md`; #8 closed |
| 5 | Pluggable conceptual dedup with evaluation (held-out, non-WoW fixtures) | **Partially implemented** | Comparators and comparebench (held-out engineering and education) landed, with an evaluation in `HOWLDREAM_COMPARATOR_EVALUATION.md`. #9's bar (F1 above lexical on the WoW labels, a CI benchmark) is not met. |
| 6 | Novelty-directed dreaming: independent, catalog-aware, gap-directed, cross-pollination, novelty feedback | **Partially implemented** | Three policies, metadata filters, cycle feedback and trends work (Dogfood B shows gap direction moving the search). **Cross-pollination** exists only as advice text; there is no policy that combines families across domains. |
| 7 | Evidence registry with freshness and supersession | **Implemented** | `evidence_registry.py`, reviewed and fixed (cf56592); #11 closed |
| 8 | Native structured candidate output with validation hooks and canonical exports | **Implemented** | `structured.py`, `structured export`, the talent validator (25/25 legal when grounded); #12 closed |
| 9 | Per-idea provenance | **Implemented** | per-idea origin in `cluster --external` and the catalog; #10 closed |
| 10 | Checkpoint resume | **Implemented** | `howldream resume` plus fixes (1a4e39a, f3c7262, b20aaf3, ca73c67); dogfooded on real AGY data; #14 closed |
| 11 | Provider reliability in HowlProviderCore (orphans, timeout cap and messages, budget reporting) | **Implemented, release deferred** | provider-core PR #10 merged (`4356301`). Budget reporting is in the HowlDream manifest (`budget_enforcement`). Not released, and HowlDream still pins v0.2.1. |
| 12 | Mission coordination | **Implemented as a documented protocol; lease deferred** | `HOWLDREAM_ARCHITECTURE.md` §6: three options with pros and cons. A lease cannot govern the clients that caused the observed contention. |
| 13 | Dogfood A: migrate the WoW history, native Warlock/Priest/Shaman cycle | **Partially implemented** | Migration done (162 discoveries). Warlock is grounded and complete; Priest is grounded but partial; Shaman was never run grounded. WoW runs were stopped by the operator on 2026-12-05. |
| 14 | Dogfood B: software architecture, two sessions | **Implemented** | `HOWLDREAM_NATIVE_DOGFOOD.md` (independent, then gap-directed) |
| 15 | Dogfood C: unrelated domain | **Implemented** | rural library outreach |
| 16 | Sequential cross-provider comparison (Claude vs AGY) | **Partially implemented** | Same request, run sequentially. AGY reached 3 of 4 slots because of its rate limit. Overlap was judged by the offline structured comparator plus the author's reading (biased: the author is Claude). |
| 17 | Journal, roadmap, backlog | **Implemented** | journal `2026-12-03-howldream-cumulative-creative-intelligence-catalog-comparato`; `ROADMAP.md`; `issues.md` #8–#18 |
| 18 | Seven deliverables | **Implemented** | listed below |
| 19 | Focused signed commits, independent review | **Partially implemented** | All commits are SSH-signed. The core features each had independent review, with fixes re-verified. Late follow-ups (`50c263b` filter, `8188a8a` promote, `d7e7832` withheld warning, `bd9111f`, `fc70159`, `bfb1a18`, `6304f46`, `ca73c67`) were mutation-tested and passed CI and Devin Review, but had no dedicated independent agent review. |
| 20 | Final integration review before merge | **Deferred** | No separate integration-review agent ran. The operator asked to commit and merge, and review agents were held back to avoid the shared rate limit. CI on all four Python versions, ecosystem and Pages checks, and Devin Review passed. |

## What was found and fixed by using HowlDream

- Catalog steering could not be scoped to a class, so the catalog filter was added.
- Structured fields could not act as scope keys, so `--promote` was added.
- Discovery purpose silently dropped the talent sheet (0/33 legal), so the withheld-evidence
  warning was added. With the sheet sent, 25/25 builds were legal.
- Resume refused runs with failed slots and no stop reason; fixed.
- The provider comparator's budget guard correctly refused a 63-call comparison.
- The rate-limit stop and interrupt persistence worked under real conditions.

## Mistakes made during the mission, recorded so they are not repeated

- Gates once read only `tail -1`, which hid a ruff error; flake8 and the CI Python matrix
  were missing until CI caught them.
- Dogfood requests were set to `purpose: discovery`, wasting 10 Claude calls on ungrounded
  WoW builds.
- I reported "0 of 28" illegal builds before recomputing; the true figure is 0 of 33.
- My first draft of the evidence document claimed an independent review that had not yet
  happened. It was corrected, and the review was then run (no blocker, 5 should-fix items,
  all fixed).
- A provider-core worktree was deleted while a running job imported from it. A symlink
  restored it, and the reaper's fallback covered the gap.

## Deliverables (absolute paths)

- `/run/host/run/media/system/tallgeese/dev/howldream-eng2/dogfood/engineering-cumulative-2026-12-04/HOWLDREAM_INTEGRATION_REPORT.md`
- `/run/host/run/media/system/tallgeese/dev/howldream-eng2/dogfood/engineering-cumulative-2026-12-04/HOWLDREAM_ARCHITECTURE.md`
- `/run/host/run/media/system/tallgeese/dev/howldream-eng2/dogfood/engineering-cumulative-2026-12-04/HOWLDREAM_DISCOVERY_CATALOG_GUIDE.md`
- `/run/host/run/media/system/tallgeese/dev/howldream-eng2/dogfood/engineering-cumulative-2026-12-04/HOWLDREAM_COMPARATOR_EVALUATION.md`
- `/run/host/run/media/system/tallgeese/dev/howldream-eng2/dogfood/engineering-cumulative-2026-12-04/HOWLDREAM_EVIDENCE_AND_STRUCTURED_OUTPUT.md`
- `/run/host/run/media/system/tallgeese/dev/howldream-eng2/dogfood/engineering-cumulative-2026-12-04/HOWLDREAM_NATIVE_DOGFOOD.md`
- `/run/host/run/media/system/tallgeese/dev/howldream-eng2/dogfood/engineering-cumulative-2026-12-04/HOWLDREAM_ENGINEERING_COMPLETION.md`

After the follow-up merge, the same files are on `main` in
`/run/host/run/media/system/tallgeese/dev/howldream/dogfood/engineering-cumulative-2026-12-04/`.

## Open items

- #9: provider or embedding comparator F1 on the WoW labels, and a CI benchmark.
- #15: single call ledger. #16: cap command calls at the budget (needs a provider-core
  release). #18: minimum judged count before trending.
- Cross-pollination policy (requirement 6).
- A provider-core release, then a HowlDream pin bump to pick up the reaper.
- Never push `mission/claude-opus-beyond-meta` or the `fix/*` local branches (they hold
  pre-sanitization commits).
