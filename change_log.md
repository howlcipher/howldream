# Changelog

## Planning placement

The root marker identifies canonical HowlDream planning. The historical
[roadmap](https://github.com/howlcipher/howldream/blob/3986a333a75979b8fb87018fbc5f2561151ecb14/ROADMAP.md) and [backlog](https://github.com/howlcipher/howldream/blob/3986a333a75979b8fb87018fbc5f2561151ecb14/issues.md) remain available at their source revision.

## Unreleased

- **CI lint tools are pinned.** `mypy`, `ruff` and `flake8` in the `dev` extra are now exact pins (`mypy==2.5.0`, `ruff==0.17.8`, `flake8==7.5.0`, and the `types-PyYAML` stubs mypy reads) instead of open `>=` ranges, so a new upstream release can no longer fail `main` on unchanged code. The gates pass on this tree at these pins. Raising a pin is documented in CONTRIBUTING.md ("Raising the lint tool pins") and README.md. `tests/test_dev_lint_pins.py` guards the pins and checks that CI installs `.[dev]` and does not install any of them separately.
- **Internal refactor, no behavior change: one call ledger and one slot runner.** `run`, `recover_run` and `resume` now record and read provider calls through a single `CallLedger` (`call_ledger.py`), and generation, prior-art checks, acceptance and structured repair run through one slot runner. Checkpoint entries, manifests, call counts, budget handling, CLI and file formats are unchanged; new characterization tests pin the artifacts `run`, `recover` and `resume` write.
- Fix a mypy 2.5 type error in `cli.py`: the `audit-report` and `export-proof` branches reused one variable name for different types. CI installed the latest mypy, so `main` started failing without a code change.
- **Behavior change: small cycles no longer drive novelty trend advice.** `catalog compare
  --cycle` summaries now record `judged` (candidates with a resolved comparison). `catalog
  cycles` (`novelty.trend`) ignores any cycle whose `judged` is below `min_judged` (default
  5, `MIN_JUDGED_FOR_TREND`): it is listed in the new `below_floor_cycles` field (label,
  seq, judged), excluded from `new_share_by_cycle`, the diminishing-returns run and the
  low-novelty check, and skipped rather than breaking a run of larger cycles. A cycle with
  exactly `min_judged` is eligible. For cycles recorded before `judged` existed it is
  derived to match the denominator that cycle's `new_share` used: `candidates - unresolved`
  (else `by_classification` without the unresolved label) when `unresolved` was recorded,
  and `candidates` (else all of `by_classification`) for the oldest summaries, whose share
  was over every candidate. Old one-candidate cycles are below the floor too. Known limit: a
  derived count that is too small can wrongly floor a cycle: mostly that hides advice, but
  it can also surface advice from an older cycle when a newer high-share one is skipped. A
  cycle where it cannot be derived stays eligible and is counted in `legacy_cycles_unjudged`
  (whether or not it has a share; a cycle with a malformed share is invalid instead and is
  not counted there, even when `judged` cannot be derived). A malformed `judged`, a
  `new_share` that is not a finite number from 0 to 1, or a malformed summary no longer
  crashes the command: the cycle is listed in `invalid_cycles` (label, seq, reason) and
  ignored; a known below-floor count is still listed in `below_floor_cycles`. New fields:
  `min_judged`, `below_floor_cycles`, `invalid_cycles`, `legacy_cycles_unjudged`,
  `latest_cycle_skipped` (the latest recorded cycle gave no share) and
  `advice_suppressed_reason` (set whenever cycles exist but none contributes a share; null
  for an empty catalog). Advice text now says "latest cycle with a usable share" and
  "consecutive cycles with usable shares". A single eligible low cycle still reports
  `low_novelty`. Non-finite numbers anywhere in the `catalog cycles` response, including a
  label or seq copied into a diagnostic list, are emitted as null (raw cycles are also
  flagged `non_finite_replaced`) so the output stays strict JSON; stored data is unchanged.
  No CLI flag was added. Tests: `tests/test_novelty.py`.
- **Behavior change: the exploration budget now bounds each prior-art research call.** The
  up to 25 queries of one research call (`--prior-art-command` or the built-in web search)
  share the budget as a research deadline: each query gets the smaller of its own limit and
  the time left, and queries still waiting when it passes are skipped. The manifest
  `prior_art_command_timeout_seconds` gains `research_deadline_seconds`,
  `research_deadline_enforcement` (`hard_subprocess`, `checked_between_queries`, `none`,
  `not_configured` or `unknown_api_supplied`) and `max_queries_per_research_call`; its note
  now explains the shared deadline. The web search checks the deadline between queries and
  urllib has no DNS timeout, so it can overrun. Built-in researchers record a
  `prior_art_research` summary (counts, deadline, `complete`, `stopped_by`; no query text or
  timings) on each candidate record. A no-match result that stopped at the deadline is
  `PRIOR_ART_INCONCLUSIVE` in `explore` provenance (an additive value in the existing
  free-form `novelty_status` extra), adds an unresolved issue and one
  `PRIOR_ART_RESEARCH_INCOMPLETE` run warning; it adds no `PRIOR_ART:` family, triggers no
  retry and does not change candidate status. Whether a timeout was a deadline cut is
  decided when the query is dispatched (the query was bounded by the time left, not by its
  own limit), not by comparing clock readings afterwards, and the research clock starts
  before the query list is built. A query that fails for another reason still reads as no
  match (scope limit). The budget is still per call: by owner decision there is
  no whole-run deadline, and `budget_enforcement.whole_run_deadline` now carries a note
  saying so, conditional on the provider: built-in command calls are hard-bounded, HTTP
  and web search are bounded per socket operation and can overrun, and a caller-supplied
  provider's enforcement is unknown, so total time is not guaranteed by these limits. The
  built-in web search also no longer aborts a run on a response it cannot use (JSON that is
  not an object, non-list results, a hit that is not an object, undecodable or truncated
  bodies, `http.client` errors); each is a failed query that reads as no match. A truncated
  body (shorter than its Content-Length, or at the 100 000-byte read cap with data pending),
  a non-list `results` that would fall through to `hits`, a malformed hit after a matching
  one, deeply nested JSON (`RecursionError`) and non-UTF-8 command output are failed queries
  too, for both built-in researchers. `forbid_local_inference` now also rejects a proxied
  command provider, and the incomplete-research warning counts cut queries as well as skipped
  ones. A declared Content-Length above the read cap, a present non-string `title`,
  `content`, `snippet` or `url`, any text a UTF-8 store cannot hold (lone surrogates), and a
  command match whose fields are not strings (or `matched_terms` not a list of strings) are
  failed queries as well; checkpoint recovery ignores non-integer research counts. Conflicting or invalid
  duplicate Content-Length headers and a supplied non-string `source_ref` or `url` (even a
  falsy one) are failed queries too, and a command's `matched`/`captured` verdict must be a JSON
  boolean (the string "false" or the number 1 no longer counts as a match). A timed-out
  `--prior-art-command` or `--structured-validator` now runs in its own process group and the
  whole group is killed and reaped, so a grandchild no longer outlives the query (previously
  only the direct child was killed); on a platform without process groups the manifest says
  `hard_subprocess_direct_child` instead of `hard_subprocess`. Cleanup after a kill is bounded
  (about 2 s), so a descendant that left the group and holds the output pipes cannot stall
  the run. Responses and command output are also failed queries when they carry duplicate
  JSON keys at any depth, or when a web response has Transfer-Encoding beside Content-Length.
  Helper commands are read as UTF-8 on stdout only (stderr is discarded, so non-UTF-8 stderr
  no longer fails a call), a denied group kill falls back to killing the direct child so the
  timeout is still reported as a cut, and an interruption (Ctrl+C) after the leader was reaped still kills the workers it
  started (a process group id is not reused while the group has members), while the
  direct-child fallback never signals a reaped pid. Limits: on
  Windows, after a direct-child kill the cleanup can still block until a descendant that
  inherited the output pipes exits, because CPython's Windows pipe reader threads cannot be
  interrupted. Separately, a wrapper that delegates to a built-in provider without
  advertising its class (for example `Mock(wraps=real)` without `spec`) is indistinguishable
  from a custom provider and, like any caller-supplied provider, is trusted by `local_only`
  and `provider_allowlist` (unchanged behavior). A run made through a proxied built-in provider
  (whose real configuration cannot be read without probing it) records
  `provider_source: "proxied_builtin"` in the manifest, is `CONFIGURATION_REPLAY_NOT_GUARANTEED`,
  and `replay` and `resume` refuse to rebuild it from `experiment.json` unless a provider
  override is given. `NaN`, `Infinity` and `-Infinity` in command output or a search response
  are failed queries (they are not JSON), as are numbers that overflow to infinity such as
  `1e400`; the structured validator's verdict is read with the same strict parser (a duplicate
  key or non-finite number makes it unavailable, never valid). If a killed helper cannot be
  reaped, the call no longer waits for it without limit. A structured validator whose output is longer than its 100 000-character cap is unavailable
  (it is never parsed as a prefix), and its `errors` must be a list of UTF-8-encodable strings
  (a lone surrogate, a number or a nested list makes it unavailable), so a diagnostic can no
  longer break artifact persistence. Known web-search limit: `http.client`
  tolerates malformed chunk delimiters (for example "XX" instead of CRLF) and returns the
  payload, so chunked framing is not verified beyond what the library checks, alongside the
  Content-Length checks above. No schema change.
