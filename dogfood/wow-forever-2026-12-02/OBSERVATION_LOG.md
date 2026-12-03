# HowlDream Dogfooding Live Observation Log (WoW Forever Mission)

Started: 2026-12-02T16:10 EST
Baseline commit: `d055a28` (`howldream 0.4.5`)
Model / Orchestrator: AGY (`gemini-4-hydrogen-*`, xhigh/high)

## Pre-Flight & Environment Observations

- **[OBS-01] Stale `.venv` editable mount path & broken entrypoint shebang**:
  - Host mount path inside sandbox is `/run/host/run/media/system/tallgeese/dev/howldream`, whereas `.venv/bin/howldream` shebang and `__editable__.*.pth` files point to `/run/media/howlcipher/tallgeese/dev/...`.
  - Direct invocation `.venv/bin/howldream --version` fails with `bad interpreter: No such file or directory`.
  - `tests/test_quickstart.py::test_readme_quickstart_exploration_is_offline_and_bounded` fails with `FileNotFoundError: .../.venv/bin/howldream` even when pytest runs via `PYTHONPATH=... .venv/bin/python -m pytest`.
  - `howlplane doctor --creative --json` reports `cli.howldream: FAIL (Not on PATH)` because `~/.local/bin/howldream` symlinks to the broken `.venv/bin/howldream`.
- **[OBS-02] No native `agy` CLI adapter or argument-mode prompt delivery in HowlDream / `howl-provider-core`**:
  - `agy --output-format json -p <prompt>` expects prompt via `-p=<prompt>` (or NDJSON via `--input-format stream-json`) and outputs `{"conversation_id": ..., "status": "SUCCESS", "response": "...", "duration_seconds": ..., "usage": {...}}`.
  - HowlDream's `CommandConfig` / `CommandProvider` (`howl-provider-core`) ONLY passes prompts via `stdin` and ONLY supports `raw-text`, `generic-json` (`text`), `claude-json` (`result`), `openai-json` (`choices`), `gemini-json` (`candidates`).
  - Will reproduce direct failure with `--command-config` pointing to `agy` before testing via reviewed Python command bridge.
- **[OBS-03] Stale Playwright headless shell & vulnerable `.venv` dependencies**:
  - `scripts/check_site.py` failed looking for `chromium_headless_shell-1234` while `~/.cache/ms-playwright/` has `1223`, `1243`, `1255`.
  - `pip-audit --skip-editable` exited 1 with 19 CVEs in 4 older packages (`certifi`, `filelock`, `msgpack`, `urllib3`).
- **[OBS-04] Local Ollama server offline & `HOWL_FORBID_LOCAL_INFERENCE=1` respected**:
  - `ollama` client 0.32.15 present with `qwen2.5:7b-instruct`, `qwen2.5-coder:7b-instruct`, `qwen2.5-coder:1.5b-instruct` manifests, but daemon not running. Local inference remains forbidden by default policy.

## Cycle 1A Observations (`hd-20261202-211200-11ddf7fb71dc` repro & `hd-20261202-211220-17b3b5f9ccf2` live Rogue run)

- **[OBS-05] Misleading `TIMEOUT` failure classification in `howl-provider-core`**:
  - Direct `agy` invocation (`hd-20261202-211200-11ddf7fb71dc`, `exit_code: 2`, `elapsed_seconds: 0.195s`) failed because `agy -p` needed an attached prompt, printing `agy --help` usage text which contains `--print-timeout`.
  - `howl_provider_core.classify_failure()` matched substring `"timeout"` in the usage text and classified an immediate CLI usage error as `category: "TIMEOUT"`, `recovery: "RETRYABLE"`, `sanitized_message: "command timed out"`.
- **[OBS-06] Empty-candidate `explore` run records `observation_kind: EXTERNALLY_OBSERVED` & silent `max_calls` mismatch**:
  - `hd-20261202-211200-11ddf7fb71dc` had 0 successful candidates, yet `exploration_envelope.json` recorded `"observation_kind": "EXTERNALLY_OBSERVED"`.
  - Setting `max_candidates: 1, max_calls: 1` consumes the single call on the baseline (`base_count = max(1, min(3, max_candidates // 2))`) and exhausts budget before running any experimental candidate.
