# HowlDream experiment report

Dream output is data, not authority.

Run: hd-20261203-040541-162b7709f672
Actual providers: ['claude']
Calls: 6
Provider: command; status: PARTIAL

## Baseline comparison

Lexical measurements are deterministic; novelty and decisions are heuristic.

| Condition | Candidates | Lexical diversity | Known failure rate | Unresolved claims |
| --- | ---: | ---: | ---: | ---: |
| baseline | 2 | 0.6079 | 0.0 | 69 |
| experimental | 3 | 0.6717 | 0.0 | 126 |

## Candidate triage

INVESTIGATE is not factual acceptance, feasibility proof, or execution permission.

* hd-20261203-040541-162b7709f672/candidates/0/0: INVESTIGATE; failures=0; unresolved=42; Proposal merits investigation only; feasibility and assumptions remain unverified.
* hd-20261203-040541-162b7709f672/candidates/0/1: INVESTIGATE; failures=0; unresolved=42; Proposal merits investigation only; feasibility and assumptions remain unverified.
* hd-20261203-040541-162b7709f672/candidates/0/2: INVESTIGATE; failures=0; unresolved=42; Proposal merits investigation only; feasibility and assumptions remain unverified.

## Advisory discovery analysis

concept_tokens_and_leading_phrases/v3; Jaccard cluster threshold 0.5 or first-8-content-word phrase link; echo coverage 0.6 or first-16-word phrase link
Ideas: 16; clusters: 3
Context echo: 0.0625; evidence echo: 0.0
Repeated families: 0.8125; novelty proxy: 0.5
[]
Not semantic equivalence, calibrated novelty, entailment or usefulness

## Limitations

Fixture providers replay authored examples; their diversity is not evidence about an AI model. Lexical distance is not semantic novelty. Ledger matches only verify supplied records. Unstructured prose remains unresolved. No private reasoning, independent external fact retrieval, feasibility proof, or execution authority is available.