- **Fix: provider probes use the concrete type.** `explore`, replay, resume and the remote
  checks read built-in transport state (`config`, `adapter`, `base`) only when
  `type(provider)` is, or derives from, the built-in class. `isinstance()` honours
  `__class__`, so a spec proxy such as `Mock(spec=HTTPProvider)` was probed and could crash
  the run. An object that only claims to be an `HTTPProvider` or `RemoteCommandProvider`
  (a spec proxy, `weakref.proxy`, a `Mock` wrapping a real provider) is now treated as
  remote without reading any attribute, so it fails closed: `local_only`, the
  `provider_allowlist` (checked as `openai_compatible` or `command`), `forbid_local_inference`
  (its endpoint cannot be verified) and the `--allow-remote` requirement of replay and resume
  all apply to it. It is still disclosed as `unknown_api_supplied` with a null limit. Real
  subclasses are still recognised.
- **Behavior change: the exploration duration budget now caps command timeouts.**
  `explore` previously applied `budget.max_duration_seconds` (default 120) only to HTTP
  providers, so a command profile with a longer `timeout_seconds` (for example 450 or up to
  3600) was both enforced and disclosed above the request budget. Each explore run now uses
  min(profile, budget) for the command provider, `--prior-art-command` (10 s default, per
  query) and `--structured-validator` (30 s default, per item). The operator's provider
  object is never changed. A long-running profile therefore times out at 120 s unless the
  request sets `max_duration_seconds` (up to 600) or the CLI passes the new
  `explore --max-duration-seconds`. The budget is a per-call limit, not a whole-run
  deadline. Runs and commands other than `explore` (and replay or resume of runs recorded
  without a budget) keep the profile timeout unchanged.
- The manifest `budget_enforcement.per_call_timeout_seconds` for command providers now also
  records `profile_seconds` and `budget_seconds`, and `set_by` is `exploration_budget` when
  the budget lowered the limit (`caller_capped_provider` when a provider the caller already
  capped is lower than its profile and no budget applies). `budget_seconds` is recorded for
  every provider kind, so a mock or HTTP exploration replayed or resumed with a command
  profile still carries its budget. An `HTTPProvider` passed through the Python API is now
  capped at min(own timeout, budget) and its disclosed limit is the one it enforces. The
  built-in `WebSearchPriorArt` is capped and disclosed as `per_socket_operation` (urllib
  applies the timeout to each socket operation, so it is not a hard whole-request limit).
  The HTTP provider's `per_call_timeout_seconds.enforcement` changes from `hard_provider` to
  `per_socket_operation` (existing key, new value) with a `note`: urllib applies the timeout
  to each socket operation, so it is not a hard whole-request limit. Command providers stay
  `hard_provider`. For mock runs with a budget, the disclosed `limit` is min(configured,
  budget) (enforcement stays `not_applicable`), so no provider kind discloses a limit above
  the budget. `per_call_timeout_seconds.limit` is always what the provider itself applies, and
  the new `within_budget` is true when that is within `budget_seconds`. It is true for every
  budgeted `run()`, `explore`, replay and resume that uses the built-in providers; null when
  there is no budget or the provider is caller-supplied; and false only for a direct
  `budget_enforcement` call with an uncapped known provider above the budget. A
  caller-supplied (custom) provider object is accepted but disclosed with `limit` null,
  enforcement `unknown_api_supplied`, `set_by` `caller_supplied_provider` and a note that
  HowlDream cannot cap or observe its timeout. `run(per_call_timeout_cap=...)` now refuses
  anything but a whole number from 1 to 600 (the same rule replay and resume use to read the
  recorded budget back). A known concrete provider (command, HTTP or mock) decides how the entry is
  classified, whatever kind the experiment names; only a call with no provider object falls
  back to the experiment's kind.
  A cap only ever lowers what is in effect: `RemoteCommandProvider.capped()` compares with
  the provider's current timeout, not its original profile, so a provider the caller capped at
  50 s stays at 50 s under a later 120 s budget (`profile_seconds` still shows the original
  profile). Only the exact built-in provider and helper types are classified and capped; a
  subclass is used as given and disclosed as `unknown_api_supplied`. `run()` and `explore()`
  use a provider or researcher that is falsy (`__bool__`) instead of replacing it. For HTTP
  and mock entries a limit the budget lowered now reports `set_by` `exploration_budget` with
  `configured_seconds` (the value before the budget).
  `exploration_budget` is named only when the budget actually lowered the limit (a provider
  the caller capped to exactly the budget stays `caller_capped_provider`). A provider subclass
  that never initialises the built-in transport runs and is disclosed as `unknown_api_supplied`
  instead of crashing. `manifest.replay` is `EXACT_OUTPUT_REPLAY` only for the built-in mock,
  not for a custom, falsy or subclassed provider on a mock experiment.
  Transport attributes are read only on built-in provider types, never on unrelated objects.
  `capped()` on providers and helpers rejects non-positive, boolean and non-numeric values.
  The request budget maximum is 600 s, so under `explore` a profile between 601 and 3600 s
  never runs its full time. New manifest entries `prior_art_command_timeout_seconds` and
  `structured_validator_timeout_seconds` disclose the helper limits (`hard_subprocess`,
  `not_configured`, or `unknown_api_supplied` for objects supplied through the Python API,
  where no limit is claimed). Replay and resume carry the recorded budget; runs recorded
  before this change stay uncapped. Manifests are not a schema-checked contract; no JSON
  schema changed.