- **[OBS-07] `compact_families()` emits numeric/stopword garbage for `diversity_memory`**:
  - Observed live prompt in `ps` during `hd-20261202-211220-17b3b5f9ccf2`: `already_explored_families` contained `"1h, 51, 60, anti, at, attrition, avoidance, blacksmithing"`, `"51, 60, ambush, application, at, backline, backstab, blind"`, etc.
  - Cause: `sorted(concept_tokens(text))[:8]` sorts ASCII digits (`10, 5, 51, 60`) and non-stopword short tokens (`at`) ahead of meaningful conceptual nouns. As a result, `Dwarf Rogue Shinobi Poison-Saboteur` repeated across Candidates 0, 1, and 2 despite `diversity_memory: true`.
- **[OBS-08] False `DISCOVERY_ANCHORING_HIGH` (`evidence_echo_ratio: 1.0`) even when evidence was withheld**:
  - `hd-20261202-211220-17b3b5f9ccf2` ran with `purpose: "discovery"` (`evidence: []` in prompts), yet `discovery.json` marked 15/15 ideas `evidence_family_echo: true`, `evidence_echo_ratio: 1.0`, and triggered `DISCOVERY_ANCHORING_HIGH`.
  - Cause: `leading_phrases(text, 16)` matched shared domain bigrams like `("dwarf", "rogue")` or `("51", "talent")` against the withheld `evidence_refs` text, and `analyze_discovery()` computes `evidence_echo_ratio` unconditionally without distinguishing `purpose: discovery` or ignoring short topic-opening bigrams.
- **[OBS-09] Over-aggressive leading-phrase clustering collapses distinct builds while splitting duplicates**:
  - `cluster-1` collapsed 5 distinct builds (`Parry-Riposte`, `Shinobi Poison-Saboteur`, `Subterranean Scavenger`, `Ironclad Riposte Bodyguard`, plus duplicate `Shinobi`) solely because each started with `Dwarf Rogue` (`("dwarf", "rogue")` bigram in first 8 tokens -> forced similarity 0.5).
  - Meanwhile `0/2/idea/1` (`Dwarf Shinobi Poison-Saboteur` without `Rogue`) was placed in `cluster-4`, splitting an actual duplicate from its cluster while grouping `Dwarf Ironbreaker` and `Gnome Clockwork` with it via `("level", "60")` / `("51", "talent")`.
- **[OBS-10] `CommandPriorArt` checks only the first `IDEA:` line; `scoring.py` checks only whole responses**:
  - Multi-idea responses (`0/0`, `0/1`, `0/2`, 5 ideas each) only had line 1 passed to `prior_art_researcher.research()`, and `score_group()` never checks intra-run duplication at the `IDEA` unit level.
- **[OBS-11] Zero streaming progress or incremental persistence during multi-minute runs**:
  - `hd-20261202-211220-17b3b5f9ccf2` took ~10 minutes sequentially (`~609s`, 4 `xhigh` calls) with blank stdout/stderr and empty run dir until completion.
- **[OBS-12] `DescentDAG` unconditionally adds `NIGHTMARE_CHALLENGE` nodes even in `mode: dream`**:
  - `hd-20261202-211220-17b3b5f9ccf2` ran `requested_mode: "dream"` with `perturbations: []`, yet `exploration_envelope.json` inserted `NIGHTMARE_CHALLENGE` nodes for every candidate (`details: {"perturbations": []}`).
- **[OBS-13] Pure `discovery` withholding domain deltas invites Vanilla-era pretraining drift**:
  - With `evidence_refs` withheld, Hydrogen occasionally drifted back to Classic racials/talents (e.g. "Dwarf gun bonus", "Night Elf Nature Resistance", "Mace Specialization stuns") unless domain deltas are reinforced via `constraints`/`objective` or `purpose: development`.
- **[OBS-14] Single-IDEA export leaks sibling `IDEA` texts into `unresolved_issues`**:
  - `howldream export ... --candidate-id .../candidates/0/0/idea/2` copied `parent.unresolved_issues` verbatim, which includes ALL 5 sibling `IDEA` texts from the parent multi-idea candidate alongside batch `ASSUMPTION` lines (`c1a_exported_unit.json` lines 53–57).
- **[OBS-15] Excessive thinking-token cost under `agy --effort xhigh`**:
  - 4 `xhigh` calls in Cycle 1A spent 17,868–26,857 `thinking_tokens` per call (~10 minutes total wall time, ~18% 5-hour / ~5% weekly `agy` quota). Switched Cycle 1B/1C/1D operator profile to `gemini-4-hydrogen-high`.

## Cycle 1B–1D Observations (`hd-20261202-212359-a4e1a613de05`, `hd-20261202-212544-274ef1f6c0a0`, `hd-20261202-212803-d64edae40c8e`, `hd-20261202-213002-569082e53a71`)

