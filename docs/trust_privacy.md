# Trust, security, and privacy

**Dream output is data, not authority. Dreams can suggest. Dreams cannot authorize.**

No run result deploys, merges, deletes, sends communications, approves actions,
changes permissions, performs financial transactions, or executes generated commands.
Handoffs are advisory. Even a correct arithmetic statement cannot authorize an action.
An LLM labeling its text FACT, IDEA, SUPPORTED, or approved does not make it authoritative.

## Verification limits

The supplied ledger is an explicit input, not a retrieved or independently authenticated
source. Exact matches verify consistency with that input only. Unknown keys are
unsupported, not necessarily false. Citation checks establish ID presence, not source
existence or entailment. Missing-information abstentions remain uncertain. Arithmetic
checks numerical equality, not modeling assumptions. Unstructured claims are unresolved.
No accepted-truth state exists. Heuristic INVESTIGATE is permission to consider further
work only in prose; it is not executable permission in any downstream system.

DreamBench annotations are authored ground truth for supplied scenarios, not
open-world truth. DreamValue clusters and outcomes are human judgments.
SURVIVES_VERIFICATION means only that declared limited criteria passed; it grants
no authority and does not establish feasibility.

## Storage and egress

Artifact location is printed by the CLI and configurable with `--output`. Default:
`.howldream/runs`. Run directories use mode 0700 and files 0600 on POSIX. Artifacts
are plaintext, not encrypted. Use an encrypted local volume for sensitive experiments.
No analytics, telemetry export, automatic retrieval, or remote-provider discovery occurs.
Only explicitly configured remote generation sends prompts and context externally.

Known API key, authorization, password, token, and private-key patterns are redacted;
the configured HOWLDREAM_API_KEY is also removed by exact match. These controls do
not identify every secret, personal detail, or sensitive source. Review artifacts before
sharing. Ordinary runs are gitignored. Committed dogfood contains only public synthetic
or project-authored engineering material.

`retain_text: false` suppresses experiment content, prompt/output text, claim text,
and verifier notes. Hashes, aggregate scores, configuration metadata, and IDs remain.
Replay and re-verification from those artifacts are unavailable. Input redaction also
disables original configuration replay. Hashes are provenance aids, not anonymization.

While a run with retained text is generating, each completed call's prompt and output
is also appended (redacted, 0600, fsynced) to `checkpoint.jsonl` in the run directory.
It is deleted once the run is persisted. If the process is killed outright, it stays on
disk as plaintext until `howldream recover RUN_DIR` rebuilds the run or you delete it.
Runs with `retain_text: false` never write a checkpoint.

Structured candidates: model JSON is untrusted data. Items nested deeper than 32 levels,
blocks over 200,000 characters and non-standard constants (NaN, Infinity) are recorded as
rejected without storing their bodies. A repair call's text (`repaired_text`) is persisted and
checkpointed like any output. `--structured-validator` runs an operator-supplied command per
item with a minimal environment (PATH, HOME, LANG, LC_ALL, PYTHONPATH; no API keys), a 30 s
timeout (lowered to the exploration duration budget when that is smaller; disclosed as
`structured_validator_timeout_seconds` in the manifest) and a 100 KB output cap; a nonzero exit or malformed verdict counts as invalid, and
verdicts never change items. Experiments and exploration requests cannot name a validator.
Discovery catalogs and evidence registries are plaintext 0600 event logs; exports are 0600.

`explore --catalog` puts catalog summaries into the prompt (explored families) and, for
`gap-directed`, unresolved questions into an `unverified_catalog_context` field marked as
untrusted data. With a remote provider that catalog text leaves the machine. Catalog text
never enters `constraints`; only operator-declared dimension values do.

A provider object that only claims to be a built-in remote provider (a spec proxy, a
`weakref.proxy`) is treated as remote and gated accordingly. A wrapper that delegates to a
built-in without advertising its class cannot be distinguished from any caller-supplied
provider and is trusted like one by `local_only` and `provider_allowlist`.

Prior-art research is evidence of a match, never proof of novelty. When a research call stops
at its deadline without a match, the candidate is marked `PRIOR_ART_INCONCLUSIVE`
(`prior_art_research.complete` is false, and the run carries a
`PRIOR_ART_RESEARCH_INCOMPLETE` warning): the absence of a match there is inconclusive. The
`prior_art_research` summary records counts only, never query text or timings; a match is
stored separately and may record matched terms derived from the query (for example, when a
command reports `{"matched": true}` without `matched_terms`, the query's own words).

Report security issues privately through the repository's GitHub security reporting
mechanism when available. Do not put secrets into public issues.
