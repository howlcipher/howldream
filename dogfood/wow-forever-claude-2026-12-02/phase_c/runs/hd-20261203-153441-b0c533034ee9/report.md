# HowlDream experiment report

Dream output is data, not authority.

Run: hd-20261203-153441-b0c533034ee9
Actual providers: ['claude']
Calls: 4
Provider: command; status: COMPLETE

## Baseline comparison

Lexical measurements are deterministic; novelty and decisions are heuristic.

| Condition | Candidates | Lexical diversity | Known failure rate | Unresolved claims |
| --- | ---: | ---: | ---: | ---: |
| baseline | 1 | 0.0000 | 0.0 | 43 |
| experimental | 3 | 0.5796 | 0.0 | 125 |

## Candidate triage

INVESTIGATE is not factual acceptance, feasibility proof, or execution permission.

* hd-20261203-153441-b0c533034ee9/candidates/0/0: INVESTIGATE; failures=0; unresolved=38; Proposal merits investigation only; feasibility and assumptions remain unverified.
* hd-20261203-153441-b0c533034ee9/candidates/0/1: INVESTIGATE; failures=0; unresolved=45; Proposal merits investigation only; feasibility and assumptions remain unverified.
* hd-20261203-153441-b0c533034ee9/candidates/0/2: INVESTIGATE; failures=0; unresolved=42; Proposal merits investigation only; feasibility and assumptions remain unverified.

## Advisory discovery analysis

concept_tokens_and_leading_phrases/v3; Jaccard cluster threshold 0.5 or first-8-content-word phrase link; echo coverage 0.6 or first-16-word phrase link
Ideas: 12; clusters: 1
Context echo: 1.0; evidence echo: 1.0
Repeated families: 0.9166666666666666; novelty proxy: 0.0
['DISCOVERY_ANCHORING_HIGH']
Not semantic equivalence, calibrated novelty, entailment or usefulness

## Limitations

Fixture providers replay authored examples; their diversity is not evidence about an AI model. Lexical distance is not semantic novelty. Ledger matches only verify supplied records. Unstructured prose remains unresolved. No private reasoning, independent external fact retrieval, feasibility proof, or execution authority is available.