- **[OBS-16] `howldream replay` cannot replay any `command`-provider run (even with `--allow-remote`)**:
  - `hd-20261202-212803-d64edae40c8e` (`dream` command) records `replay_available: true`.
  - Running `howldream replay ... --allow-remote` fails with exit 2: `{"error": "command requires explicit operator --command-config; not artifact config"}`.
  - Cause: `cli.py` defines `--command-config` only on `run`, `dream`, `nightmare`, and `explore` (not `replay`), and `engine.replay()` calls `run(experiment, root, parent=path.name)` without passing `provider_override`.
- **[OBS-17] Cycle 1B (`hd-20261202-212359-a4e1a613de05`) & Cycle 1C (`hd-20261202-212544-274ef1f6c0a0`) repeat clustering collapse and `diversity_memory` failure**:
  - In Cycle 1B, all 6 Gnome Mage ideas collapsed into `cluster-1` (`("gnome", "mage")` phrase link) and all 4 Human Warlock ideas into `cluster-2` (`("human", "warlock")`), inflating `repeated_family_ratio` to `0.8` and causing Candidate 1 to repeat `Coldflame Shatter-Saber` and `Spirit-Battery` verbatim conceptually despite `diversity_memory: true`.
  - In Cycle 1C, 10 ideas collapsed into 5 clusters (`repeated_family_ratio: 0.5`), `evidence_echo_ratio` hit `0.9` (`DISCOVERY_ANCHORING_HIGH` false positive despite `purpose: discovery`), and `Candidate 1` repeated 4 of 5 class/race archetypes from `Candidate 0`.
  - `wake` (`hd-20261202-213002-569082e53a71`) and `compare` functioned cleanly on `hd-20261202-212803-d64edae40c8e` (`GENERATED` -> `COMPLETE`, integrity hashes valid).
- **[OBS-18] Per-aspect `IDEA:` formatting collapses Cycle 1D into `("concept", "1..3")` super-clusters**:
  - In `hd-20261202-212803-d64edae40c8e` / `213002`, Hydrogen emitted multiple `IDEA: Concept 1 ...`, `IDEA: Concept 2 ...`, `IDEA: Concept 3 ...` lines per concept (33 units across 2 candidates), and `leading_phrases(a, 8)` grouped unrelated classes (`Night Elf Priest` / `Night Elf Druid` / `Dwarf Warrior` / `Gnome Rogue`) strictly by `("concept", "1")`, `("concept", "2")`, `("concept", "3")` (`cluster_count: 3`, `repeated_family_ratio: 0.909`).
- **[OBS-19] Pre-wake `dream` run records `claims: 0`, `failure_rate: null` until `wake`**:
  - Expected by two-phase design, though `metrics.json` reports `"failure_rate": null` rather than `0.0` before `wake`.
- **[OBS-20] `cluster --external` doubles existing `IDEA:` prefix to `"IDEA: IDEA: ..."`**:
  - Verified in `dogfood/wow-forever-2026-12-02/external/clustered_ideas.json` (`hdx-85446a380698`): supplying external `IDEA: ...` lines to `cluster_external()` prepended another `"IDEA: "`, creating `"IDEA: IDEA: ..."` inside `discovery.json` and exported `howl.candidate/v1` (`c6_selected_mage_decoy_unit.json`).
- **[OBS-21] `cluster --external` collapses 8 unrelated classes via `("level", "60")` and fires false `DISCOVERY_ANCHORING_HIGH`**:
  - In `hdx-85446a380698`, `cluster-1` collapsed 8 completely distinct characters (`Dwarf Warrior`, `Dwarf Shaman`, `Gnome Warrior`, `Human Paladin`, `Night Elf Druid`, `Gnome Priest`) solely on the `("level", "60")` opening bigram.
  - Despite `evidence_echo_ratio: 0.0` (no evidence provided) and `context_token_overlap: 0.025`, `leading_phrases` matched `"Level 60"` in the objective against `"Level 60"` in 15/24 ideas (`context_echo_ratio: 0.625`), triggering `DISCOVERY_ANCHORING_HIGH`.
- **[OBS-22] `explore --from-candidate` rejects pairing with a request file (`bool(args.target) == bool(args.from_candidate)`)**:
  - Operators expanding a candidate via CLI can override `--objective`, `--evidence`, `--max-calls`, and `--command-config`, but cannot supply custom `constraints`, `purpose`, or `budget.max_candidates` via a request JSON alongside `--from-candidate`.
