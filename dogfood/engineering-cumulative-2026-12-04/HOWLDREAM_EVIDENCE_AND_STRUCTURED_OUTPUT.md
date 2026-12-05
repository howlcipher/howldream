# HowlDream evidence registry and structured output

Branch `feat/discovery-catalog`, modules `src/howldream/evidence_registry.py` and
`src/howldream/structured.py`. Both are provenance and shape tools. Neither one makes an
idea true.

## Part 1. Evidence registry

### Why

Earlier missions sent evidence inline in each request, with no record of which version a run
saw. Corrected game data (for example "Dark Pact was removed from Warlock") lived only in
prompt text. When a fact changed, nothing linked the old runs and discoveries to it.

### Model

| Field | Meaning |
| --- | --- |
| `id` | Stable name (`forever_talents_warlock`) |
| `text`, `facts` | Content. The version key is `content_hash(text, facts)`, and the reference is `id@<12 hex>`. |
| `provenance` | Where it came from (source, URL, retrieval) |
| `retrieved_at`, `applies_to_version` | When, and for which version of the subject |
| `domain`, `scope`, `limitations` | What it covers and what it does not |
| `freshness` | `none`, `until_superseded` (default), or `max_age_days` |

Events (same hash-chained store as the catalog): `evidence` (a registered version),
`supersede` (old → new, with a reason; refused if the old version is already superseded or
if it would create a cycle), `conflict` (two versions disagree). "Latest" means most
recently registered. `retrieved_at` must be ISO 8601 (no timezone means UTC). Status flags for a version are `SUPERSEDED`,
`NEWER_VERSION_REGISTERED`, `STALE` (past `max_age_days`), `CONFLICTED` and
`FRESHNESS_UNKNOWN` (a stored time that cannot be parsed). A version is `current` only with
no flags. A version whose text secret scrubbing changed is marked `redacted`, and
`snapshot` refuses it.

### Commands

```bash
howldream evidence init reg/ --workspace wow
howldream evidence register reg/ --file talents.json
howldream evidence supersede reg/ forever_talents_warlock@1a2b3c4d5e6f forever_talents_warlock@9f8e... --reason "1.60.1 patch"
howldream evidence status reg/ forever_talents_warlock
howldream evidence check reg/ experiment.json       # status of the exact versions a run would send
howldream evidence affected reg/ cat/                # discoveries citing changed evidence
howldream run experiment.json --evidence-registry reg/
```

### What a run records

With `--evidence-registry`, the manifest gains `evidence_status`: for every evidence item
*supplied*, its reference and flags (unregistered evidence is reported as such), and
`evidence_status_scope`. A discovery-purpose prompt sends no evidence
(`supplied_not_sent_discovery_purpose`, no warnings). An `omit_context` perturbation sends
only part of it to candidates. The registry is opened before the run directory is created,
so a missing registry leaves no empty run behind. Two guarantees:

1. The registry **never changes what is sent**. A stale or superseded version is still
   sent exactly as the experiment specifies, and the run says so. Silently swapping
   evidence would make runs irreproducible.
2. Each flag becomes a manifest warning `EVIDENCE_<FLAG>:<id>` (for example
   `EVIDENCE_SUPERSEDED:forever_talents_warlock`), so a later reader sees that an idea was
   dreamed on outdated facts.

`affected` closes the loop: it lists catalog discoveries whose `evidence_refs` cite a
version that is no longer current or is not registered at all, so they can be reviewed
instead of trusted. `evidence_refs[].content_hash` must be the registry content hash (the
hex after `@`). A link without a hash is checked against the latest version.

## Part 2. Structured output

### Why

Earlier missions extracted builds from free text with regular expressions. Talent
allocations, races and professions were re-parsed by hand, and the talent legality check ran
as a separate script after the run. Structured output makes the shape part of the request
and the check part of the record.

### How

Add `output_schema` (each item's JSON Schema) and optionally `structured_repairs: 1` to an
experiment or exploration request. The prompt keeps the usual `IDEA:` lines and adds one
fenced `json` array, so all line-based analysis is unchanged.

Supported schema subset: `type`, `properties`, `required`, `additionalProperties`, `items`,
`enum`, `minimum`/`maximum`, `minLength`/`maxLength`, `minItems`/`maxItems`, plus the
annotations `description` and `title`. Keyword types are checked
strictly, and schemas deeper than 20 levels are rejected.

### Parsing (never raises on model output)

| Rule | Limit |
| --- | --- |
| Exactly one fenced `json` block, with its closing fence on its own line | otherwise a parse error is recorded |
| Block size | 200,000 characters |
| Items | 50 |
| Item nesting | 32 levels (deeper items are recorded with their body omitted) |
| `NaN`, `Infinity` | rejected |

Each candidate gets `structured`: `items` (valid), `invalid` (each with its errors, never
dropped), `errors` (parse level) and `repaired`.

### Repair

With `structured_repairs: 1`, a candidate with errors gets **one** repair call. The repair:
- is a separate, counted call within `max_calls`;
- is checkpointed after the original record, so a crash keeps the original;
- goes through the same failure policy as any call.

The original items, original errors and repaired text are kept. If the budget is exhausted,
the record says `repair_skipped: CALL_BUDGET_EXHAUSTED`.

Line-based claim, score and discovery analysis sees the text with the json block blanked
(`_analysis_view`), so structured data cannot inflate claim counts.

### Domain validators

`--structured-validator "python talent_validator.py Warlock"` runs a command per valid item:
- the item JSON goes in on stdin, and `{"valid": bool, "errors": [...]}` comes back on
  stdout;
- it runs with a minimal environment, no shell and a timeout;
- a nonzero exit or a malformed verdict is recorded as invalid ("validator unavailable");
- a validator cannot abort a run or change an item.

Dogfood A used a WoW talent-legality validator built on the earlier mission's researched
talent data. It checks rows, prerequisites, ranks and the 51-point total. It is not a combat
check.

### Exports

```bash
howldream structured export .howldream/runs/hd-... --format json|jsonl|md [--template t.md] [--out f]
```

Exports contain only the valid items, each with its candidate id, provider, model and
validator verdict. The `md` template renderer substitutes `{{field}}` tokens with
HTML-escaped values and has no expression language.

## Part 3. Interaction

- `catalog import-run` turns valid structured items into discoveries (extras under
  `metadata.item`), with per-item origin.
- Evidence references on discoveries link back to registry versions, so
  `evidence affected` can find them.
- Resume does not carry the validator or the registry check. `resume.not_carried` says so.

## Tests

`tests/test_evidence_registry.py`, `tests/test_structured_output.py` (49 tests, including
hostile output: 50k-deep nesting, NaN, multiple blocks, unterminated fences and validator
failures), and `tests/test_budget_enforcement.py`. Review history: the independent
structured-output review found 2 blockers and 7 should-fix items, all fixed with
mutation-checked regression tests and re-verified. The evidence registry commit (`fb417b3`)
was reviewed independently late in the mission: no blocker, the invariant holds, 5
should-fix items (malformed times, redaction versus hash, supplied versus sent, orphan run
directory, supersession consistency) and several nits, all fixed with mutation-checked tests.
