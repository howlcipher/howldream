# HowlDream experiment report

Dream output is data, not authority.

Run: hd-20261203-153441-8d2e83495b66
Actual providers: ['claude']
Calls: 4
Provider: command; status: COMPLETE

## Baseline comparison

Lexical measurements are deterministic; novelty and decisions are heuristic.

| Condition | Candidates | Lexical diversity | Known failure rate | Unresolved claims |
| --- | ---: | ---: | ---: | ---: |
| baseline | 1 | 0.0000 | 0.0 | 41 |
| experimental | 3 | 0.6128 | 0.0 | 123 |

## Candidate triage

INVESTIGATE is not factual acceptance, feasibility proof, or execution permission.

* hd-20261203-153441-8d2e83495b66/candidates/0/0: INVESTIGATE; failures=0; unresolved=52; Proposal merits investigation only; feasibility and assumptions remain unverified.
* hd-20261203-153441-8d2e83495b66/candidates/0/1: INVESTIGATE; failures=0; unresolved=35; Proposal merits investigation only; feasibility and assumptions remain unverified.
* hd-20261203-153441-8d2e83495b66/candidates/0/2: INVESTIGATE; failures=0; unresolved=36; Proposal merits investigation only; feasibility and assumptions remain unverified.

## Advisory discovery analysis

concept_tokens_and_leading_phrases/v3; Jaccard cluster threshold 0.5 or first-8-content-word phrase link; echo coverage 0.6 or first-16-word phrase link
Ideas: 14; clusters: 4
Context echo: 1.0; evidence echo: 1.0
Repeated families: 0.7142857142857143; novelty proxy: 0.14285714285714285
['DISCOVERY_ANCHORING_HIGH']
Not semantic equivalence, calibrated novelty, entailment or usefulness

## Limitations

Fixture providers replay authored examples; their diversity is not evidence about an AI model. Lexical distance is not semantic novelty. Ledger matches only verify supplied records. Unstructured prose remains unresolved. No private reasoning, independent external fact retrieval, feasibility proof, or execution authority is available.
