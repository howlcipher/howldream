# HowlDream comparator evaluation

Evidence: `evidence/comparator_offline_eval.json` (lexical, structured, prefilter recall),
`evidence/comparator_provider_eval_v2.json` (provider, per-pair rows with observed model),
`evidence/comparator_provider_eval_v1_aggregate_only.json` (superseded first run, aggregates
only). Script: `scripts/eval_comparators.py`. Fixture: `src/howldream/fixtures/comparebench_v0_1_0.json`.

## Datasets

| Dataset | Content | Labels | Split |
| --- | --- | --- | --- |
| **comparebench 0.1.0** | 31 authored items, 27 labeled pairs in software, product, engineering, education | pair labels by the author (Claude Opus) | dev = software + product; **held-out = engineering + education**, fixed before the comparator was written |
| **WoW Claude Phase A** | 105 dream/baseline ideas from the earlier mission, 2,704 within-split pairs | concept groups from an independent curator agent (same group = equivalent) | dev = Priest + Warlock; held-out = Shaman + broader classes |

Each comparebench domain contains: a base idea, a re-templated paraphrase (same origin), an
independent rediscovery (different origin model), a meaningful variant, a **template trap**
(same title template and vocabulary, different mechanism: the WoW priest failure), a
**scope trap** (same mechanism, different system/market/asset/level: the wrong-class
failure) and an unrelated control.

**Bias warning.** Claude authored the comparebench items and labels, and Claude Opus is the
provider judge. Shared framing could inflate provider scores. The held-out split, the WoW
labels from a separate curator, and the per-pair evidence are mitigations, not proof.

## Results

### comparebench

| Comparator | Split | Equivalence P / R | Label accuracy | Template traps merged | Variants preserved | Dup vs rediscovery |
| --- | --- | --- | --- | --- | --- | --- |
| lexical (baseline) | dev | 0.00 / 0.00 | 0.20 | 2/4 | 1/3 | – |
| lexical | held-out | 0.33 / 0.50 | 0.33 | 3/4 | 1/2 | 2/2 |
| structured | dev | – (0 predictions) / 0.00 | 0.47 | **0/4** | **3/3** | – |
| structured | held-out | – (0 predictions) / 0.00 | 0.50 | **0/4** | **2/2** | – |
| provider (Claude Opus, medium effort, 27 calls) | dev | **1.00 / 1.00** | 0.87 | **0/4** | **3/3** | 5/5 |
| provider | held-out | **1.00 / 1.00** | 0.92 | **0/4** | **2/2** | 4/4 |

Provider errors (v2 rows) were all between non-equivalent labels. Development: one unrelated
pair (`sw-c`/`sw-d`) was called related, and one **scope trap** (`pr-scope`) was called a
variant. Held-out: one **scope trap** (`ed-scope`) was called a variant. In each split the model
also called a scope trap a duplicate, and code downgraded it to `related_but_distinct`.
After review, code now caps *every* provider label except `new_discovery` at
`related_but_distinct` across or without a shared scope, so both scope-trap variant errors
would now also be corrected (not re-measured live).

### Deployed pipeline (structured prefilter, then provider)

The CLI path sends only the prefilter's top-k in-scope priors to the provider. The true
equivalent was ranked within the top 3 for **9/9** equivalence pairs (top 1 for 6/9), so at
the default `--top-k 3` the provider always saw it. End-to-end provider calls through
`compare_to_catalog` were not re-run; pipeline recall is the product of these measured parts.

### WoW Phase A (2,704 pairs)

| Comparator | Split | Equivalence P / R | False duplicates | Missed equivalents |
| --- | --- | --- | --- | --- |
| lexical | dev | 0.046 / 0.62 | 377 | 11 |
| lexical | held-out | 0.117 / 0.57 | 188 | 19 |
| structured (`class` scope) | dev | – / 0.00 | 0 | 29 |
| structured | held-out | – / 0.00 | 0 | 44 |

Structured **never predicted an equivalence** on WoW (0 true, 0 false). Part of lexical's
false-duplicate count is the scope rule: lexical has no scope concept, structured is scoped by
class. The provider comparator was not run on the 2,704 WoW pairs (cost).

## Threshold choice (structured)

The equivalence threshold was swept on the **development split only** (manual sweep with the
`scripts/eval_comparators.py` scoring functions; reproduce with
`python scripts/eval_comparators.py --sweep 0.2,0.45,0.55,0.7`):

| `equivalent_at` | dev label accuracy | dev variants preserved | dev trap merges | WoW dev false duplicates |
| --- | --- | --- | --- | --- |
| 0.20 | 0.53 | **0/3** | 0/4 | 9 |
| 0.45 | 0.40 | 2/3 | 0/4 | 0 |
| **0.55 (chosen)** | 0.47 | **3/3** | 0/4 | 0 |
| 0.70 | 0.47 | 3/3 | 0/4 | 0 |

The WoW column comes from the earlier ad-hoc sweep (same scoring, `class` scope); `--sweep`
reproduces the comparebench columns. Lower thresholds buy paraphrase recall only by merging real variants (they share as much
vocabulary as paraphrases). 0.55 is just above every in-scope dev pair (variant at 0.50,
equivalents at most 0.31). A held-out rediscovery scores 0.52, close to the line.

## Conclusions

- **Lexical** is unsafe for deduplication: it merges template and scope traps and destroys
  variants.
- **Structured** is a safe offline default: it never merged a trap or a variant, and refuses
  equivalence across or without a shared scope. But it **cannot find paraphrases**. It
  proposes relationships for review, not deduplication.
- **Provider** comparison found every equivalence with no false duplicates on this small
  benchmark. Code owns exact duplicates, origin and scope, and that mattered twice.
- **Not evaluated:** provider comparison on WoW pairs; other provider families (AGY was not
  exercised for comparison); large catalogs; adversarial concept text beyond unit tests.
