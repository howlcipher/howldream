# HowlDream discovery catalog guide

A discovery catalog is a workspace's long-term memory of ideas. It persists across runs,
sessions, providers and domains, so later dreaming can build on, differ from, or fill gaps in
what was already found. Every entry is an **unverified idea**, never a fact.

Module: `src/howldream/catalog.py` on `src/howldream/store.py`. All commands below are
`howldream catalog <action>`. The worked example is the real migrated WoW catalog at
`/run/host/run/media/system/tallgeese/dev/howldream-eng2/dogfood/engineering-cumulative-2026-12-04/catalogs/wow`.

## 1. Concepts

| Concept | Meaning |
| --- | --- |
| **Discovery** | One idea: `id`, `domain`, `title`, `mechanism`, `description`, `objective`, `entities`, `assumptions`, `constraints`, `dependencies`, `advantages`, `tradeoffs`, `open_questions`, `evidence_refs`, free `metadata`, `origin`. `trust` is always `UNVERIFIED`. |
| **Origin** | Per discovery: component, provider, requested and observed model, session, run and candidate id, import source, transformations, contributors. An imported idea may not claim HowlDream authorship. |
| **Revision** | Re-adding an id with different content adds a revision. Identical content is a no-op, so imports are idempotent. |
| **Status** | `candidate` (default), `accepted`, `retired`. Retired discoveries are kept but excluded from steering. |
| **Relationship** | `equivalent_to`, `independent_rediscovery_of`, `variant_of`, `evolves`, `combines`, `inspired_by`, `depends_on`, `conflicts_with`, `supersedes`, `explores_question_from`, `related_but_distinct`. Each has a review state: `proposed`, `confirmed` or `rejected`. Symmetric types share one key. |
| **Cycle** | A recorded comparison round: how many candidates were new, variants, rediscoveries or duplicates. Used for diminishing-returns feedback. |

## 2. Storage and integrity

`events.jsonl` is an append-only, hash-chained log. Each write is one fsynced batch taken
under an exclusive flock, so a crash leaves either the whole batch or an incomplete tail
that is ignored and dropped on the next write. Secrets are scrubbed before hashing.
`catalog verify` checks the chain without opening the catalog for writing:

```json
{"valid": true, "events": 445, "head": "2493fd99...", "last_seq": 445, "tail_needs_repair": false}
```

## 3. Everyday use

```bash
howldream catalog init cat/ --workspace my-project --description "what this is about"
howldream catalog add cat/ --file ideas.json            # JSON list, {"discoveries": [...]}, or .jsonl
howldream catalog import-run cat/ .howldream/runs/hd-... --domain my-domain   # a run's ideas
howldream catalog list cat/ --domain my-domain --query "keyword" --model claude-opus-5-5
howldream catalog show cat/ IDEA-ID                      # revisions, status, relationships
howldream catalog relate cat/ A variant_of B --rationale "same engine, different trigger"
howldream catalog status cat/ IDEA-ID accepted --reason "reviewed"
howldream catalog export cat/ --format jsonl --out cat.jsonl   # re-importable
```

`import-run` maps each idea line and, when the run asked for structured output, each valid
structured item (extra fields under `metadata.item`), with the run's provider and model as
origin.

## 4. "Is this idea already known?"

```bash
howldream catalog compare cat/ --run .howldream/runs/hd-... \
  --scope-key class --comparator structured --top-k 3 [--record] [--cycle cycle-2]
```

| Comparator | Cost | Use |
| --- | --- | --- |
| `structured` (default) | offline | Safe triage. It never merged a trap or a variant in evaluation, and it cannot find paraphrases. |
| `provider` | one model call per prefiltered pair (`--command-config`, `--max-calls`) | Paraphrase-aware. On comparebench it found every equivalence with no false duplicate. Code still owns exact duplicates, origin and scope. |
| `lexical` | offline | Legacy baseline only. It produced 565 false duplicates on WoW pairs. |

Give `--scope-key` (for example `class`, `market`, `system`) whenever ideas in different
scopes can share a mechanism: across or without a shared scope, nothing stronger than
`related_but_distinct` is proposed. `--record` adds the candidates and proposes
relationships. It never confirms them and never overwrites a human review. Evidence: see
`HOWLDREAM_COMPARATOR_EVALUATION.md`.

## 5. Steering new dreaming with the catalog

```bash
howldream catalog gaps cat/ --domain wow-forever --filter class=Warlock \
  --dimension race=Human,Dwarf,Gnome,"Night Elf"
howldream explore req.json --catalog cat/ --novelty-policy catalog-aware \
  --catalog-domain wow-forever --catalog-filter class=Warlock
howldream catalog cycles cat/
```

| Policy | Injects | When |
| --- | --- | --- |
| `independent` | nothing | You want ideas uninfluenced by earlier conclusions. Compare afterwards. |
| `catalog-aware` | up to 80 compact summaries (≤220 characters each) into `already_explored_families` | Avoid re-proposing known engines. |
| `gap-directed` | the above, plus constraint lines for the thinnest values of declared dimensions, plus up to 3 open questions as **untrusted** `unverified_catalog_context` | Push into under-explored regions. |

Catalog text never enters `constraints`. Only operator-declared dimension values do.
`--catalog-filter` keeps a focused exploration to its own history: in the WoW catalog,
`class=Warlock` selects 28 of 162 discoveries. Provenance records the policy, the injected
discovery ids, the filters and the catalog's last sequence number, so a run can be traced
to the exact catalog state it saw.

**Novelty feedback.** `catalog cycles` reports the new-idea share per recorded cycle:
- `diminishing_returns` means the share fell over consecutive cycles;
- `low_novelty` means only the latest cycle was low;
- candidates whose comparisons all failed are `unresolved` and count toward neither share.

The advice is to change method, perspective or provider, not to repeat the prompt.

## 6. Migrating existing history (worked example)

`dogfood/engineering-cumulative-2026-12-04/scripts/migrate_wow_catalog.py` imported the
curated WoW Forever history: 162 concepts across Hydrogen Mission I, Claude Phase A, Claude
published builds and the Hydrogen Mission II partial.

- Origins keep each concept's provider and model where the source recorded it. The 29
  concepts without one are marked "not recorded".
- The source file's sha256 is in every origin.
- Related links became 283 proposed `related_but_distinct` relationships for review.
- A second run reported 162 unchanged and 0 new relationships.

## 7. Limits

- A discovery's text fields are capped (`TEXT_LIMIT`), and so are lists (`LIST_LIMIT`) and
  metadata size. The event store rebuilds state from the full log, which is fine at
  thousands of events.
- There is no automatic merge. An equivalence is a proposal until confirmed.
- Domain and filter matching are exact strings. Metadata keys are whatever the importer
  wrote, so keep them consistent within a workspace.
