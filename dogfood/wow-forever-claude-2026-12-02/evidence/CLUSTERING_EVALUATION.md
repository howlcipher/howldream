# Clustering evaluation (HDC-OBS-07)

Pairwise precision/recall of HowlDream discovery clustering against two independent label sets.
Scripts: `scripts/eval_clustering.py`, `scripts/clustering_eval/` (prototypes are reimplementations
of `similarity()` for experimentation; their "current" row matches the shipped rule set).

Label sets:
- **mission1**: 19 Mission I IDEA units mapped by the historical curator to 8 concepts
  (`historical/historical_catalog.json` `merged_sources`), labeled before any change was designed.
- **claude**: 105 Claude Phase A units in 59 mechanical concept groups
  (`phase_b/phase_b_classification.json`), labeled by an independent curator agent that was not
  told about any clustering change. Groups never span runs, so this set tests within-run merging.

| Variant | mission1 P / R / F1 | claude P / R / F1 |
| --- | --- | --- |
| Shipped rule (v3) | 0.611 / 0.611 / 0.611 (engine path: 0.70 / 0.78 / 0.74) | 0.058 / 0.384 / 0.100 |
| A: drop corpus-frequent tokens (df >= 0.5) | 0.667 / 0.222 / 0.333 | 0.087 / 0.466 / 0.147 |
| A: drop corpus-frequent tokens (df >= 0.25) | 1.000 / 0.056 / 0.105 | 0.193 / 0.589 / 0.291 |
| B: drop batch-frequent leading bigrams (>= 0.5) | 0.800 / 0.444 / 0.571 | 0.058 / 0.384 / 0.100 |
| C: phrase link needs Jaccard >= 0.25 | 1.000 / 0.333 / 0.500 | 0.238 / 0.342 / 0.281 |
| C: phrase link needs Jaccard >= 0.30 | 1.000 / 0.056 / 0.105 | 0.564 / 0.301 / 0.393 |

Diagnosis (`diag.py`, claude set): every merge came from the leading-phrase link (660 false, 50 true
pairs); token Jaccard and containment never reached the threshold. Units average ~103 content
tokens and open with a structured header (name, race, class, talents).

Decision: no threshold or filter improves both sets, so changing the clustering rule would overfit
one dataset. Shipped instead: `merge_basis` per unit, `phrase_only_merge_ratio`, and the
`CLUSTER_MERGES_PHRASE_LINK_ONLY` warning (fires on this mission's batch and on 5 of 9 Mission I
runs, including cycles 1C/1D where Mission I recorded mega-clusters). Mechanical dedup needs a
pluggable semantic or fingerprint comparator (backlog).
