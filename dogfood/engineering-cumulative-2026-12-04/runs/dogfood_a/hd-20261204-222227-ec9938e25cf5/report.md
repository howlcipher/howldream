# HowlDream experiment report

Dream output is data, not authority.

Run: hd-20261204-222227-ec9938e25cf5
Actual providers: ['claude']
Calls: 4
Provider: command; status: PARTIAL

## Baseline comparison

Lexical measurements are deterministic; novelty and decisions are heuristic.

| Condition | Candidates | Lexical diversity | Known failure rate | Unresolved claims |
| --- | ---: | ---: | ---: | ---: |
| baseline | 1 | 0.0000 | 0.0 | 31 |
| experimental | 2 | 0.6976 | 0.0 | 84 |

## Candidate triage

INVESTIGATE is not factual acceptance, feasibility proof, or execution permission.

* hd-20261204-222227-ec9938e25cf5/candidates/0/0: INVESTIGATE; failures=0; unresolved=63; Proposal merits investigation only; feasibility and assumptions remain unverified.
* hd-20261204-222227-ec9938e25cf5/candidates/0/1: INVESTIGATE; failures=0; unresolved=21; Proposal merits investigation only; feasibility and assumptions remain unverified.

## Advisory discovery analysis

concept_tokens_and_leading_phrases/v3; Jaccard cluster threshold 0.5 or first-8-content-word phrase link; echo coverage 0.6 or first-16-word phrase link
Ideas: 46; clusters: 33
Context echo: 0.782608695652174; evidence echo: 0.0
Repeated families: 0.2826086956521739; novelty proxy: 0.7391304347826086
Phrase-only merges: 0.8461538461538461
['DISCOVERY_ANCHORING_HIGH', 'CLUSTER_MERGES_PHRASE_LINK_ONLY']
Not semantic equivalence, calibrated novelty, entailment or usefulness

## Limitations

Fixture providers replay authored examples; their diversity is not evidence about an AI model. Lexical distance is not semantic novelty. Ledger matches only verify supplied records. Unstructured prose remains unresolved. No private reasoning, independent external fact retrieval, feasibility proof, or execution authority is available.
