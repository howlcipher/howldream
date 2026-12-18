"""CLI with JSON results and actionable errors, without secret-bearing traces."""

import argparse
import json
import signal
import sys
from typing import Any
from pathlib import Path

import yaml
from howl_provider_core import CommandConfig
from pydantic import ValidationError
from yaml import YAMLError

from howldream import __version__
from howldream.artifacts import load_run, scrub
from howldream.benchmark import benchmark, list_benchmarks
from howldream.contracts import CandidateHandoff, DescentDAG, ExplorationRequest
from howldream.dreamvalue import evaluate
from howldream.engine import apply_provider_override, explore, replay, run, wake
from howldream.interop import exploration_from_candidate, export_candidate, review_candidate
from howldream.interop_descriptor import describe
from howldream.providers import RemoteCommandProvider
from howldream.schema import read_experiment


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser (also the source of ``interop``)."""
    parser = argparse.ArgumentParser(
        prog="howldream",
        description="HowlDream: dream output is data, not authority.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "run", "dream", "nightmare", "wake", "replay", "inspect", "report"):
        sub = commands.add_parser(name)
        sub.add_argument("target", type=Path)
        if name == "replay":
            sub.add_argument(
                "--allow-remote",
                action="store_true",
                help="allow the reviewed stored endpoint to receive this replay",
            )
        sub.add_argument(
            "--output", type=Path, default=Path(".howldream/runs"), help="artifact storage root"
        )
    commands.add_parser("advise-improvement").add_argument("target", type=Path)
    commands.add_parser(
        "recover", help="rebuild a PARTIAL run from the checkpoint an interrupted run left"
    ).add_argument("target", type=Path)
    resume_parser = commands.add_parser(
        "resume", help="continue a PARTIAL run in a child run without replaying completed calls"
    )
    resume_parser.add_argument("target", type=Path)
    resume_parser.add_argument("--output", type=Path, default=Path(".howldream/runs"))
    resume_parser.add_argument("--command-config", type=Path)
    resume_parser.add_argument("--allow-remote", action="store_true")
    resume_parser.add_argument("--max-calls", type=int)
    resume_parser.add_argument("--allow-changed", action="store_true")
    resume_parser.add_argument(
        "--allow-repeat",
        action="store_true",
        help="resume a parent that was already resumed (earlier children's calls are subtracted)",
    )
    resume_parser.add_argument("--progress", action="store_true")
    from howldream.catalog import add_cli as add_catalog_cli

    add_catalog_cli(commands)
    structured_parser = commands.add_parser("structured", help="structured candidate exports")
    structured_actions = structured_parser.add_subparsers(dest="structured_action", required=True)
    structured_export = structured_actions.add_parser("export")
    structured_export.add_argument("run_dir", type=Path)
    structured_export.add_argument("--format", choices=("json", "jsonl", "md"), default="json")
    structured_export.add_argument("--template", type=Path, help="Markdown template with {field}")
    structured_export.add_argument("--out", type=Path)
    from howldream.evidence_registry import add_cli as add_evidence_cli

    add_evidence_cli(commands)
    benchmark_parser = commands.add_parser("benchmark")
    benchmark_parser.add_argument(
        "action", nargs="?", choices=["list", "run", "report", "dreambench"]
    )
    benchmark_parser.add_argument("suite_or_run", nargs="?", type=Path)
    benchmark_parser.add_argument(
        "--split",
        choices=["development", "validation", "held_out", "confirmation", "all"],
        default="development",
    )
    benchmark_parser.add_argument(
        "--benchmark-version",
        choices=["0.2.0", "0.3.0"],
        default="0.2.0",
        help="benchmark dataset version to evaluate",
    )
    benchmark_parser.add_argument("--output", type=Path, default=Path(".howldream/benchmarks"))
    evaluate_parser = commands.add_parser("evaluate")
    evaluate_parser.add_argument("suite", choices=["dreamvalue"])
    evaluate_parser.add_argument("--input", type=Path)
    evaluate_parser.add_argument("--output", type=Path, default=Path(".howldream/evaluations"))
    evaluate_parser.add_argument("--reviews", type=Path, help="annotated human review path")
    evaluate_parser.add_argument(
        "--unblind", type=Path, help="unblinding map JSON (default: the map this run generates)"
    )
    commands.add_parser("compare").add_argument("targets", type=Path, nargs="+")

    explore_parser = commands.add_parser("explore")
    explore_parser.add_argument(
        "target", type=Path, nargs="?", help="exploration request file (JSON or YAML)"
    )
    explore_parser.add_argument(
        "--output", type=Path, default=Path(".howldream/runs"), help="artifact storage root"
    )

    explore_parser.add_argument(
        "--max-duration-seconds",
        type=int,
        help="per-call timeout budget, 1-600 (default: the request's, 120); a command "
        "profile's timeout is capped at this value",
    )
    explore_parser.add_argument("--from-candidate", type=Path)
    explore_parser.add_argument("--objective")
    explore_parser.add_argument("--evidence", type=Path)
    explore_parser.add_argument(
        "--prior-art-command",
        help=(
            "command template for researching prior art, e.g. 'search_tool {query}'; "
            "time limit is per query, and each research call is bounded by the "
            "exploration duration budget"
        ),
    )
    explore_parser.add_argument("--catalog", type=Path, help="discovery catalog to steer by")
    explore_parser.add_argument(
        "--novelty-policy", choices=("independent", "catalog-aware", "gap-directed")
    )
    explore_parser.add_argument(
        "--catalog-domain", help="only use catalog discoveries in this domain"
    )
    explore_parser.add_argument(
        "--dimension", action="append", default=[], help="declared space for gaps: key=v1,v2"
    )
    explore_parser.add_argument(
        "--catalog-filter",
        action="append",
        default=[],
        help="only use catalog discoveries whose metadata matches: key=v1,v2",
    )
    claim_audit = commands.add_parser("audit-report")
    claim_audit.add_argument("target", type=Path)
    claim_audit.add_argument("--validation", type=Path, required=True)
    audit_parser = commands.add_parser("audit-attribution")
    audit_parser.add_argument("target", type=Path, help="Chronology ledger JSON")
    trace_parser = commands.add_parser("trace")
    trace_parser.add_argument("target_id", help="node or candidate ID to trace backwards")
    trace_parser.add_argument(
        "--run-dir",
        type=Path,
        default=None,
        help="run directory containing exploration_envelope.json",
    )
    trace_parser.add_argument(
        "--output", type=Path, default=Path(".howldream/runs"), help="runs root directory"
    )

    export_parser = commands.add_parser("export")
    export_parser.add_argument("target", type=Path)
    export_parser.add_argument("--candidate-id", required=True)
    export_parser.add_argument(
        "--format", choices=["howl.candidate/v1"], default="howl.candidate/v1"
    )
    cluster_parser = commands.add_parser(
        "cluster", help="cluster externally authored ideas; Dream records CLUSTERED only"
    )
    cluster_parser.add_argument("--external", type=Path, required=True)
    cluster_parser.add_argument("--rank", action="append", choices=["novelty", "objective_fit"])
    cluster_parser.add_argument("--out", type=Path, help="write the discovery JSON here")
    review_parser = commands.add_parser("review")
    review_parser.add_argument("target", type=Path)
    review_parser.add_argument("--evidence", type=Path)
    export_proof_parser = commands.add_parser(
        "export-proof",
        help="write a howl.claim_bundle/v1 directory for `howlproof evaluate --profile research`",
    )
    export_proof_parser.add_argument("target", type=Path, help="howl.candidate/v1 JSON file")
    export_proof_parser.add_argument("--evidence", type=Path, help="evidence ledger (JSON list)")
    export_proof_parser.add_argument(
        "--out", type=Path, required=True, help="empty output directory"
    )
    import_proof_parser = commands.add_parser(
        "import-proof",
        help="turn `howlproof evaluate --json` output into a per-claim howl.assessment/v1",
    )
    import_proof_parser.add_argument("--bundle", type=Path, required=True)
    import_proof_parser.add_argument("--result", type=Path, required=True)
    import_proof_parser.add_argument("--out", type=Path, help="write the assessment here")
    interop_parser = commands.add_parser(
        "interop", help="print the howl.interop/v1 descriptor other Howl components check"
    )
    interop_parser.add_argument("--json", action="store_true", help="JSON output (the default)")
    for name in ("run", "dream", "nightmare", "explore"):
        commands.choices[name].add_argument("--max-calls", type=int)
        commands.choices[name].add_argument("--command-config", type=Path)
        commands.choices[name].add_argument("--allow-remote", action="store_true")
        commands.choices[name].add_argument(
            "--progress", action="store_true", help="print per-call progress to stderr"
        )
        commands.choices[name].add_argument(
            "--structured-validator",
            help="operator-reviewed command that checks each structured item (JSON on stdin)",
        )
        commands.choices[name].add_argument(
            "--evidence-registry",
            type=Path,
            help="report superseded, stale, conflicted or unregistered evidence in the manifest",
        )
    commands.choices["replay"].add_argument("--command-config", type=Path)
    commands.choices["replay"].add_argument(
        "--progress", action="store_true", help="print per-call progress to stderr"
    )
    return parser


def _validator(args):
    template = getattr(args, "structured_validator", None)
    if not template:
        return None
    from howldream.structured import CommandValidator

    return CommandValidator(template)


def _exit_on_signal(signum, _frame):
    # Raise instead of dying silently, so an interrupted run persists its completed calls.
    raise SystemExit(128 + signum)


def _install_termination_handlers() -> None:
    for name in ("SIGTERM", "SIGHUP"):
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), _exit_on_signal)


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.command in {"run", "dream", "nightmare", "replay", "explore"}:
        _install_termination_handlers()
    if args.command == "interop":
        print(json.dumps(describe(build_parser()), indent=2))
        return 0
    result: dict | list
    try:
        if args.command == "advise-improvement":
            from howldream.improvement import advise

            print(json.dumps(advise(args.target), indent=2))
            return 0
        provider_override = None
        if getattr(args, "command_config", None):
            if not args.allow_remote:
                raise ValueError("command requires --allow-remote after reviewing the profile")
            provider_override = RemoteCommandProvider(CommandConfig.read(args.command_config))
        if args.command == "structured":
            from howldream.store import write_private
            from howldream.structured import collect
            from howldream.structured import export as structured_export_text

            rows = collect(args.run_dir)
            template = args.template.read_text() if args.template else None
            text = structured_export_text(rows, args.format, template)
            if args.out:
                write_private(args.out, scrub(text))
                print(json.dumps({"out": str(args.out), "items": len(rows)}))
            else:
                print(scrub(text), end="")
            return 0
        if args.command == "evidence":
            from howldream.evidence_registry import run_cli as run_evidence_cli

            evidence_result, code = run_evidence_cli(args)
            print(json.dumps(scrub(evidence_result), indent=2))
            return code
        if args.command == "catalog":
            from howldream.catalog import run_cli as run_catalog_cli

            catalog_result, code = run_catalog_cli(args)
            print(json.dumps(scrub(catalog_result), indent=2))
            return code
        if args.command == "resume":
            from howldream.engine import resume_run

            _install_termination_handlers()
            child = resume_run(
                args.target,
                args.output,
                provider_override=provider_override,
                allow_remote=args.allow_remote,
                max_calls=args.max_calls,
                allow_changed=args.allow_changed,
                progress=args.progress,
                allow_repeat=args.allow_repeat,
            )
            resumed = load_run(child)["manifest"]
            print(
                json.dumps(
                    {
                        "run_id": child.name,
                        "path": str(child),
                        "status": resumed["status"],
                        "resume": resumed["resume"],
                    }
                )
            )
            return 1 if resumed["status"] == "PARTIAL" else 0
        if args.command == "recover":
            from howldream.engine import recover_run

            recovered = load_run(recover_run(args.target))
            print(
                json.dumps(
                    {
                        "run": str(args.target),
                        "status": recovered["manifest"]["status"],
                        "recovered_generations": len(recovered["baseline"])
                        + len(recovered["candidates"]),
                        "call_count": recovered["manifest"]["call_count"],
                    }
                )
            )
            return 1 if recovered["manifest"]["status"] == "PARTIAL" else 0
        if args.command == "validate":
            from howldream.validation import validate_artifact

            print(json.dumps(validate_artifact(args.target)))
            return 0
        if args.command == "audit-report":
            from howldream.evidence import ReportEvidence, audit_report

            report_evidence = ReportEvidence.model_validate(json.loads(args.validation.read_text()))
            result = audit_report(args.target.read_text(), report_evidence)
            print(json.dumps(scrub(result), indent=2))
            return 1 if result["findings"] else 0
        if args.command == "audit-attribution":
            from howldream.attribution import audit_attribution

            audit_result = audit_attribution(json.loads(args.target.read_text()))
            print(json.dumps(audit_result, indent=2))
            return 1 if audit_result["conflicts"] or audit_result["unresolved"] else 0
        if args.command == "export":
            if args.target.is_file():
                from howldream.participation import export_external

                discovery = json.loads(args.target.read_text())
                print(json.dumps(export_external(discovery, args.candidate_id), indent=2))
                return 0
            print(export_candidate(args.target, args.candidate_id).model_dump_json(indent=2))
            return 0
        if args.command == "cluster":
            from howldream.participation import cluster_external

            discovery = cluster_external(
                json.loads(args.external.read_text()), tuple(args.rank or ())
            )
            text = json.dumps(scrub(discovery), indent=2)
            if args.out:
                args.out.write_text(text + "\n")
                print(
                    json.dumps({"discovery_id": discovery["discovery_id"], "path": str(args.out)})
                )
            else:
                print(text)
            return 0
        if args.command == "export-proof":
            from howldream.proof_bridge import export_proof

            candidate = CandidateHandoff.model_validate(json.loads(args.target.read_text()))
            evidence_rows: list[Any] = (
                json.loads(args.evidence.read_text()) if args.evidence else []
            )
            bundle = export_proof(candidate, evidence_rows, args.out)
            print(
                json.dumps(
                    {
                        "bundle": str(args.out),
                        "candidate_id": candidate.candidate_id,
                        "claims": len(bundle["claims"]),
                        "evidence": len(bundle["evidence"]),
                        "authorship": bundle["authorship"]["kind"],
                        "next": f"howlproof evaluate {args.out} --profile research --json",
                    }
                )
            )
            return 0
        if args.command == "import-proof":
            from howldream.proof_bridge import import_proof

            assessment = import_proof(args.bundle, json.loads(args.result.read_text()))
            text = assessment.model_dump_json(indent=2)
            if args.out:
                args.out.write_text(text + "\n")
            print(text)
            return 0
        if args.command == "review":
            from howldream.schema import Evidence

            candidate = CandidateHandoff.model_validate(json.loads(args.target.read_text()))
            evidence = (
                [Evidence.model_validate(x) for x in json.loads(args.evidence.read_text())]
                if args.evidence
                else []
            )
            print(review_candidate(candidate, evidence).model_dump_json(indent=2))
            return 0
        if args.command == "benchmark":
            if args.action == "list":
                result = list_benchmarks()
                print(json.dumps(result, indent=2))
                return 0
            if args.action == "report":
                if args.suite_or_run is None:
                    raise ValueError("benchmark report requires a result path")
                result = json.loads(args.suite_or_run.read_text())
                print(json.dumps(result, indent=2))
                return 0
            if args.action == "run" and (
                args.suite_or_run is None or args.suite_or_run.name != "dreambench"
            ):
                raise ValueError("benchmark run requires suite dreambench")
            result = benchmark(split=args.split, output=args.output, version=args.benchmark_version)
            print(json.dumps(result, indent=2))
            return 0 if result["passed"] else 1
        if args.command == "evaluate":
            result = evaluate(
                args.input,
                args.output,
                reviews_path=getattr(args, "reviews", None),
                unblinding_path=args.unblind,
            )
            print(json.dumps(result, indent=2))
            return 0
        if args.command == "explore":
            if bool(args.target) == bool(args.from_candidate):
                raise ValueError("explore requires one request path or --from-candidate")
            if args.from_candidate:
                from howldream.schema import Evidence

                candidate = CandidateHandoff.model_validate(
                    json.loads(args.from_candidate.read_text())
                )
                evidence = (
                    [Evidence.model_validate(x) for x in json.loads(args.evidence.read_text())]
                    if args.evidence
                    else []
                )
                req = exploration_from_candidate(
                    candidate,
                    objective=args.objective,
                    evidence=evidence,
                    remote=bool(provider_override),
                    max_calls=args.max_calls if args.max_calls is not None else 3,
                )
            else:
                req = ExplorationRequest.model_validate(yaml.safe_load(args.target.read_text()))
            if args.max_calls is not None:
                req.budget.max_calls = args.max_calls
                req = ExplorationRequest.model_validate(req.model_dump())
            if args.max_duration_seconds is not None:
                req.budget.max_duration_seconds = args.max_duration_seconds
                # Assignment is unchecked; validating again enforces the 1-600 range.
                req = ExplorationRequest.model_validate(req.model_dump())
            if args.catalog or args.novelty_policy:
                if not (args.catalog and args.novelty_policy):
                    raise ValueError("--catalog and --novelty-policy must be used together")
                from howldream.catalog import DiscoveryCatalog
                from howldream.novelty import apply_policy, parse_dimensions

                injected = apply_policy(
                    req,
                    DiscoveryCatalog.open(args.catalog),
                    args.novelty_policy,
                    args.catalog_domain,
                    parse_dimensions(args.dimension),
                    parse_dimensions(args.catalog_filter),
                )
                req.provenance = req.provenance.model_copy(update={"novelty": injected})
                for warning in injected["warnings"]:
                    print(json.dumps({"warning": warning}), file=sys.stderr)
                req = ExplorationRequest.model_validate(req.model_dump())
            if provider_override is not None:
                if req.budget.local_only or "command" not in req.budget.provider_allowlist:
                    raise ValueError(
                        "command requires remote budget permission and command allowlist"
                    )
                req.provider = {
                    "kind": "command",
                    "allow_remote": True,
                    "model": getattr(provider_override.adapter.config, "model", None) or "command",
                }
            prior_art_researcher = None
            if getattr(args, "prior_art_command", None):
                from howldream.prior_art import CommandPriorArt

                prior_art_researcher = CommandPriorArt(args.prior_art_command)
            _run_dir, exp_res = explore(
                req,
                args.output,
                provider_override=provider_override,
                prior_art_researcher=prior_art_researcher,
                progress=bool(getattr(args, "progress", False)),
                evidence_registry=getattr(args, "evidence_registry", None),
                structured_validator=_validator(args),
            )
            print(exp_res.model_dump_json(indent=2))
            return 1 if load_run(_run_dir)["manifest"]["status"] == "PARTIAL" else 0
        if args.command == "trace":
            target_run_dir = args.run_dir
            chain = None

            def _trace_in_dir(run_dir: Path, target_id: str) -> list:
                env_data = json.loads((run_dir / "exploration_envelope.json").read_text())
                if not isinstance(env_data, dict):
                    raise TypeError("invalid exploration envelope")
                dag = DescentDAG.model_validate(env_data["descent_dag"])
                lookup = target_id
                if target_id not in dag.nodes and "/idea/" in target_id:
                    cand_part, idea_suffix = target_id.rsplit("/idea/", 1)
                    if idea_suffix.isdigit() and int(idea_suffix) > 0:
                        lookup = cand_part
                return dag.trace(lookup)

            if target_run_dir is None and args.output.exists():
                cand_id = args.target_id
                prefix = cand_id.split("/")[0]
                if prefix and prefix not in {".", ".."} and "\\" not in prefix:
                    possible = args.output / prefix
                    if (
                        not possible.is_symlink()
                        and possible.is_dir()
                        and possible.resolve().is_relative_to(args.output.resolve())
                        and (possible / "exploration_envelope.json").exists()
                    ):
                        target_run_dir = possible
                if target_run_dir is None:
                    for p in sorted(args.output.iterdir(), reverse=True):
                        env_file = p / "exploration_envelope.json"
                        if not p.is_dir() or not env_file.exists():
                            continue
                        try:
                            candidate_chain = _trace_in_dir(p, args.target_id)
                        except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError):
                            continue
                        if candidate_chain:
                            target_run_dir = p
                            chain = candidate_chain
                            break
            if (
                target_run_dir is None
                or not (target_run_dir / "exploration_envelope.json").exists()
            ):
                raise ValueError(f"cannot find exploration envelope for target '{args.target_id}'")
            if chain is None:
                chain = _trace_in_dir(target_run_dir, args.target_id)
            if not chain:
                raise ValueError(
                    f"unknown node or candidate ID '{args.target_id}' in {target_run_dir}; "
                    f"pass a node ID such as '{target_run_dir.name}/candidates/0/0'"
                )
            print(json.dumps([n.model_dump() for n in chain], indent=2))
            return 0
        if args.command == "compare":
            result = [{"run_id": p.name, "metrics": load_run(p)["metrics"]} for p in args.targets]
        elif args.command in {"inspect", "report"}:
            artifacts = load_run(args.target)
            if args.command == "report":
                print((args.target / "report.md").read_text())
                return 0
            result = artifacts
        else:
            if args.command in {"wake", "replay"}:
                path = (
                    replay(
                        args.target,
                        args.output,
                        args.allow_remote,
                        provider_override=provider_override,
                        progress=bool(getattr(args, "progress", False)),
                    )
                    if args.command == "replay"
                    else wake(args.target, args.output)
                )
            else:
                experiment = read_experiment(args.target)
                if args.command == "validate":
                    print(json.dumps({"valid": True, "name": experiment.name}))
                    return 0
                if args.command in {"dream", "nightmare"}:
                    experiment.mode = args.command
                if args.max_calls is not None:
                    experiment.max_calls = args.max_calls
                    experiment = type(experiment).model_validate(experiment.model_dump())
                apply_provider_override(experiment, provider_override)
                path = run(
                    experiment,
                    args.output,
                    wake_now=args.command == "run",
                    provider_override=provider_override,
                    progress=bool(getattr(args, "progress", False)),
                    evidence_registry=getattr(args, "evidence_registry", None),
                    structured_validator=_validator(args),
                )
            artifacts = load_run(path)
            result = {
                "run_id": path.name,
                "path": str(path.resolve()),
                "status": artifacts["manifest"]["status"],
            }
            print(json.dumps(result))
            return 1 if result["status"] == "PARTIAL" else 0
        print(json.dumps(scrub(result), indent=2))
        return 0
    except ValidationError as error:
        details = [
            {
                "field": ".".join(map(str, e["loc"])),
                "problem": e["type"],
                "message": e["msg"],
                **(
                    {"expected": e["ctx"]["expected"]} if "expected" in (e.get("ctx") or {}) else {}
                ),
            }
            for e in error.errors()
        ]
        artifact = (
            "howl.candidate/v1 candidate"
            if args.command in {"export-proof", "review"}
            else "experiment"
        )
        print(json.dumps({"error": f"invalid {artifact}", "details": details}), file=sys.stderr)
    except (KeyboardInterrupt, SystemExit) as stop:
        # Signal exits print nothing by default; surface where the partial run was kept.
        notes = getattr(stop, "__notes__", None)
        if notes:
            print(json.dumps({"interrupted": True, "notes": scrub(notes)}), file=sys.stderr)
        raise
    except (OSError, YAMLError, ValueError, KeyError, TypeError) as error:
        message = (
            str(error)
            if isinstance(error, ValueError)
            else "Cannot read input; check file paths, schema, and permissions."
        )
        print(json.dumps({"error": scrub(message)}), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
