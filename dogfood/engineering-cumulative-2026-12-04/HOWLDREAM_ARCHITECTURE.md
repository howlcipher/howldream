# HowlDream architecture (cumulative creative intelligence)

Status: as of branch `feat/discovery-catalog` (base local `main` `cb2278a`), 2026-12-04.
Repository: `/run/host/run/media/system/tallgeese/dev/howldream-eng2`.

HowlDream **generates and organizes ideas**. It does not prove them. Every idea it stores is
`UNVERIFIED`, and nothing in this work changes that. Proof belongs to HowlProof; the
existing `proof_bridge` hands over candidates and never imports a verdict as a fact.

## 1. Layers

```
                 operator (CLI)                       other Howl components
                      |                                      |
        +-------------+------------------+        howl.exploration/v1 request
        |  cli.py  (run, explore, resume, recover, catalog, evidence, structured)
        +-------------+------------------+
                      |
   +------------------+-------------------------------------------------+
   | engine.py: bounded run loop                                         |
   |  prompt_for -> provider.generate -> record -> checkpoint -> analyze |
   |  structured first pass + counted repair; prior-art retries          |
   |  recover_run / resume_run / budget_enforcement                      |
   +---+-----------+-------------+-------------+-------------+-----------+
       |           |             |             |             |
  providers.py  structured.py  prior_art.py  evidence_registry.py  novelty.py
  (mock, http,  (schema subset, (retry when   (content-addressed     (policies, gaps,
   command via   parse, repair,  an idea       versions, freshness,   cycle feedback)
   provider-core) validators)    exists)       supersession)              |
                                                                       catalog.py
                                                       (DiscoveryCatalog on store.py,
                                                        relationships, cycles, export)
                                                                          |
                                                                   comparators.py
                                                       (lexical / structured / provider)
```

Persistence is two kinds of append-only file:

| Store | File | Writers | Integrity |
| --- | --- | --- | --- |
| Run artifacts | `runs/<id>/` (manifest, baseline, candidates, claims, ...) plus `checkpoint.jsonl` | `engine.persist`, `_checkpoint` | file hashes in the manifest; checkpoint replay on recovery |
| Event stores | `catalog/events.jsonl`, `evidence/events.jsonl` | `EventStore.transact` | hash chain, flock, single fsynced batch, torn-tail repair |

## 2. New modules in this work

| Module | Responsibility | Key invariant |
| --- | --- | --- |
| `store.py` | Generic hash-chained JSONL event store | A write is one batch under an flock. An incomplete final batch is ignored and dropped on the next write. `verify` reports errors and never raises. |
| `catalog.py` | Persistent, domain-independent discovery catalog | Discoveries are always `UNVERIFIED`. Imports cannot claim HowlDream authorship. Relationships need both ends. A human review is never overwritten by a proposal. |
| `comparators.py` | Pluggable "is this idea already known?" | Code owns exact duplicates, origin (same origin means duplicate, a different one means rediscovery) and scope. A model supplies only a label from a fixed set. Cross-scope verdicts are capped at `related_but_distinct`. |
| `evidence_registry.py` | Versioned evidence with freshness and supersession | The id is `id@sha256`. The run manifest records `evidence_status` but never changes the evidence actually sent. |
| `structured.py` | Schema-described candidates | Never raises on model output. Invalid items are kept with their errors. A repair is a separate counted call. Validators run with a minimal environment and cannot abort a run. |
| `novelty.py` | Independent, catalog-aware and gap-directed policies; cycle feedback | Catalog text is untrusted context and never enters `constraints`. Unresolved comparisons are not counted as "not new". |
| `engine.resume_run` | Continue a PARTIAL run in a child | Completed slots are carried, never replayed. The in-flight call counts as spent. Concurrent and repeated resumes are refused. |

`participation.py` gained per-idea origin: each externally clustered idea keeps its own
provider/model instead of inheriting the batch's.

## 3. Cross-repository changes

`howl-provider-core` (branch `fix/child-lifecycle`, `c5762ef`, `5df98c3`, `0836f02`, not
released; HowlDream still pins v0.2.1):

- A Linux reaper kills the command's process group when the host dies (PR_SET_PDEATHSIG,
  SIGUSR1, acted on only when the parent really changed). Timeout and cancellation keep the
  command's SIGTERM grace period.
- The per-call timeout cap rose from 600 s to 3600 s, and limit errors now state the
  allowed range.
- Commands launch directly when no usable interpreter exists.

HowlDream's own budget is still capped at 600 s per call in `ProviderConfig`. The command
profile's real timeout now appears in `manifest.budget_enforcement`.

## 4. Architectural audit

Findings from reading the code during this work, ranked by risk. "Fixed" means fixed on this
branch with tests. The rest are recommendations and are tracked in `issues.md`.

