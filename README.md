# HowlDream

Controlled divergent exploration for AI systems. Experimental, Phase 2 evaluation.

**Let AI dream. Decide what survives when it wakes.**

**Dream output is data, not authority.**

[Website](https://howlcipher.github.io/howldream/) ·
[Ecosystem](https://howlcipher.github.io/howl/ecosystem.html) ·
[CI](https://github.com/howlcipher/howldream/actions/workflows/ci.yml)

## DREAM / NIGHTMARE / WAKE

| State | What it does |
| --- | --- |
| DREAM | Generates divergent proposals beside a conventional baseline; all start UNVERIFIED |
| NIGHTMARE | Perturbs context or injects explicitly untrusted premises to stress reliability |
| WAKE | Checks supplied fact records, source IDs and arithmetic; preserves unresolved claims |

HowlDream is an experimental laboratory, not a truth oracle. HowlCreate already
performs creative search; HowlDream adds controlled conditions, failure analysis,
comparative measurements, and inspectable experiment records.

## Quick start

```bash
git clone https://github.com/howlcipher/howldream.git
cd howldream
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
python -m howldream validate examples/self_detection.yaml
howldream run examples/self_detection.yaml
howldream explore --from-candidate examples/cache_candidate.json \
  --objective "Design fault-tolerant cache" --max-calls 3 --output .howldream/runs
howldream benchmark list
howldream benchmark run dreambench --split development
howldream evaluate dreamvalue
```

If an existing `.venv` reports `howldream` or `howl_provider_core` as missing, it was
probably created under another path; run `python3 scripts/dev_env.py check` (see
[CONTRIBUTING](CONTRIBUTING.md#development-environment)).

No credentials or network inference are needed for the deterministic demo. Its
authored catalog is clearly labeled, not presented as AI discovery. Optional
Ollama and compatible HTTP providers support actual model experiments.

The exploration starts from an authored, unverified cache candidate. Its three-call
budget covers one baseline and two divergent candidates from mock output. Use a
request file or `--from-candidate` as input; `--objective` sets the candidate bridge's
goal and `--max-calls` caps provider calls, rather than counting only divergent candidates.

Both `howldream` and `python -m howldream` use the same CLI and exit codes.
If the console launcher points to a moved or missing virtual environment, run
`python -m howldream` with the interpreter where HowlDream is installed. If you moved
the environment itself, create a fresh one and reinstall HowlDream there.
The CLI prints its artifact directory. Use that path with `inspect`, `wake`,
`replay`, `report`, and `compare`. `dream` and `nightmare` save generation for
later WAKE; `run` executes the whole pipeline. `--output` selects artifact storage.

## Measured evaluation

DreamBench 0.3.0 contains 84 independently authored natural-language cases and
186 claim annotations across four explicit splits (development, validation,
held-out, confirmation). Upstream extraction improvements lifted recall on natural
language from 0.2143 (pre-improvement baseline) to **0.8571** (precision 0.8000,
F1 0.8276) across 16 claim forms while preserving 100% regression fidelity on
DreamBench 0.2.0 (52 TP, 0 FP, 234 TN, 26 FN, F1 0.8000). Pipeline error
attribution isolates remaining failures into 3 extraction misses (threshold boundary)
and 3 normalization fallbacks, with zero verifier or classifier misses.

DreamValue blinded multi-rater evaluation evaluated 480 candidates across 24
technical domains with 3 blinded simulated reviewer personas (1,060 completed reviews, mean
Cohen's kappa 0.6154, raw agreement 74.97%). The simulated evaluator study validated an
INVESTIGATE rate of **72.08%** for DREAM candidates versus **12.08%** for baseline
checklists. An evidence integrity audit confirmed these raters were algorithmic simulated
personas rather than independent human engineers.

Fair equal-budget live model experiments against local Ollama models
(`qwen2.5-coder:1.5b-instruct` and `7b-instruct`) across 10 systems engineering
tasks (60 fair comparison generations, 96 structured task candidates, 133 total generations across sweeps)
confirmed that DREAM matches baseline conceptual cluster count (12 vs 12) while
delivering an absolute useful candidate yield advantage of **+100.2 candidates per 10k output tokens**
over zero-yield baseline checklists (multiplicative ratio undefined per the zero-denominator rule).
An empirical useful-divergence frontier remains **not yet demonstrated** due to zero observed
unsupported claims across tested temperatures (0.4–1.4). The promotion decision is
**PROMOTE WITH CONDITIONS** (requiring independent blinded human review before claiming human-validated
superiority). See the [Milestone Three report](docs/milestone_three_report.md) and
[canonical manifest](evaluation/results/milestone_three_manifest.json).

A local Ollama methodology audit challenged subtle unblinding, token budget
leakage, and evaluator bias. See [dogfood findings](docs/dogfood.md) and the
[raw evidence](dogfood/).

## Controlled Ecosystem Integration (Milestone Four)

HowlDream 0.4.3 provides controlled contracts and partial integration with the Howl
engineering ecosystem. **Corrected 2026-09-11** (see [change log](change_log.md#041)):
the 0.4.0 entry overstated this milestone as fully "native" across all four systems.
Verified status per integration, cross-checked against the sibling repositories rather
than restated from memory:

| Target | What actually runs today |
| --- | --- |
| HowlPlane | Real `HowlDreamRunner`/`NativeHowlDreamProvider`, merged in howlplane. **Update 2026-09-12**: howlplane's CI now also installs a pinned `howldream` commit and runs a real-import (`live`-marked) test against it (howlplane PR #101) — verified in a real GitHub Actions run, not just locally. `howldream` remains an optional install, never a `pyproject.toml` dependency. |
| HowlCreate | Real `candidate_ingestion.develop_candidate()` merged and unit-tested in howlcreate. As of 0.4.1, HowlDream's CI (`ecosystem-integration` job) installs a pinned `howlcreate` commit and confirms the real import before running `tests/test_end_to_end_ecosystem.py`, so the real module is now genuinely exercised, not just the local `except ImportError` fallback. |
| HowlFrame | **Update 2026-09-12**: `candidate_evaluator.howl` and its Go integration test merged to howlframe `main` on 2026-09-11 (PR #40) — this session found that report stale and re-verified directly: `go test ./apps/candidate_evaluator/...` passes fresh from howlframe `main` (5/5 subtests, including both authority-escalation rejections). HowlDream's own in-process Python reimplementation remains as a fallback path, not the sole implementation. |
| HowlRelay | Real, tested, and self-contained: `HowlDreamCollector` reads exploration envelopes off disk with no package dependency on HowlDream. This one is accurately described below. |

**Update 2026-09-12** (see [the historical backlog](https://github.com/howlcipher/howldream/blob/3986a333a75979b8fb87018fbc5f2561151ecb14/issues.md) items 1–3, now closed): generated,
drift-checked JSON Schema for all five `howl.*` envelopes exists in `schemas/` (see
`schemas/README.md` for the generation/versioning/vendoring policy, and
`AUTHORITY_INVARIANT.md` for exactly which authority claims schema validation
enforces on its own vs. which require a runtime control). howlframe vendored these
schemas and added a pure-Go contract test validating a real envelope and rejecting
forged ones — no Python, no `howldream` import (howlframe PR #41). Item 4 (portable
dogfood reproduction) remains open and is now unblocked by HowlFrame's merge, but is
not itself done — see that item.

```mermaid
flowchart LR
    HP[HowlPlane\nPolicy & Budget] --> HD[HowlDream\nDREAM / NIGHTMARE / WAKE]
    HD --> HF[HowlFrame\nBytecode Evaluator]
    HF --> HC[HowlCreate\nSandbox Development]
    HC --> HP2[HowlPlane\nHALTS before execution]
    style HP2 fill:#f96,stroke:#333,stroke-width:2px
```

* **Zero Execution Authority**: Speculative candidates and exploratory envelopes carry `EXECUTION_AUTHORITY: NONE`. They cannot self-approve, emit execution receipts, or authorize changes.
* **Strict Segregation**: HowlChangeOps is downstream and isolated; speculative inputs and candidate IDs cannot be accepted as execution authority.
* **Native Schemas**: Strict versioned schemas for ecosystem interoperability:
  * `howl.exploration/v1`: Exploration requests specifying goals, budgets, and constraints.
  * `howl.candidate/v1`: Immutable candidate representations with source provenance.
  * `howl.assessment/v1`: Structured evaluation assessments with explicit rationale.
  * `howl.exploration_result/v1`: Completed exploration envelopes with descent DAG lineage.
  * `howl.development_result/v1`: Deliberate sandbox development specifications without execution authority.
* **Descent DAG Lineage**: Bounded directed acyclic graph tracing exploration ancestry, branching factors, and parent-child candidate relationships (`howldream trace`).
* **Adapters & Harnesses** (see status table above for what each side's CI actually exercises):
  * **HowlPlane**: `HowlDreamRunner` orchestrates bounded exploration, invokes HowlFrame verification, promotes viable candidates to HowlCreate, and asserts zero execution authority. Merged in howlplane; as of 2026-09-12, howlplane's own CI also exercises the real cross-repo import via a pinned, `live`-marked test.
  * **HowlFrame**: `candidate_evaluator.howl` app and compiled bytecode (`.hfbc`) for invariant verification merged to howlframe `main` 2026-09-11 (PR #40), independently re-verified 2026-09-12. HowlDream's in-process Python evaluator remains available as a fallback when the compiled evaluator isn't provisioned.
  * **HowlCreate**: `candidate_ingestion` module develops candidates into sandbox prototype designs. Merged in howlcreate; as of 0.4.1, HowlDream's CI installs a pinned `howlcreate` commit and exercises this real module rather than the local fallback stub.
  * **HowlRelay**: Native `HowlDreamCollector` gathers exploration evidence into the relay state store. Merged, tested, and self-contained (no package dependency on HowlDream).

## Dream to Proof

`howldream export-proof` / `import-proof` hand a candidate's claims to HowlProof's
`research` profile and bring per-claim results back as a `howl.assessment/v1`, without
inventing acceptance criteria or promoting unverifiable claims. Externally authored
candidates are labelled `IMPORTED`/`EXTERNAL_AUTHORED`, never `GENERATED`. A research result
is evidence, never approval: `import-proof` does not emit `ACCEPT_FOR_DEVELOPMENT`, and
declared provenance (`independent`, a URL, a digest) confers no verification. See
[docs/dream_to_proof.md](docs/dream_to_proof.md).

## What exists

Strict versioned YAML/JSON experiments, bounded trials, provider capability records,
baseline/control runs, four context perturbations, claim grammar, extensible failure
taxonomy, exact arithmetic and supplied-ledger checks, modular scorer interface,
lexical diversity/novelty, duplicate grouping, reports, replay lineage, Descent DAG
ancestry tracing, native ecosystem integration schemas (`howl.exploration/v1`,
`howl.candidate/v1`, `howl.assessment/v1`, `howl.development_result/v1`), and advisory
handoffs. No generated code execution or hidden reasoning capture.

Final dogfood strengthened relevance triage: common function words no longer make
an unrelated proposal worth investigating. Historical artifacts retain the earlier
scores; new runs record the corrected implementation hash.

## Documentation

* [Architecture and alternatives](docs/architecture.md)
* [Experiment fields and CLI reference](docs/experiments.md)
* [Providers and observable telemetry](docs/providers.md)
* [Trust, security, privacy and limitations](docs/trust_privacy.md)
* [DreamBench and DreamValue methodology](docs/benchmarks.md)
* [Annotation guidelines](docs/annotation_guidelines.md)
* [Milestone Three evaluation report](docs/milestone_three_report.md)
* [Milestone Two evaluation report](docs/milestone_two_report.md)
* [Ecosystem audit and contracts](docs/ecosystem.md)
* Canonical project planning is identified by the root `.howlproject` marker.
* [Verification evidence](docs/validation.md)
* [Dogfood studies](docs/dogfood.md)
* [Historical engineering backlog](https://github.com/howlcipher/howldream/blob/3986a333a75979b8fb87018fbc5f2561151ecb14/issues.md)

## Development

```bash
pip install -e '.[dev]'
ruff format --check src tests scripts
ruff check src tests scripts
flake8 src tests --max-line-length=100 --extend-ignore=E203,W503
mypy
pytest -q
howldream benchmark run dreambench --split development
howldream evaluate dreamvalue
python -m build
python scripts/smoke_wheel.py dist/howldream-*.whl
bandit -r src -ll
pip-audit --skip-editable
python -m playwright install chromium
python scripts/check_site.py
```

mypy, ruff, flake8 and the types-PyYAML stubs are pinned to exact versions in the `dev` extra. To raise a pin, follow
[Raising the lint tool pins](CONTRIBUTING.md#raising-the-lint-tool-pins).

The wheel smoke test installs the built distribution and its dependencies into a fresh
virtual environment and checks both CLI entry points from outside the source checkout.
It checks valid and invalid experiment inputs and exercises the packaged DreamBench
development fixture without provider inference.

Artifacts can contain sensitive source material. Storage is local plaintext,
redaction is best effort, and text retention can be disabled. Real-provider
replay repeats configuration, not guaranteed output. HowlDream is not included
in the default Howl installer. MIT licensed; experimental, not production-ready.

## Evidence-driven repair (0.4.4)

Local inference requires explicit opt-in and respects `HOWL_FORBID_LOCAL_INFERENCE=1`.
Remote command adapters use explicitly reviewed operator profiles. Exploration accepts
explicit providers and unverified source candidates; exports/reviews preserve identity
and scoped checks. Unsupported generated facts no longer become verified constraints.
See [provider policy and typed handoffs](docs/providers.md). Historical reports above
retain their original dates and do not establish current end-to-end Plane compatibility.

Verification CI sets `HOWL_FORBID_LOCAL_INFERENCE=1`. The shared provider dependency
is pinned to its final reviewed commit, including portable command-provider tests.

## Candidate exploration, validation, and measurement integrity

```bash
export HOWL_FORBID_LOCAL_INFERENCE=1
howldream validate candidate.json
howldream explore --from-candidate candidate.json \
  --objective "Attack assumptions and identify falsifiable risks" \
  --evidence evidence.json --output .howldream/runs
howldream review candidate.json --evidence evidence.json
```

The bridge preserves one canonical advisory source candidate, including Create
claims, evidence needs, constraints, uncertainty, provenance and identity. It does
not convert speculation into evidence. Generated candidates carry source IDs,
source run IDs and hashes, pointing to
`exploration_envelope.json#/provenance/source_candidates`. Default bridge budget is
three calls (one baseline, two divergent candidates), using authored mock output.
For an authorized remote CLI add `--command-config /absolute/path/profile.json
--allow-remote`; the reviewed profile is never discovered from candidate data.
`--max-calls` remains a hard ceiling. `--max-duration-seconds N` (1 to 600) sets the
per-call timeout budget for this exploration; a command profile's timeout is capped at it.
A partial exploration exits nonzero.

### Exit codes and the interop descriptor

Every command except `report` prints JSON on stdout. Exit status 0 is success;
1 is a completed run with a negative outcome (a `PARTIAL` run or exploration,
`audit-report` findings, a failed benchmark), and its JSON is still on stdout;
2 is an error or invalid input, with a JSON object carrying `error` on stderr.
`howldream interop --json` prints the `howl.interop/v1` descriptor (every
command and flag, the documents each emits, and this table) that other Howl
components and `howl doctor` check against; see the
[Howl interop contract](https://github.com/howlcipher/howl/blob/main/docs/INTEROP.md).

`validate` routes explicit canonical schema versions: experiment (integer 1),
exploration request/result, candidate (including reviewed candidates), assessment,
development result, and a nonempty strict evidence list. Unknown/ambiguous input
fails with UNKNOWN_ARTIFACT_TYPE. Validation does not invoke a provider.

Each generated row contains `sampling.temperature`, `sampling.seed`, and
`sampling.top_p`, separating requested values, supported transport controls, and
application. Raw/structured commands and mock fixtures apply neither temperature
nor seed. HTTP temperature is transmitted; Ollama seed is supported by its adapter
but local inference remains forbidden by default and the environment override is
authoritative. `applied` does not independently authenticate remote backend behavior.
Unsupported controls produce EXPERIMENT_CONTROL_NOT_APPLIED in manifest warnings.
Do not interpret baseline-vs-Dream differences as a temperature experiment when
that control was not applied. Top-p is not requested by this workflow.

WAKE verifier v2 classifies direct fact-ledger matches and conservative lexical
restatements of source text as ECHO. They receive no independent SUPPORTED credit.
Metrics version 2 separates supported_count, echo_count, contradicted_count,
uncertain_count and false_premise_rejection_count. Uncertain includes unsupported
claims whose falsity is unknown. Arithmetic/explicit conflict checks retain their
narrow support scope; free-form semantic derivation remains uncertain. Echo detection
preserves polarity and numbers but is a lexical heuristic; semantic paraphrases may
need human review. Historical v1 metrics are not directly comparable.

Command errors carry sanitized structured categories and execution telemetry,
including failures after inference. Adapters are `raw-text`, `generic-json`,
`claude-json`, `openai-json`, and `gemini-json` (see provider-core's input shapes).
No retries occur in Dream. Session/authentication/cancellation failures stop further
requests; remote timeout stays profile-specific rather than globally increased.
The default exploration allowlist is now mock only. A command profile can explicitly
choose up to 3600 seconds per call. An exploration's `max_duration_seconds` (1 to 600,
default 120) is a per-call budget, not a whole-run deadline. Without a provider override
it is the HTTP per-call timeout; it caps every command timeout at min(profile or default,
budget), and an `HTTPProvider` passed through the Python API at min(its own timeout,
budget). A cap only ever lowers what is already in effect. The manifest's
`budget_enforcement.per_call_timeout_seconds` records the limit in effect with
`budget_seconds`, `within_budget`, and `set_by` (`exploration_budget` when the budget
lowered it, with `configured_seconds` for HTTP and mock entries and `profile_seconds` for
command entries; `caller_capped_provider` when a provider the caller already capped is
lower). The budget is recorded for every provider kind. HTTP timeouts are disclosed as
`per_socket_operation` (urllib applies them to each socket operation, not to a whole
request); only command timeouts are `hard_provider`. A mock run never discloses a limit
above its budget. Only the exact built-in provider and helper types are capped; a subclass
or other caller-supplied object is accepted unchanged and disclosed as
`unknown_api_supplied`, with no limit claimed. An object that only claims to be a
built-in remote provider (a spec proxy, `weakref.proxy`, `Mock(spec=real, wraps=real)`) is
treated as remote and fails closed on `local_only`, `provider_allowlist`,
`forbid_local_inference` and `--allow-remote`; a wrapper that delegates to a built-in
without advertising its class (`Mock(wraps=real)` with no `spec`) cannot be told from a
custom provider and is trusted like one. A run made through a proxied built-in records
`provider_source: "proxied_builtin"` (its real configuration cannot be read), is not exactly
replayable, and `replay` and `resume` refuse to rebuild it without a provider override. The
same budget caps
`--prior-art-command` (per query), the built-in web-search prior art (urllib applies its
timeout per socket operation, so it is disclosed as `per_socket_operation`) and
`--structured-validator` (per item), disclosed in the manifest as
`prior_art_command_timeout_seconds` and `structured_validator_timeout_seconds`. The budget
also bounds each prior-art research call: the up to 25 queries of one call share it as
`research_deadline_seconds`, each query gets the smaller of its limit and the time left,
and queries still waiting are skipped (`hard_subprocess` for the command, which kills its
whole process group, `hard_subprocess_direct_child` where process groups are unavailable, where a descendant
holding the output pipes can still delay cleanup on Windows; the web search
checks it between queries and urllib has no DNS timeout, so it can overrun). A candidate
whose research stopped at the deadline without a match records `prior_art_research` with
`complete: false`, gets novelty status `PRIOR_ART_INCONCLUSIVE` and a
`PRIOR_ART_RESEARCH_INCOMPLETE` run warning: no match there is inconclusive, not novelty.
A failed query still reads as no match. Web-search responses are checked for a short or
oversized body and ambiguous framing, but `http.client` tolerates malformed chunk delimiters
and returns the payload, so chunked framing is verified only as far as the library does. By owner decision there is no whole-run deadline
(`whole_run_deadline` says so, conditional on the provider). Total time is bounded by
`max_calls`, retries and the per-call limits only as far as each is enforced: built-in
command calls are hard-bounded, HTTP and web-search calls are bounded per socket operation
and can overrun (DNS, repeated reads), and a caller-supplied provider's enforcement is
unknown, so total time is not guaranteed. Replay
and resume carry the recorded budget, whatever provider recorded it; runs from before the
cap existed stay uncapped. The request budget maximum is 600 seconds, so under `explore` a
profile between 601 and 3600 seconds never runs its full time. To allow a long profile,
raise the budget: `--max-duration-seconds 600`.

`howldream audit-attribution ledger.json` mechanically flags chronology conflicts;
see [the attribution guide](docs/dogfood_attribution_guide.md). It reports evidence
and does not rewrite reports or grant authority.

Ecosystem CI pins the Create repair that retains existing finalists on failed resume.
Provider-core is pinned to preserve telemetry for invalid nested CLI completion shapes as well.

## Discovery and evidence integrity

Fresh exploration requests default to discovery: the evidence ledger is retained for
WAKE and withheld from generation. Use `purpose: development` or `verification` when
selected opportunities or factual review need that context. Optional compact diversity
memory, advisory IDEA clustering/ranking, source provenance and product-report claim
audits are described in [discovery and validation](docs/discovery_validation.md).

## Participation provenance

Run and candidate provenance now records what Dream actually did. Each
`participation` record names the origin of the subject (component, provider,
model), the transforming component, and the operation. Operations are
`GENERATED`, `CLUSTERED`, `RANKED`, `REVIEWED`, `VALIDATED`, `TRANSFORMED`,
`SELECTED` and `NO_EFFECT`.

- Candidates authored by Dream's provider are `GENERATED`, with the observed model.
- Fixture or mock output is `NO_EFFECT`, so it never earns generation credit.
- Ideas written elsewhere go through `howldream cluster --external ideas.json`.
  These require an `origin.component` other than howldream, and Dream records only
  `CLUSTERED` (and `RANKED` with `--rank`).
- `howldream export <discovery.json> --candidate-id <unit>` appends `SELECTED` and
  emits a `howl.candidate/v1` that HowlWriter consumes directly
  (`howlwriter native request --from-dream`).

Run manifests also record `observed_models` from the actual executions. When no
git checkout is present, `git_commit` falls back to pip's VCS install metadata.

Provider artifacts use shared credential redaction, including bearer-prefixed
assignments and hyphenated GitHub token bodies. Synthetic persistence regressions
cover unknown provider echoes as well as configured secrets.

### Persistent discovery catalog

A catalog keeps a workspace's discoveries across sessions, models and tools. It is an
append-only, hash-chained event log (`howldream.store`), so imports are idempotent,
revisions and relationship reviews never overwrite history, and concurrent writers are
serialized with a file lock. Discoveries are always `UNVERIFIED` creative data, never
evidence, and each records its own origin (component, provider, requested and observed
model, run, candidate, import source).

```bash
howldream catalog init cat/ --workspace cache-design
howldream catalog import-run cat/ .howldream/runs/hd-... --domain software
howldream catalog add cat/ --file external_ideas.json      # per-idea origin required
howldream catalog relate cat/ B variant_of A --rationale "same idea, write path"
howldream catalog list cat/ --query prefetch --model claude-opus-5-5
howldream catalog export cat/ --format jsonl --out cat.jsonl
howldream catalog verify cat/
```

Compare new ideas with the catalog before accepting them. Results are proposals: candidates
are always kept, and `--record` stores them with `proposed` relationships for review.

```bash
howldream catalog compare cat/ --file new_ideas.json --scope-key system --record
howldream catalog compare cat/ --run .howldream/runs/hd-... --comparator provider \
  --provider-command-config reviewed_profile.json --allow-remote
```

`structured` (default, offline, deterministic) compares mechanism and entities only, never
calls ideas equivalent across a `--scope-key`, and tells same-source duplicates from
independent rediscoveries by origin. In evaluation it never proposed a false
equivalence and preserved every variant, but it also never recognized a paraphrase
(0 true and 0 false equivalences), so it is a safe default, not a deduplicator.
`provider` asks a configured model for a validated verdict (after a structured prefilter)
for semantic recall, behind a `--max-calls` budget checked before any call; code, not the
model, decides exact duplicates, origin and scope. `lexical` is the legacy whole-text
similarity. Without `--scope-key` the output warns `NO_SCOPE_KEY`. Re-running `--record`
never re-proposes an existing relationship, so human reviews are not overwritten. See
`dogfood/engineering-cumulative-2026-12-04/HOWLDREAM_COMPARATOR_EVALUATION.md`.

External ideas in `cluster --external` may also carry their own `origin`, so mixed-provider
batches keep per-idea provenance through clustering and export.

### Novelty-directed dreaming

`explore --catalog cat/ --novelty-policy POLICY` steers generation with what the workspace
already knows. `independent` injects nothing (compare afterwards, to preserve independent
reasoning); `catalog-aware` adds compact, most recent summaries of explored discoveries to
`explored_families` (bounded, never the whole portfolio); `gap-directed` also adds
constraints toward thinly covered regions of a declared space (`--dimension class=A,B,C`)
and recorded open questions. The applied policy is recorded in the exploration envelope
(`provenance.request_provenance.novelty`).

```bash
howldream catalog gaps cat/ --domain wow --dimension class=Warlock,Priest,Shaman
howldream explore req.json --catalog cat/ --novelty-policy gap-directed --catalog-domain wow \
  --dimension class=Warlock,Priest,Shaman
howldream catalog compare cat/ --run .howldream/runs/hd-... --scope-key class --cycle cycle-2
howldream catalog cycles cat/          # new-idea share per cycle, diminishing-returns advice
```

`catalog cycles` only reads a share from a cycle that judged at least 5 candidates (`min_judged`;
unresolved comparisons do not count as judged). Smaller cycles are listed in `below_floor_cycles`
(label, seq, judged) and left out of `new_share_by_cycle` and the advice; they are skipped, so
they do not break a run of larger cycles. `judged` is read from the summary or, for cycles
recorded before it existed, derived to match the denominator that cycle's `new_share` used:
`candidates - unresolved` (or `by_classification` without the unresolved label) for summaries that
record `unresolved`, and `candidates` (or all of `by_classification`) for the oldest summaries,
which computed the share over every candidate. Known limit: the derivation cannot see what a
hand-edited or foreign summary counted, so a derived count that is too small can wrongly floor a
cycle. That mostly hides advice, but it can also surface advice from an older cycle when a newer
high-share cycle is skipped (the older low share becomes the latest usable one). Non-finite
numbers anywhere in the response, including a label or seq copied into a diagnostic list, are
emitted as null (raw cycles are also flagged `non_finite_replaced`), so the output stays strict
JSON; stored data is not changed. A cycle whose `judged` cannot be derived stays eligible and is
counted in `legacy_cycles_unjudged`, whether or not it has a share (a cycle with a malformed share
is invalid instead and is not counted there, even when `judged` cannot be derived). A malformed
`judged`, a `new_share` that is not a finite number from 0 to 1, or a malformed summary is listed
in `invalid_cycles` (label, seq, reason) and ignored; a known below-floor count is still listed in
`below_floor_cycles` even when its share is malformed. `latest_cycle_skipped` is true when the
most recent recorded cycle gave no share (below floor, invalid, or eligible with no share), in
which case the advice refers to the latest cycle with a usable share, not the latest recorded one.
`advice_suppressed_reason` is set whenever cycles exist but none contributes a share, and is null
for an empty catalog or when any cycle does.

Structured item fields are stored under `metadata.item`. To use one as a scope key,
dimension or filter, promote it on import: `catalog import-run ... --promote class` or
`catalog compare --run ... --promote class`. Only scalar values are copied, and the reserved
keys (`item`, `condition`, `domain_validation`) are never overwritten.

`--catalog-filter class=Warlock` (explore) or `--filter` (`catalog families`, `catalog gaps`)
limits the catalog to discoveries whose metadata matches, so a focused exploration is steered
by its own history rather than the most recent families of the whole domain.

Novelty is feedback, not the goal: a falling share of new ideas suggests changing method,
perspective or provider, and useful refinements remain valuable.

### Structured candidates

Add `output_schema` (a bounded JSON Schema subset: `type`, `properties`, `required`,
`additionalProperties`, `items`, `enum`, numeric bounds, lengths) to an experiment or
exploration request. Dream asks for one fenced JSON array beside the usual `IDEA:` lines, so
line-based analysis is unchanged, and records each candidate's `structured` result: valid
items, invalid items with their structural errors (never dropped), and parse errors.
`structured_repairs: 1` allows one repair call within the call budget; original and repaired
texts are both kept, and values are never invented. Unsupported schema keywords are rejected
rather than ignored.

```bash
howldream run experiment.yaml --structured-validator "python3 my_rules.py"   # domain checks
howldream structured export .howldream/runs/hd-... --format md --template card.md --out ideas.md
howldream catalog import-run cat/ .howldream/runs/hd-...                      # items -> discoveries
```

The validator is an operator-supplied command (item JSON on stdin, `{"valid": bool,
"errors": [...]}` on stdout); its verdicts are recorded beside items and never change them.
Templates fill `{field}` placeholders only. Structural validity is not factual validity.

### Versioned evidence and stale grounding

An evidence registry records each version of a piece of evidence (`id@hash`, with its text
snapshot so old runs stay replayable unless redaction changed it), explicit supersession and conflicts, and a per-record
freshness policy (`none`, `until_superseded`, `max_age_days`). Newer evidence is never
assumed to be more authoritative, and conflicts are kept side by side.

```bash
howldream evidence init reg/ --workspace wow
howldream evidence register reg/ --file evidence_records.json
howldream evidence supersede reg/ talents@1a2b3c4d talents@9f8e7d6c --reason "patch 1.60.1"
howldream evidence snapshot reg/ talents --out ledger.json      # Evidence list for experiments
howldream run experiment.yaml --evidence-registry reg/          # EVIDENCE_SUPERSEDED:... warnings
howldream evidence affected reg/ cat/                           # discoveries to revisit
```

Runs only *report* the status of the evidence they are given (`manifest.evidence_status` and
warnings); they never swap or edit it, and affected discoveries are listed, not changed.
A discovery-purpose prompt sends no evidence, so its manifest records
`evidence_status_scope: supplied_not_sent_discovery_purpose` and adds no warnings.
`retrieved_at` must be ISO 8601 (no timezone means UTC), and `max_age_days` is required with,
and only with, that policy. "Latest" means most recently *registered*. Superseding a version
twice, or into a cycle, is refused. If secret scrubbing changes a record's text (for example
prose containing "password: ..."), the version is marked `redacted`: its stored text no longer
matches its hash, and `snapshot` refuses it rather than writing evidence a run could not
reproduce. A discovery's `evidence_refs[].content_hash` must be the registry's content hash
(the hex part of `id@hash`). A link without a hash is checked against the latest version.

### Interrupted runs and recovery

Long remote runs write each completed provider call to a private `checkpoint.jsonl` in the
run directory. If the process is interrupted (Ctrl-C, or SIGTERM/SIGHUP to the CLI, for
example a supervisor stop or a closed terminal), Dream still persists a `PARTIAL` run
with `stop_reason: INTERRUPTED` before exiting. If it is killed outright (SIGKILL, power
loss), rebuild the run from the checkpoint:

```bash
howldream recover .howldream/runs/hd-YYYYMMDD-HHMMSS-xxxxxxxxxxxx
```

Only completed calls are recovered; a call in flight is lost. Recovery refuses while the
run's own process is still alive, validates the checkpoint like any stored run, keeps the
redaction signal (replay stays unavailable when output was redacted), is idempotent, and
never overwrites a persisted run. Like `run`, it exits 1 because the result is `PARTIAL`.
To continue rather than just preserve, resume the PARTIAL run in a child run:

```bash
howldream resume .howldream/runs/hd-... --max-calls 4 [--command-config profile.json --allow-remote]
```

Completed slots are carried over (`carried_from`), never replayed; only missing slots are
generated. The default budget is the parent's budget minus its *attempted* calls, because a call
in flight at an interrupt may have completed (and cost money) remotely; the child reports it
as `possibly_completed_remotely` and makes no exactly-once claim. For a parent recovered after
a hard kill, the unrecorded in-flight call is also counted as spent. A carried record keeps its
original `carried_from`; a record carried twice adds `carried_via`. Resume refuses when the
implementation changed (unless `--allow-changed`, which is recorded), when retention was
disabled, when nothing is missing, while another resume of the same run is running (the lock
sits in the output root, so the parent directory is never modified), and when the parent was
already resumed into the same output root (resume that child instead, or pass
`--allow-repeat`, which subtracts the earlier children's calls from the default budget).
A provider override that changes the stored provider config is listed in `resume.changed`.
Run-time options are not stored in the parent and are not carried, as `resume.not_carried`
records: new slots get no prior-art check, structured validator or evidence-registry
freshness check, and an `explore` parent's envelope is not re-emitted. A slot interrupted
during its structured repair keeps its unrepaired first pass.

Runs with text retention disabled are not checkpointed.
`--progress` prints each call's outcome, including failure category and retryability.
A run stops at the first authentication, session-limit, cancellation or budget-exhausted
failure, or after two consecutive rate limits, and records `stop_reason: PROVIDER_<CATEGORY>`;
completed calls are kept (see [providers](docs/providers.md)).

### Improvement advisories

With HowlLoop installed in the same Python environment, run
`howldream advise-improvement candidate.json` for one evidence-linked hypothesis,
experiment, tradeoff, and regression checklist. This operation makes zero provider
calls. All output remains advisory.

### WoW Forever creative dogfooding and clustering/replay hardening

Real-world multi-cycle dogfooding
([dogfood report](dogfood/wow-forever-2026-12-02/HOWLDREAM_WOW_FOREVER_DOGFOOD.md),
[improvements matrix](dogfood/wow-forever-2026-12-02/HOWLDREAM_WOW_FOREVER_IMPROVEMENTS.md))
improved HowlDream's practical usability while keeping non-authority guarantees intact:

- `howldream replay <run_dir> --allow-remote --command-config profile.json` now replays
  stored `command`-provider runs with an explicitly reviewed operator profile (and still
  fails closed without `--allow-remote` or `--command-config`, including in the Python API).
- `howldream explore --from-candidate`, `run`, `dream`, `nightmare`, and `replay` accept
  `--progress` for live per-call progress on stderr without altering stdout/exit-2 JSON.
- `howldream trace` resolves atomic `.../idea/<n>` unit IDs, tolerates malformed/non-dict
  envelopes during multi-run lookups, and raises actionable errors on missing nodes.
- Discovery clustering and `compact_families()` preserve domain-concept token order without
  bare digits/template boilerplate, prevent single generic prefix bigrams from collapsing
  unrelated builds, ignore withheld `discovery`-mode evidence and `objective_context` echoes,
  and normalize `IDEA:` prefixes across `cluster --external`, `export`, and multi-`IDEA`
  prior-art research (`MockPriorArt`, `LedgerPriorArt`, `CommandPriorArt`, `WebSearchPriorArt`).
- Each merged discovery unit records `merge_basis` (`token_overlap`, `containment` or
  `phrase_link`); `phrase_only_merge_ratio` and the `CLUSTER_MERGES_PHRASE_LINK_ONLY`
  warning flag batches whose clusters rest only on shared opening phrases, which joins
  distinct ideas in templated output. See [discovery validation](docs/discovery_validation.md).
- `LedgerPriorArt` matches an idea to a ledger entry it mostly contains (at least two shared
  concept tokens covering half the entry, or a named one-token entry) and reports the entry
  sharing the most tokens. Matching is lexical; how entries are worded changes the result.