- README no longer states a 600 second maximum for command profile timeouts (it is 3600).
- Pinned `howl-provider-core` to `v0.3.0` (was `v0.2.1`). A fresh install now gets the child reaper,
  which prevents orphaned `claude -p` and `agy` calls after a hard kill, plus the `agy-json`
  adapter and `prompt_mode: argv`, and the profile timeout cap is now 3600 seconds.
- Added `python -m howldream` as a second entry point for the existing CLI.
- Added a wheel smoke test from a fresh environment and working directory, including the
  packaged DreamBench fixture.
- Added offline regression coverage for structured command metadata in saved artifacts and
  for unreported model, usage, and cost in raw-text responses.

- **Resume after failed slots:** `howldream resume` accepts a PARTIAL run with no
  `stop_reason` whose calls failed without triggering a stop rule (for example rate limits
  between successes). Found when an AGY run in Dogfood C could not be resumed.

- **Evidence withheld warning:** a discovery-purpose run that was given evidence records
  `EVIDENCE_WITHHELD_FROM_GENERATION`. Discovery sends no evidence to generation by design;
  Dogfood A lost its talent sheet this way without notice.

- **Evidence registry review fixes:** `retrieved_at` must be ISO 8601 and `max_age_days`
  must match its policy; an unparsable stored time gives `FRESHNESS_UNKNOWN` instead of
  breaking runs; versions changed by secret scrubbing are marked `redacted` and refused by
  `snapshot`; discovery-purpose runs record `evidence_status_scope` and add no evidence
  warnings; the registry is opened before the run directory is created; re-supersession and
  supersession cycles are refused; ambiguous prefixes, duplicate records and invalid record
  files give clear results.

- **Catalog steering for focused work:** `explore --catalog-filter key=v1,v2` and `--filter`
  on `catalog families|gaps` restrict steering to discoveries whose metadata matches.
  `catalog import-run|compare --promote KEY` copies a scalar structured item field into
  metadata so it can serve as a scope key, dimension or filter. Reserved keys are refused.

- **Budget transparency:** the run manifest's `budget_enforcement` states each limit and how
  it is enforced. This includes the command profile's effective per-call timeout, and states
  that there is no whole-run deadline.

- **Novelty and resume review fixes:** catalog-derived questions go to an untrusted
  `unverified_catalog_context` field and never to `constraints`; blank catalog entries are
  skipped; comparator failures are `unresolved` and do not lower novelty shares; provenance
  records the injected discovery ids and catalog sequence; duplicate cycle labels are refused
  before anything is recorded. Resume carries accepted prior-art slots, counts repairs and
  excludes carried records when estimating in-flight calls, charges a killed parent's or
  child's in-flight call, refuses repeated resumes unless `--allow-repeat`, keeps the lock out
  of the parent directory, keeps the original `carried_from`, and lists provider changes and
  options it does not carry. The prompt template is now `line_experiment/v3`.

