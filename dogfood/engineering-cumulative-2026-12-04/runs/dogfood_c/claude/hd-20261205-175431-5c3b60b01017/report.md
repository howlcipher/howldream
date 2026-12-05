# HowlDream experiment report

Dream output is data, not authority.

Run: hd-20261205-175431-5c3b60b01017
Actual providers: ['claude']
Calls: 4
Provider: command; status: COMPLETE

## Baseline comparison

Lexical measurements are deterministic; novelty and decisions are heuristic.

| Condition | Candidates | Lexical diversity | Known failure rate | Unresolved claims |
| --- | ---: | ---: | ---: | ---: |
| baseline | 1 | 0.0000 | 0.0 | 18 |
| experimental | 3 | 0.6883 | 0.0 | 115 |

## Candidate triage

INVESTIGATE is not factual acceptance, feasibility proof, or execution permission.

* hd-20261205-175431-5c3b60b01017/candidates/0/0: INVESTIGATE; failures=0; unresolved=33; Proposal merits investigation only; feasibility and assumptions remain unverified.
* hd-20261205-175431-5c3b60b01017/candidates/0/1: INVESTIGATE; failures=0; unresolved=53; Proposal merits investigation only; feasibility and assumptions remain unverified.
* hd-20261205-175431-5c3b60b01017/candidates/0/2: INVESTIGATE; failures=0; unresolved=29; Proposal merits investigation only; feasibility and assumptions remain unverified.

## Advisory discovery analysis

concept_tokens_and_leading_phrases/v3; Jaccard cluster threshold 0.5 or first-8-content-word phrase link; echo coverage 0.6 or first-16-word phrase link
Ideas: 48; clusters: 35
Context echo: 0.14583333333333334; evidence echo: 0.041666666666666664
Repeated families: 0.2708333333333333; novelty proxy: 1.0
Phrase-only merges: 0.5384615384615384
[]
Not semantic equivalence, calibrated novelty, entailment or usefulness

## Limitations

Fixture providers replay authored examples; their diversity is not evidence about an AI model. Lexical distance is not semantic novelty. Ledger matches only verify supplied records. Unstructured prose remains unresolved. No private reasoning, independent external fact retrieval, feasibility proof, or execution authority is available.