| # | Finding | Risk | Status |
| --- | --- | --- | --- |
| A1 | `engine.py` is 1,820 lines. The run loop mixes generation, prior-art retries, structured repair, checkpointing and failure policy in one nested `while`. Every feature in this mission touched it. The resume review's accounting defects (R1–R4) and a name collision during recovery (`target`, found while writing) came from that coupling. | High (change risk) | **Recommendation:** extract a `SlotRunner` (one slot: generate, prior-art check, accept, repair) and a `CallLedger` (attempted, completed and in-flight counts used by run, recover and resume). R1–R4 were all accounting bugs that one ledger would have prevented. |
| A2 | Call accounting is computed three ways: the live `call_count`, `recover_run` from checkpoint entries, and `resume_run` from records plus errors. | High | Partly fixed: resume now accounts for repairs, carried records and killed parents and children. The `CallLedger` refactor (A1) is the root fix. |
| A3 | Two timeout authorities: `ProviderConfig.timeout_seconds` (≤600, persisted) and the command profile (≤3600, not persisted). | Medium | Disclosed: `budget_enforcement` records the effective value. **Recommendation:** pass `min(profile, budget)` per call once provider-core takes a per-call timeout. |
| A4 | Untrusted text has several channels into prompts: evidence, objective, injected material, unverified candidate context, explored families and catalog context. Only some had untrusted labels. | Medium | Fixed for catalog context, and the instruction sentence names all of them. **Recommendation:** one `untrusted_inputs` section in the prompt contract. |
| A5 | `Experiment` and `ExplorationRequest` duplicate field validation (constraints, families, catalog_context), and a review found them out of step. | Medium | Fixed for catalog_context. **Recommendation:** shared validators. |
| A6 | Run directories are discovered by scanning the output root (`_prior_resumes`, CLI listing). Children in another root are invisible. | Low | Documented. A per-parent resume ledger would close it. |
| A7 | Event stores rebuild state by replaying the whole log on each `state()`. Fine at 445 events; linear growth. | Low | **Recommendation:** snapshot or cache keyed by `last_seq` beyond about 10k events. |
| A8 | Prompt templates are versioned by hand (`TEMPLATE_VERSION`). The bump to v3 was found in review, not by a test. | Low | **Recommendation:** a test that fails when the template hash changes without a version bump. |

## 5. What HowlDream deliberately does not do

- It does not treat a comparator verdict, catalog relationship or validator result as truth.
  Each is a proposal or a structural check recorded beside the idea.
- It does not merge ideas automatically. `catalog compare --record` proposes relationships,
  and accepting them is a separate, human act.
- It does not filter what the model may dream. The novelty policies steer; they never
  censor.
- It does not claim exactly-once remote execution. Possibly completed calls are reported as
  such.

## 6. Mission coordination

**Observed:** several agents work in this repository at once. AGY's Mission II stalled with
an untracked directory in the main checkout, and this mission used its own worktrees. The
coordination failures this mission actually saw:

1. **Shared account rate limits.** Dogfood A's first pass hit the Claude rate limit while
   independent review agents ran on the same account. HowlDream stopped cleanly after two
   rate limits in a row and kept its completed calls, and `resume` can finish the work.
2. **Shared working directories.** Another mission's untracked output sat in the main
   checkout. Worktrees per mission avoided any overwrite.
3. **Repeated resumes and concurrent writers.** Concurrent writers of one run or catalog are
   serialised by flocks. Repeated resumes are refused unless `--allow-repeat`.

**Options considered for HowlDream:**

| Option | Pros | Cons |
| --- | --- | --- |
| A. Document a protocol (worktree per mission, journal entry, sequential provider use, `resume` after a rate-limit stop) | Free. Works for every agent type, including non-HowlDream consumers (review subagents, AGY) that share the limit. | Advisory only. |
| B. A HowlDream-local provider lease (an flock semaphore with N slots under `~/.howldream/leases`) | Serialises parallel HowlDream processes automatically. | Cannot see the other consumers that caused the observed rate limit (Claude subagents, interactive sessions, AGY), so it would give false confidence. Adds cross-process state. |
| C. A shared ecosystem lease in howl-provider-core | Covers every Howl component. | Still blind to non-Howl clients. Needs a design across repositories and a release. |

**Decision:** A, with the safety mechanisms that already exist (the rate-limit stop,
`resume`, flocks, refusal of repeated resumes). A lease (B or C) is not justified by the
evidence: the observed contention came from clients no HowlDream lease can govern. Protocol:
1. One worktree per mission.
2. A journal entry before starting.
3. Provider calls strictly sequential within a mission; no review agents during a long
   native provider run.
4. After `stop_reason: PROVIDER_RATE_LIMIT`, wait for the reset and run
   `howldream resume`; do not start a new run.
5. Never commit another mission's untracked output.
