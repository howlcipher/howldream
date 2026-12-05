# Claude Opus WoW Forever mission (2026-12-02/03)

Independent creative discovery with native HowlDream (Claude Opus 5.5 through the
`claude-json` command adapter), deduplicated against earlier AGY Hydrogen missions, plus
dogfooding and engine improvements. Raw run artifacts are historical evidence: do not edit
them; write descendants instead.

## Start here

| File | What it is |
| --- | --- |
| `WOW_FOREVER_ACTIVE_CHARACTERS.md` | Recommendations for Howl Haze, Howl Cipher, Howl Stray |
| `WOW_FOREVER_CLAUDE_DISCOVERIES.md` | All 26 published builds, full specs (generated) |
| `WOW_FOREVER_CLAUDE_HIDDEN_GEMS.md` | The 8 strongest overlooked-interaction candidates (generated) |
| `WOW_FOREVER_BUILD_EXPLORER.html` | Offline explorer: filters, search, compare, shortlist (generated) |
| `WOW_FOREVER_BUILD_COMPARISON.md` | Searchable matrix incl. the cumulative catalog (generated) |
| `WOW_FOREVER_DREAM_FRAGMENTS.md` | Blocked, merged and convergent ideas (generated) |
| `WOW_FOREVER_CROSS_MODEL_COMPARISON.md` | Claude Opus vs AGY Hydrogen, observed vs impression |
| `HOWLDREAM_CLAUDE_DOGFOOD.md` | Application findings (HDC-OBS-01..14), post-improvement results |
| `HOWLDREAM_CLAUDE_IMPROVEMENTS.md` | Finding → commit → test → review traceability |

## Canonical data

- `wow_forever_builds.json`: the single source for every generated report
  (schema `schema/BUILD_SCHEMA.md`).
- `wow_forever_discovery_catalog.json`: cumulative catalog (H1 Mission I, H2P Mission II
  snapshot, CA Claude Phase A concept groups, C1 published builds).
- `wow_forever_dreaming_metrics.json`: measured counts only; null where not measured.

Regenerate: `python3 scripts/assemble.py . && python3 scripts/talent_check.py check
wow_forever_builds.json && python3 scripts/build_reports.py .`

## Process and evidence

| Path | Content |
| --- | --- |
| `research/` | Verified Forever 1.60.1 talent data (9 classes), sheets, research notes |
| `historical/` | Historical catalog built from Mission I and the Mission II snapshot |
| `phase_a/` | Blind native runs (requests, runs, logs incl. the lost max-effort runs) |
| `phase_b/` | Extracted units, native clustering, curator classification |
| `phase_c/` | Directed-novelty native runs with the talent sheet as evidence, allocation checks |
| `synthesis/` | Per-stream build fragments from the Opus synthesis agents |
| `post_improvement/` | Live kill-and-recover run, clustering before/after |
| `evidence/` | Repro scripts output, clustering and prior-art evaluations, structural screens |
| `operator/` | Reviewed command-provider profiles for Claude Opus |
| `scripts/` | Request generators, checkers, assembly, report generation, evaluations |

## Data licensing

`research/raw/talentsforever/` holds talentsforever.com exports (CC BY 4.0, credit
talentsforever.com). Raw gamingcy and timesaver.gg extracts were used for cross-checking but
are not committed (no known redistribution license). Committed research files record
which source, field and ranks differ, never the other sources' wording
(`scripts/sanitize_third_party_text.py`).