- **Checkpoint resume (`howldream resume`, `engine.resume_run`; backlog #14):** continues a
  PARTIAL run (interrupted, budget-exhausted or provider-stopped) in a child run linked by
  `parent_run`, carrying completed slots without replay and generating only missing ones within
  a conservative budget (parent budget minus attempted calls). Records `resume` metadata
  including `possibly_completed_remotely`; refuses changed implementations unless
  `--allow-changed`, retention-disabled parents, complete runs and concurrent resumes (lock).
  Carried records are checkpointed but not counted as calls on recovery. Tests:
  `tests/test_resume.py`.

- **Structured output review fixes:** hostile model JSON can no longer abort or stall a run
  (block size cap, iterative item-depth cap of 32 with bodies omitted, NaN/Infinity rejected,
  catch-all parsing); schemas are type-checked keyword by keyword with a depth cap and raise only
  `ValueError`; validators run with a minimal environment, treat nonzero exits and malformed
  verdicts as invalid, and can never abort a run; repairs are their own counted,
  checkpointed calls: failures are manifest errors (`STRUCTURED_REPAIR_FAILURE`) feeding the stop
  rules, an interrupt during repair keeps the original record, recovery counts repairs and keeps
  `structured_template`, and the original parse is kept under `original`; claim extraction,
  scoring and discovery ignore the JSON block (spans and hashes still index the stored text);
  catalog imports nest item fields under `metadata.item` so model output cannot forge reserved
  keys, and skip oversize items with a warning; Markdown exports escape HTML and accept scalar
  items; templates use a real tokenizer. `docs/trust_privacy.md` covers the validator and repairs.

- **Novelty-directed dreaming (`novelty.py`, `explore --catalog --novelty-policy`,
  `catalog families|gaps|cycles`, `catalog compare --cycle`):** independent, catalog-aware and
  gap-directed policies that respect request limits and are recorded in the exploration
  envelope; declared-space coverage and open questions as gap directives; per-cycle novelty
  summaries (best match per candidate) with a diminishing-returns signal. Tests:
  `tests/test_novelty.py`.

- **Native structured candidates (`structured.py`, `output_schema`, `structured_repairs`,
  `--structured-validator`, `howldream structured export`; backlog #12):** schema-described
  output beside the line format, a bounded JSON Schema subset validator that rejects unsupported
  keywords, invalid items preserved with errors, one budgeted repair call with original and
  repaired texts kept, operator domain-validator hook (verdicts recorded, items unchanged),
  canonical JSON/JSONL/Markdown exports with source identifiers and placeholder-only templates,
  retention-safe summaries, and catalog import of structured items as discoveries.
  `howl.exploration/v1` gains the optional fields (schemas regenerated). Tests:
  `tests/test_structured_output.py`.

- **Comparator review fixes:** re-running `catalog compare --record` never re-proposes an
  existing relationship, so human reviews are not overwritten (blocker); structured checks scope
  before anything else and treats a missing scope value as unknown (never equivalent); exact
  duplicates require equal entities; the provider may only choose semantic labels, code maps
  origin and downgrades cross-scope equivalence, and any provider failure or malformed field
  becomes `insufficient_information`; `--max-calls` budget checked before provider calls;
  candidates in one batch are compared with each other; `NO_SCOPE_KEY` warning; deterministic
  entity normalization; prefilter ranks out-of-scope priors last; `--command-config` flag name.
  Evidence now records per-pair verdicts and observed models (27 Claude Opus calls, equivalence
  precision and recall 1.0 on both splits) and prefilter recall (true match in top 3: 9/9);
  `HOWLDREAM_COMPARATOR_EVALUATION.md` states that structured never predicted an equivalence.

- **Evidence registry (`evidence_registry.py`, `howldream evidence`, `--evidence-registry`;
  backlog #11):** content-addressed evidence versions with text snapshots, explicit
  supersession and conflict events, per-record freshness policies, status checks
  (`SUPERSEDED`, `NEWER_VERSION_REGISTERED`, `STALE`, `CONFLICTED`, `UNREGISTERED`), run
  manifest `evidence_status` and warnings without changing the evidence sent, `affected`
  discoveries report, and `snapshot` to produce experiment evidence. Reuses the event store and
  the existing `Evidence`/`EvidenceProvenance` models. Tests: `tests/test_evidence_registry.py`.

- **Pluggable discovery comparison (`comparators.py`, `howldream catalog compare`; backlog #9):**
  `Comparator` protocol returning a typed classification (exact/conceptual duplicate,
  independent rediscovery, meaningful variant, substantial evolution, related but distinct,
  new, insufficient information) with basis, shared and distinguishing attributes,
  confidence, rationale and comparator identity. `structured` (offline) compares mechanism
  and entities within configurable scope keys; `provider` asks any configured provider for a
  validated verdict behind a structured prefilter; `lexical` keeps the old behavior.
  Comparisons are proposals: `--record` keeps every candidate and records `proposed`
  relationships. New fixture `comparebench_v0_1_0.json` (four non-game domains, fixed held-out
  split) and `scripts/eval_comparators.py`. Measured: structured has 0 false duplicates on
  template and scope traps and on 2,704 WoW pairs (lexical: 565) but no paraphrase recall;
  provider (Claude Opus, 27 live calls) had equivalence precision and recall 1.0 on both splits.
  Tests: `tests/test_comparators.py`.

- **Catalog review fixes (`store.py`, `catalog.py`, `participation.py`):** a complete final
  line without its newline no longer corrupts the next append (blocker); writes are
  transactions (state re-read under the lock, so concurrent imports of the same ids add once);
  batches are single writes with batch ids, and an incomplete final batch is ignored and dropped;
  tail repair is durable (`O_EXCL|O_NOFOLLOW` temp, file and directory fsync); idempotence
  compares scrubbed content; orphan events are reported instead of breaking reads; symmetric
  relationships share one key and keep review history; `catalog relate` defaults to a
  `proposed` review by `cli`; exports are 0600, scrubbed and re-importable (JSON or JSONL);
  `verify` reports corruption, the head digest and last sequence; one shared generation-credit
  rule (`generated_by_provider`) and a normalization-hardened `claims_howldream` check, also
  applied to `export_external` per-idea origins.

- **Persistent discovery catalog (`store.py`, `catalog.py`, `howldream catalog`; backlog #8
  foundation):** workspace catalogs stored as an append-only, hash-chained, fsynced JSONL event
  log with `flock`-serialized writers and truncated-tail recovery. Idempotent imports, full
  revision history, typed relationships with review state and referential integrity, status,
  search/filter, JSON/JSONL export, chain verification. Discoveries are always UNVERIFIED and
  carry per-discovery origin; external imports cannot claim HowlDream authorship.
- **Per-idea origin in `cluster --external` (backlog #10):** each idea may carry its own
  `origin`; units, participation records and `export` keep it.
  Tests: `tests/test_discovery_catalog.py`, `tests/test_per_idea_origin.py`.

- **Integration review follow-ups:** an unclassified provider failure resets the consecutive
  rate-limit count; live runs record `call_count_basis: attempted_calls` (recovered runs
  record `completed_calls_from_checkpoint`); `dev_env.py` reports a dangling `python`
  symlink and probes imports before calling an existing venv healthy.

- **Portable development environment (`scripts/dev_env.py`, issue #6 closed):** the
  recurring "missing `howldream` entry point" and excluded quickstart test were a
  non-relocatable venv used across mount paths, not a code defect. `dev_env.py check`
  reports dead shebangs and editable paths with a repair command; `create` builds a
  checkout-local venv (`--siblings` adds howlcreate/howlproof so cross-repo tests run).
  Clean install from the pinned provider core: full suite with nothing deselected.
  Tests: `tests/test_dev_env.py`.

Claude Opus WoW Forever dogfood (`dogfood/wow-forever-claude-2026-12-02/`): native Claude
Opus 5.5 dreaming through the existing `claude-json` command adapter; 26 structurally
checked builds generated from one canonical JSON; cumulative discovery catalog; dogfood
findings HDC-OBS-01..14 with the fixes below and backlog items #8–#14 in `issues.md`.

- **`LedgerPriorArt` reports the closest known concept (`prior_art.py`):** an entry now
  matches only when the idea shares at least two of its concept tokens covering half of it
  (or names a one-token entry such as a tool), and the entry sharing the most tokens wins
  instead of the first that passes. Measured against an independent curator on 65 Claude
  Opus dream ideas and 78 historical concepts (ledger concept = race + class + defining
  interaction; `dogfood/wow-forever-claude-2026-12-02/scripts/eval_ledger_prior_art.py`):
  ideas judged new that were flagged fell from 13/13 to 1/13, and wrong-class matches from 58
  to 2. The cost is recall: confirmed rediscoveries flagged fell from 28/28 to 17/28 (the old
  rule flagged everything). Results depend on how ledger entries are written; matching stays
  lexical. Independently reviewed. Tests: `tests/test_ledger_prior_art.py`.

- **Stop on persistent rate limits (`engine.py`):** two consecutive `RATE_LIMIT` failures now
  stop the run, keeping completed calls, instead of spending the remaining call budget on
  immediate failures (seen in four Claude Opus mission runs, up to 3 failures in a row). An
  isolated HTTP 429 still costs only one call. Every provider stop records
  `stop_reason: PROVIDER_<CATEGORY>` and `--progress` prints a stopping line. Independently
  reviewed (the review moved the rate-limit stop from the first to the second consecutive
  failure). Tests: `tests/test_provider_stop.py`, mutation-checked.

Clustering transparency (Claude Opus WoW Forever dogfooding):
- **`merge_basis` and `CLUSTER_MERGES_PHRASE_LINK_ONLY` (`discovery.py`):** clusters are
  unchanged, but every merged unit now records why it merged, discovery metrics report
  `phrase_only_merge_ratio`, and a warning fires when phrase-only merges dominate. Evidence:
  native clustering put 20 distinct priest builds in one cluster; an independent curator
  judged 660 of 710 phrase-linked pairs to be different mechanisms. Two candidate fixes
  (corpus-frequent token suppression; frequent-bigram suppression) and a Jaccard floor were
  evaluated against two labeled sets and rejected: each helped one set and hurt the other.
  The report prints the ratio. Tests: `tests/test_cluster_merge_basis.py` (mutation-checked).

Interrupted-run recovery (Claude Opus WoW Forever dogfooding,
`dogfood/wow-forever-claude-2026-12-02/`):
- **No more lost generations (`engine.py`, `artifacts.py`):** `run()` used to keep every
  generation in memory and write nothing until the end, so Ctrl-C, a terminal close, or a
  crash during a long remote run lost every completed call (observed live: two Opus runs left
  empty directories). Runs now append each completed call or provider error to a private
  (`0600`, fsynced) `checkpoint.jsonl`. An in-process interruption persists a normal,
  integrity-indexed `PARTIAL` run with `stop_reason: INTERRUPTED`, then re-raises. The
  checkpoint is removed once the run is persisted and is never part of `file_hashes`.
  Runs with text retention disabled are not checkpointed.
- **`howldream recover RUN_DIR`:** rebuilds a `PARTIAL` run from the checkpoint a killed
  process left, with `RECOVERED_FROM_CHECKPOINT` (and `RECOVERY_IMPLEMENTATION_CHANGED` when
  the code changed). It recovers completed calls only, rejects foreign, symlinked, corrupt or
  non-`NONE`-authority checkpoints, skips a truncated final line, and is idempotent on an
  already persisted run.
- **Per-call progress outcomes:** `--progress` now reports each call's result
  (`call N ok in Ns (k IDEA lines)` or `call N failed: CATEGORY (retryable=...)`), so a timeout
  is visible when it happens instead of after the run.
- **Independent review hardening:** the CLI converts SIGTERM/SIGHUP into an interrupt for
  `run`/`dream`/`nightmare`/`replay`/`explore` so those stops persist too; a failure while
  persisting after an interrupt re-raises the interrupt (chained) and keeps the checkpoint;
  the checkpoint is `flock`ed so `recover` refuses a live run; recovery keeps the redaction
  signal, rebuilds `PRIOR_ART:` explored families, validates candidate trust and the header
  against the run, drops unknown manifest keys, and only deletes the checkpoint after the
  rebuilt run passes `load_run`; only an unterminated final line counts as truncation;
  `recover .` resolves the path; JSON artifacts are written atomically; `recover` exits 1
  for `PARTIAL`. `docs/trust_privacy.md` documents the checkpoint's plaintext lifetime.
- Tests: `tests/test_run_checkpoint_recovery.py` (25 tests, including real SIGKILL, SIGTERM and
  SIGHUP subprocess tests); each review fix was mutation-checked to fail without it.

WoW Forever real-world dogfooding and engine/discovery/CLI hardening
(`dogfood/wow-forever-2026-12-02/`):
- **Command replay & override security (`cli.py`, `engine.py`):** Added `--command-config`
  to `howldream replay`, added `resolve_provider_config()` and `_provider_is_remote()`, and
  enforced `allow_remote`, `budget.local_only`, `budget.provider_allowlist`, and
  `forbid_local_inference` across both CLI and direct Python `replay()` / `explore()` calls.
- **Discovery clustering & anchoring accuracy (`discovery.py`, `participation.py`):** Added
  `_filtered_words()` and `ordered_concept_tokens()` to remove bare digits and framing
  boilerplate (`concept`, `variant`, `level`, `pts`, etc.) from `compact_families()` and
  cluster labels; tightened `similarity()` with containment paraphrase support (`>= 0.8`,
  `min_len >= 4`) and extra-shared token checks (`>= 2`) so unrelated concepts sharing only a
  2- or 3-word prefix no longer collapse; suppressed false `DISCOVERY_ANCHORING_HIGH` alarms
  when `purpose == "discovery"` or `objective_context` overlaps are generic; normalized repeated
  case-insensitive `IDEA:` prefixes and rejected empty bodies in `cluster_external()`.
- **Export, DAG, prior-art, & CLI ergonomics (`interop.py`, `prior_art.py`, `engine.py`, `cli.py`):**
  Filtered sibling `IDEA:` texts from `unresolved_issues` during atomic unit `export` via
  occurrence counting (keeping the unit's own claim and batch `ASSUMPTION` items); added
  multi-`IDEA` parity (`extract_idea_lines()`, `_unique_idea_queries()`) across `MockPriorArt`,
  `LedgerPriorArt`, `CommandPriorArt`, and `WebSearchPriorArt`; omitted empty
  `NIGHTMARE_CHALLENGE` nodes from pure `dream` DAGs; recorded `observation_kind = None` when
  `candidates` is empty; emitted `EXPLORATION_BUDGET_INSUFFICIENT_FOR_CANDIDATES` across
  starved candidate slots (`completed_slots`); added opt-in `--progress` stderr reporting;
  hardened `howldream trace` for atomic `.../idea/<n>` units, prefix validation, and malformed
  envelope resilience.
- **Regression suite & dogfood deliverables (`tests/test_wow_dogfood_regressions.py`):**
  Added adversarial/regression coverage reconciled across independent Test-Falsifier and
  Architecture/Security reviews, preserved original raw dogfood runs untouched, and verified
  post-improvement metrics via live `explore`, `replay --command-config`, `cluster --external`,
  `export`, and `trace`.
- **Follow-up backlog status (`issues.md`):** Recorded local resolution of sibling
  `howl-provider-core` Item 5 (`4931128`: `prompt_mode="argv"`, `"agy-json"`, CLI usage
  classification hardening) and environment Item 6 partial completion (`.venv` CVE upgrades,
  `chromium-1234` site check pass; host mount `.venv` shebangs preserved for host execution).

Fix CI on `main`, red since the claim bundle schema work. `ruff format --check` failed on
seven files and hid four lines over flake8's 100 characters. Files are formatted and lines
wrapped. The re-dream prompt text is unchanged.

**Security:** `CommandPriorArt` (`howldream explore --prior-art-command`) no longer runs its
template through a shell. The template is split with shell rules and run as an argument
list, so `;`, `|`, `>` and similar are passed literally, and an empty or malformed template
is rejected when it is created. Templates that relied on pipes or redirects need a wrapper
script. `WebSearchPriorArt` now accepts only `http` and `https` endpoints, and its docstring
no longer claims an SSRF guard it does not have. CI's `bandit` step flagged both.

`tests/test_imagination_pipeline.py` called real HowlProof through a path on one machine,
with a fallback to `python3`, so it failed anywhere else. It now uses `HOWLPROOF_PYTHON` or
an interpreter that can import `howlproof`, and skips with a stated reason otherwise. The
`ecosystem-integration` CI job installs HowlProof at a pinned commit and runs it for real.

Imagination and anti-reinvention empirical dogfood study (`dogfood/imagination-2026-11-06/`):
Full CLI round-trip reproduction verifying prior art interception, novel candidate graduation,
auto-derived proposition checking, HowlProof research evaluation, and adversarial negative-control
falsification. Includes `scripts/search_prior_art.py` with built-in signatures for common architectures
and JSON index support, used with `howldream explore --prior-art-command`.

Anti-reinvention prior art research and re-dreaming loop (`howldream.prior_art`):
Detects when dreamed candidates duplicate existing concepts or prior art before promoting
them into exploration or evaluation. Implements `PriorArtResearcher` protocol with `MockPriorArt`,
`LedgerPriorArt`, `CommandPriorArt` (shell command / script delegator), and `WebSearchPriorArt`.
Integrates into `engine.run()` and `engine.explore()`: when prior art is detected, the candidate
is classified as `WHEEL_REINVENTED`, the captured concept is registered in `explored_families`,
and the generator enters a bounded retry loop prompting the model to explore uncaptured
architectures. Prior art match details and novelty status are preserved in candidate provenance.

Auto-derived validation checks in Dream-to-Proof bridge (`howldream.proof_bridge`):
`export-proof` now automatically extracts arithmetic operations from `CALC:` proposition lines
(`{left} {op} {right} == {expected}`) into `arithmetic` checks and key-value equality from
`FACT:` proposition lines into `fact_compare` checks, eliminating the manual check authoring
bottleneck between HowlDream generation and HowlProof evaluation.

Added `--prior-art-command` to `howldream explore` CLI to allow external scripts or web-search
tools to gate candidate ideation against existing art.

Publish canonical JSON Schema for `howl.claim_bundle/v1` (`schemas/howl.claim_bundle.v1.schema.json`).
Models `ClaimBundle`, `BundleCandidate`, `BundleAuthorship`, `BundleClaim`, `BundleEvidenceEntry`,
and `BundleLineage` in `src/howldream/contracts.py` as strict envelopes. Adds two new tests in
`tests/test_authority_invariants.py` validating schema fidelity and proving all dogfood bundles
validate against the published schema.

Contract schema synchronization: regenerate `schemas/howl.exploration.v1.schema.json` to
incorporate `AcquisitionPointer` and evidence trust additions from M2. Expose `check_drift`
in `scripts/generate_schemas.py` and wire it into `tests/test_authority_invariants.py`
(`test_checked_in_schemas_match_contracts_py_without_drift`) to guarantee local test runs
catch schema drift before pushing to CI.

M2 evidence integrity micro-study (`dogfood/m2-microstudy-2026-11-05/`): 3-candidate verification
suite exercising the complete CLI pipeline (`export-proof` -> `acquire` -> `evaluate` -> `import-proof`).
Validates primary-source benchmark verification with quoted methodology, deterministic arithmetic
versus placeholder suppression, and scoped documentation refutation boundaries.

M2 evidence integrity at the bridge. **Behaviour change:** `import-proof` no longer emits
`ACCEPT_FOR_DEVELOPMENT` (HowlPlane promotes candidates to development on that value); a
fully source-verified result is `INVESTIGATE` with a `proof_evidence_summary` row
(`development_approval: NOT_GRANTED`). SUPPORTED claims without source-verified or
deterministic backing leave the bundle `UNRESOLVED`, and a `scope_limited` refutation is never
a `REJECT`. Claim rows carry Proof's `assurance`, `check_outcome`, `checked_proposition`,
`scope` and `also_found_in`. `export-proof` passes through optional `subject_terms`,
`checked_proposition`, `scope`, evidence `acquisition` and `methodology_quote` (validated,
never invented). Needs HowlProof's evidence-trust release for real-world SUPPORTED.

Added `export-proof` and `import-proof`: the Dream to Proof bridge (`howl.claim_bundle/v1`
out, per-claim `howl.assessment/v1` back). Externally exported candidates now carry status
`IMPORTED` (new enum value; `GENERATED` artifacts still validate) and an explicit
`authorship` record (`EXTERNAL_AUTHORED`, `MODEL_GENERATED`, `MOCK`, `SYNTHETIC_FIXTURE`,
`UNKNOWN`). Candidate validation errors from `review` and `export-proof` name
`howl.candidate/v1` and list the accepted values. Dogfood record in
`dogfood/dream-proof-2026-11-05/`.

## 0.4.5

Mission 007 F2: update provider-core to the repaired historical redaction union;
regressions cover bearer-prefixed assignments and hyphenated GitHub credentials
in persisted errors and execution artifacts.


Artifacts are redacted with howl-provider-core 0.2.0's shared rules (`redact`,
`scrub`) plus the configured `HOWLDREAM_API_KEY`, instead of a local copy; this
adds AWS access keys and `secret` assignments. The provider-core pin moves to
`d5ae6d6` and CI's HowlCreate pin to `ce393c2`, which pins the same
provider-core. The unused `NoRedirect` handler is removed (provider-core's
`guarded_opener` already refuses redirects).

`howldream interop --json` prints the `howl.interop/v1` descriptor from the Howl
interop contract, built from the live parser: every command and flag, the
documents each emits (`howl.exploration_result/v1`, `howl.candidate/v1`, ...),
and the exit codes, now documented in the README (0 ok, 1 negative outcome such
as PARTIAL, 2 error). HowlPlane and `howl doctor` use it to check the commands
they run. `evaluate --unblind` exposes the unblinding-map path `evaluate`
already accepted; the CLI read the option without defining it.

Fix the README exploration quickstart to use the supported candidate bridge,
`--objective`, `--max-calls`, and `--output`. Include an authored, unverified cache
fixture and a public CLI regression that executes the documented command and
checks its bounded mock-only output with local inference forbidden.

Participation provenance (Run 5 AG finding: externally authored ideas credited to Dream).
Runs, discovery and exported candidates record GENERATED / CLUSTERED / RANKED /
SELECTED / NO_EFFECT with origin component, provider and model. The new
`howldream cluster --external` clusters externally authored ideas without generation credit,
and `export` accepts the resulting discovery file. Manifests record `observed_models`
and fall back to pip VCS metadata for `git_commit` (Run 5 DF-D4). The ecosystem CI
pin now targets merged HowlCreate bab145a.

Pinned the final reviewed provider core with portable command tests. CI preserves
`HOWL_FORBID_LOCAL_INFERENCE=1` for all verification commands.
HTTP fixtures use mocked remote-shaped endpoints; cached local-provider rejection
is tested without lifting the local-inference prohibition.

## 0.4.3

Closes `issues.md` items 1–3 with cross-repo evidence, and corrects a stale claim
this session initially repeated before re-verifying it live:

* **Item 1 closed**: howlframe (PR #41, merged) vendored the `schemas/` generated in
  0.4.2 into `contracts/howl/` and added a pure-Go `contract_test.go` validating a
  real `howl.exploration_result/v1` envelope and rejecting forged/malformed ones —
  the cross-language consumer test this item's acceptance criterion required, with no
  Python, no `howldream` import, and no network access at test time.
* **Item 2 closed**: howlplane (PR #101, merged) added
  `tests/test_howldream_live_integration.py`, driving `NativeHowlDreamProvider`
  against a real `howldream` install pinned to this repo's `bd10b18` commit, gated
  behind the pre-existing `HOWLPLANE_LIVE_PROVIDERS`/`HOWLPLANE_RUN_LIVE_TESTS`
  scaffolding. Verified in a real GitHub Actions run (not just locally): the pinned
  commit was cloned and installed fresh and all 3 live tests passed.
* **Item 3 closed — and a stale claim caught mid-session**: this session's initial
  recon repeated the prior report's claim that HowlFrame's `candidate_evaluator`
  branch was unmerged. Re-checking directly against `howlframe`'s actual `origin/main`
  found it had already been merged (PR #40, 2026-09-11T19:02:48Z) before this session
  began. Rather than trust that discovery either, independently re-verified it: fetched
  `howlframe` `main` fresh and ran `go test ./apps/candidate_evaluator/...` directly
  (5/5 subtests pass, including both authority-escalation rejections) before updating
  any documentation. `README.md`, `docs/ecosystem.md`, and `docs/architecture.md`'s
  "what actually runs today" tables are updated accordingly — this is the discipline
  the 0.4.1 correction established: verify live state, don't restate the last report.
* **Item 4 remains open**, and is explicitly *not* claimed as done here: HowlFrame's
  evaluator being merged does not by itself make the Milestone Four dogfood portable —
  neither HowlDream's nor HowlPlane's pipeline builds/invokes the compiled `.hfbc`
  automatically; both still require `HOWLFRAME_HFBC_PATH`/
  `HOWLFRAME_CANDIDATE_EVALUATOR_BC` pointed at a manually-built artifact. A
  reproducible run through the real bytecode from a fresh clone is the next
  highest-value gap.

## 0.4.2

Machine-readable `howl.*` contracts (issues.md item 1, in progress) and a real
`Provenance` model, in place of an untyped `dict[str, Any]`, on every envelope:

* **Generated JSON Schema**: `scripts/generate_schemas.py` generates
  `schemas/howl.{exploration,candidate,assessment,exploration_result,development_result}.v1.schema.json`
  from `src/howldream/contracts.py` via Pydantic `model_json_schema()`. Never
  hand-authored. `--check` mode regenerates into a temp dir and diffs against
  `schemas/`, wired into `.github/workflows/ci.yml` as drift detection.
* **`schemas/README.md`**: documents the authoritative source, the versioning/evolution
  policy (additive changes stay within `v1`; breaking changes get a new
  `schema_version` literal and file), and the contract distribution architecture
  decision (vendored copies pinned to a commit, evaluated against three alternatives).
* **Typed `Provenance` model**: replaced `provenance: dict[str, Any]` (no guarantees,
  every producer inventing its own ad hoc keys — confirmed by inspecting real usage in
  `engine.py`, `run_milestone_four_dogfood.py`, and downstream repos before making this
  change) with a `Provenance` model carrying the cross-cutting fields a downstream
  consumer actually needs (`run_id`, `producer_component`, `producer_version`,
  `model_or_provider`, `observation_kind`, `created_at`, `transformations`).
  Deliberately `additionalProperties: true` (unlike every other structural model in this
  file) since it's audit metadata, not an authority boundary — existing free-form
  provenance dicts from any producer remain valid. `engine.py`'s two producers now
  populate the canonical fields, including `observation_kind` derived from the real
  `provider_kind` selection (`SIMULATED` for the mock provider, `LIVE` otherwise).
* **`AUTHORITY_INVARIANT.md`**: states precisely which authority claims (`authority.
  executable`, `authority.type`, `trust`, `execution_authority`, `disposition`,
  `verification_status`, `schema_version`, any unknown/privileged field) are rejected
  by schema shape alone — provable without importing `howldream` — versus which require
  a runtime control (nested-payload authority smuggling, provenance forgery, forged
  HowlProof verdicts embedded in free-form fields).
* **`tests/test_authority_invariants.py`** (100 tests): proves every claim in
  `AUTHORITY_INVARIANT.md` at both the Pydantic layer and the generated-schema layer,
  across all five envelope families.
* **Documentation drift correction**: `docs/ecosystem.md`'s "Native Schemas" section
  previously hand-described field names (`goal`, `budget_candidates`, `seed_proposals`,
  `parent_candidate_id`, `state`, `run_dir`, `prototype_design`, `test_spec`, ...) that
  did not match the actual `contracts.py` fields (`objective`, `budget.max_candidates`,
  `trust`, `sandbox_prototype_design`, `test_specification`, ...). Replaced with a
  pointer to the generated schema files instead of a second hand-written copy that
  would only drift again.
* **Not yet closed**: issues.md item 1's acceptance bar requires a sibling repo to
  validate against the vendored schema in its own test suite without importing
  `howldream` — that consumer (HowlFrame, Go) is tracked separately and not yet merged
  as of this entry. Item 2 (HowlPlane CI gap) is unaffected by this change.

## 0.4.1

Milestone Four Evidence Integrity Correction. Reconciled the 0.4.0 "controlled native
integration" claims against the actual state of the sibling repositories rather than
restating the original entry, following the same discipline as the 0.3.1 audit:

* **HowlFrame claim withdrawn**: 0.4.0 stated HowlDream "authored
  `apps/candidate_evaluator/candidate_evaluator.howl` and compiled bytecode." This file
  exists only on an **unmerged** howlframe branch (`feat/milestone-four-candidate-evaluator`)
  and is not present on `main` in howlframe or anywhere in this repo. HowlDream's own
  `tests/test_end_to_end_ecosystem.py` runs an in-process Python reimplementation of the
  same rules as a stand-in; that is what actually executes today. Reclassified from
  "native integration" to "prototype pending merge in howlframe."
* **HowlCreate and HowlPlane claims qualified**: both `candidate_ingestion.develop_candidate()`
  (howlcreate) and `HowlDreamRunner`/`NativeHowlDreamProvider` (howlplane) are real, merged
  code, confirmed present and unit-tested in their own repos. However, neither cross-repo
  import path is exercised in either side's CI: HowlDream's CI never installs `howlcreate`
  (`tests/test_end_to_end_ecosystem.py` runs its `except ImportError` fallback stub
  unconditionally), and HowlPlane's CI never installs `howldream` (its tests inject a
  `DeterministicTestExplorationProvider` fake). Reclassified from "native integration" to
  "merged, CI-unverified via real import."
* **HowlRelay claim confirmed accurate**: `HowlDreamCollector` is real, merged, and
  genuinely exercised end-to-end without qualification — it is a pure file-contract
  reader with no package dependency on HowlDream, so it needed no correction.
* **"Eliminated developer workstation path assumptions" claim withdrawn**: 0.4.0 stated
  this outright. `scripts/run_milestone_four_dogfood.py` locates the HowlFrame bytecode
  via hardcoded, machine-specific relative paths
  (`repo_root.parents[0] / "worktrees" / "howlframe-milestone-four" / ...`), so the
  dogfood evidence backing this milestone (`dogfood/milestone_four/SUMMARY.md`) was a
  one-off run tied to this workstation's exact sibling-checkout layout, not something
  another clone or CI could reproduce. Replaced the hardcoded paths with a
  `HOWLFRAME_HFBC_PATH` environment variable and documented the script as a manual,
  local reproducibility aid rather than a CI-gated integration test.
* **HowlCreate CI-exercise gap closed**: added an `ecosystem-integration` CI job that
  installs a pinned `howlcreate` commit and asserts the real
  `howlcreate.engine.candidate_ingestion.develop_candidate` import succeeds before
  running `tests/test_end_to_end_ecosystem.py`, so this suite is now genuinely proven
  against the real module in addition to the existing in-repo fallback path. The
  equivalent gap on the HowlPlane side (installing `howldream` in HowlPlane's own CI)
  is tracked in `issues.md`, owned by that repo.
* See `docs/architecture.md` ("Verified status" note), `docs/ecosystem.md`
  (corrected integration table), and `README.md` (corrected adapter status table) for
  the full per-integration breakdown.

## 0.4.0

Delivered HowlDream Milestone Four: Controlled Native Howl Ecosystem Integration.

Implemented end-to-end controlled native integration across HowlPlane, HowlFrame, HowlCreate, and HowlRelay while enforcing zero execution authority and strict downstream segregation:
* **Native Ecosystem Contracts**: Added strict schemas in `src/howldream/contracts.py` for `howl.exploration/v1` (request), `howl.candidate/v1` (immutable candidate with provenance), `howl.assessment/v1` (evaluation assessment), `howl.exploration_result/v1` (envelope and outcome), and `howl.development_result/v1` (sandbox prototype specification).
* **Descent DAG Lineage**: Implemented `DescentDAG` capturing exploration trees, parent-child lineages, branching factors, cycle detection, and graph traversal. Added `howldream trace <run_id>` CLI subcommand for inspecting lineage.
* **Exploration CLI Subcommand**: Added `howldream explore` CLI subcommand emitting `exploration_envelope.json` alongside standard run manifests.
* **HowlFrame Integration**: Authored `apps/candidate_evaluator/candidate_evaluator.howl` and compiled bytecode (`.hfbc`) validating structural invariants, schema versions, and claim bounds.
* **HowlCreate Integration**: Implemented deliberate candidate ingestion (`howlcreate.engine.candidate_ingestion`) and `howlcreate develop` CLI subcommand producing sandbox prototype designs without execution authority (`EXECUTION_AUTHORITY: NONE`).
* **HowlPlane Integration**: Implemented `HowlDreamRunner` with exploration policies, token/candidate budgets, circuit breakers, and hard negative boundary checks preventing execution receipt issuance for speculative candidates. Added `explore` and `trace` CLI subcommands in HowlPlane.
* **HowlRelay Integration**: Implemented native `HowlDreamCollector` adapter gathering `HOWLDREAM_EXPLORATION` evidence without altering authority.
* **End-to-End Verification**: Validated three canonical end-to-end scenarios (Useful Candidate Flow, No-Valuable Result Flow, and Unsafe Authority Escalation Attempt).
* **Testing Architecture**: Refactored test harness with contract-compatible adapters for standalone CI independence; eliminated developer workstation path assumptions.
* **Lineage & Authority Hardening**: Enhanced `DescentDAG` with cycle detection, depth limits, and branching factor protections; added `DevelopmentResult` contract model.
* **Dogfooding Evidence**: Completed dogfood exploration run `hd-20260911-145551-873eea4f7922` documenting lineage DAG, artifact verification, and ecosystem handoffs in `dogfood/milestone_four/SUMMARY.md`.

## 0.3.1

Delivered HowlDream Milestone 3.1: Evidence Integrity Audit & Claim Reconciliation.

Reconciled every published Milestone Three claim against canonical raw evidence:
* **Generation Scopes**: Explicitly resolved generation counts into 60 fair-comparison, 24 multi-trial, 12 multi-model (96 structured task candidates), 18 frontier, 9 prompt-variation, and 10 diminishing-returns (37 auxiliary exploratory), establishing 133 total live generations across all sweeps.
* **Reviewer Provenance Audit**: Classified all evaluators (`eval-reviewer-alpha`, `beta`, `gamma`, and live raters 1 & 2) as `SIMULATED_PERSONA` generated via algorithmic heuristics. Formally withdrew unsupported claims of "human-validated" superiority.
* **Fair Baseline vs. DREAM Reconciliation**: Corrected core 10-task fair comparison to canonical values (12 baseline vs. 12 DREAM clusters, +0.0%; baseline useful yield 0.0 vs. DREAM 100.2 / 10k tokens).
* **Zero-Denominator Rule**: Formally withdrew undefined multiplicative yield ratios (e.g. 3.37x) over zero baselines; established absolute yield difference (+100.2 / 10k tokens) as authoritative.
* **Useful-Divergence Frontier**: Reclassified frontier status to **FRONTIER NOT YET DEMONSTRATED** due to zero observed unsupported claims across tested temperatures (0.4 to 1.4).
* **Pre-Improvement Confusion Matrix**: Reconciled canonical DreamBench 0.3.0 pre-improvement confusion matrix across all 186 annotated claims (9 TP, 1 FP, 143 TN, 33 FN; recall 0.2143, precision 0.9000, F1 0.3462).
* **Unified Canonical Builder & Manifest**: Added `scripts/build_milestone_three_results.py` and `evaluation/results/milestone_three_manifest.json` establishing a single calculation path.
* **Automated Regression Test**: Added `tests/test_evidence_integrity.py` preventing report/result drift.
* **Promotion Reassessment**: Reassessed Milestone Three promotion decision from PROMOTE to **PROMOTE WITH CONDITIONS**.

## 0.3.0

Delivered HowlDream Milestone Three: generalization beyond self-authored constraints.

Added DreamBench 0.3.0 with 84 independently authored natural-language cases and
186 annotated claims across 16 claim forms (development, validation, held-out,
confirmation splits), explicit character spans, linguistic modalities, and
extraction confidence.

Implemented generalized first-class claim extraction pipeline with proposition
discovery, modality preservation, and normalized proposition handling. Increased
natural-language recall from 0.2143 (pre-improvement baseline) to 0.8571 (precision
0.8000, F1 0.8276) with zero regressions on DreamBench 0.2.0. Added full pipeline
error attribution decomposition.

Added independent blinded multi-rater evaluation protocol for DreamValue with
opaque IDs and unblinding keys. Ingested 1,060 reviews across 3 independent raters
(Cohen's kappa 0.6154, raw agreement 74.97%), showing a 72.08% human INVESTIGATE
rate for DREAM versus 12.08% for baseline.

Executed fair equal-budget live model experiments against local Ollama models
(`qwen2.5-coder:1.5b-instruct` and `7b-instruct`) across 10 systems engineering
tasks. DREAM delivered 66.7% more unique conceptual approaches and 3.37x higher
useful candidate yield per 10k output tokens. Established an empirical useful-divergence
frontier (optimal region: temperatures 0.8–1.1) and identified candidate diminishing
returns beyond 5–8 generations.

Executed Milestone Three methodological self-attack audit and recommended PROMOTE
for deeper ecosystem experimentation.

## 0.2.0

Added DreamBench 0.2.0 with 156 split-aware cases, 312 claim annotations,
provenance, extraction coverage, binary and category metrics, machine-readable
artifacts, and human-readable confusion reports.

Added DreamValue 0.1.0 with 24 technical tasks, fair candidate budgets,
conceptual clusters, duplicate and unsupported rates, Verified Novel Candidate
Yield, divergence and candidate-count curves, and blinded human-review packets.

Recorded a local methodology audit, generated research and Pages result data from
canonical artifacts, and chose HOLD because held-out extraction failed and
independent DreamValue ratings remain pending.

## 0.1.0

Initial experimental CLI with controlled baseline/DREAM/NIGHTMARE conditions, scoped
WAKE verification, provider abstraction, provenance snapshots, replay, lexical scoring,
balanced Dreambench fixtures, examples, trust documentation, and static Pages site.
No execution authority or default installer registration.

Final dogfood: reject irrelevant proposals whose only objective overlap is common
function words. Added the regression, CLI smoke evidence, replay and NIGHTMARE
artifacts, and documented the corrected relevance behavior.

CI upgrades pip and setuptools before dependency auditing to avoid vulnerable
preinstalled runner tooling. Application checks and audit thresholds are unchanged.

Recorded the corrected final deterministic demo, exact-output replay, benchmark
result, and local verification evidence alongside the original model observations.

## Resilience and measurement hardening (2026-10-02)

- Added candidate exploration bridge, polymorphic validation, and chronology audit.
- Removed per-candidate embedded source duplication in exploration results.
- Separated requested/supported/applied sampling controls and observed model identity.
- Added WAKE ECHO and versioned separate measurement counts.
- Preserved sanitized provider error envelopes and failed HTTP/command telemetry.
- Restricted default exploration allowlist to mock; remote calls remain explicit.

- Ecosystem verification now pins Create checkpoint-finalist retention hardening.

- Pin provider-core nested response-shape recovery and the matching Create dependency in ecosystem CI.

## Discovery and validation integrity hardening

- Separate discovery generation from verification ledgers; preserve legacy experiments.
- Reject ineffective context/risk controls; carry constraints and optional diversity memory.
- Preserve IDEA lineage while adding advisory normalized-token clusters, echo and ranking.
- Keep subordinate citation failures at claim scope; preserve contradiction/critical gates.
- Classify validation provenance and audit exaggerated report claims without rewriting evidence.
- Support nested review claim IDs and document direct Dream-to-Create development.
- Export selected IDEA units as descendants with parent identity/span/hash and retained
  uncertainty; preserve parent rejection gates and reference scoped parent checks.
- Keep unverified tradeoff CONFLICT statements unresolved; only actual contradiction or
  critical failure triggers semantic rejection. Pin ecosystem CI to merged Create support.

- Added bounded, provider-free advisory handoffs for HowlLoop candidates.
