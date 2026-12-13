"""Native structured candidates (backlog #12).

The WoW missions needed external agents to turn IDEA/ASSUMPTION lines into structured
builds. Structured output is now native: schema-described, structurally validated,
preserved when invalid, optionally repaired once, and exported canonically.
"""

import json
import sys
import textwrap

import pytest

from howldream.artifacts import load_run
from howldream.catalog import DiscoveryCatalog, discoveries_from_run
from howldream.engine import run
from howldream.providers import CAPABILITIES, Response
from howldream.schema import Evidence, Experiment, Generation, ProviderConfig
from howldream.structured import (
    CommandValidator,
    check_schema,
    collect,
    export,
    parse,
    render,
    validate,
)

SCHEMA = {
    "type": "object",
    "required": ["title", "mechanism", "risk"],
    "additionalProperties": False,
    "properties": {
        "title": {"type": "string", "maxLength": 80},
        "mechanism": {"type": "string", "minLength": 5},
        "risk": {"type": "string", "enum": ["low", "medium", "high"]},
        "cost": {"type": "integer", "minimum": 0, "maximum": 10},
        "advantages": {"type": "array", "items": {"type": "string"}, "maxItems": 3},
    },
}
GOOD = {
    "title": "Coalesced cache fills",
    "mechanism": "one fetch per key",
    "risk": "low",
    "cost": 2,
}
BAD = {"title": "x", "mechanism": "abc", "risk": "extreme", "cost": 42, "extra": True}


def block(items) -> str:
    return "IDEA: something\nASSUMPTION: unverified\n```json\n" + json.dumps(items) + "\n```"


# -- validator and parser -----------------------------------------------------------------
def test_validate_reports_every_structural_problem():
    errors = validate(BAD, SCHEMA)
    assert any("shorter than 5" in e for e in errors)
    assert any("not one of" in e for e in errors)
    assert any("maximum 10" in e for e in errors)
    assert any("unexpected field 'extra'" in e for e in errors)
    assert validate(GOOD, SCHEMA) == []
    assert validate({"title": "t"}, SCHEMA)[0].endswith("missing required field 'mechanism'")
    assert validate({**GOOD, "cost": True}, SCHEMA) == ["$.cost: expected integer, got boolean"]


@pytest.mark.parametrize(
    "bad", [{"$ref": "#/x"}, {"type": "string", "pattern": "a+"}, {"type": "date"}, []]
)
def test_unsupported_schema_features_are_rejected_not_ignored(bad):
    with pytest.raises(ValueError):
        check_schema(bad)


@pytest.mark.parametrize(
    ("text", "error"),
    [
        ("IDEA: no block", "found 0"),
        (block([GOOD]) + "\n" + block([GOOD]), "found 2"),
        ("```json\n{not json\n```", "invalid JSON"),
        ('```json\n{"a": 1}\n```', "must be an array"),
    ],
)
def test_parse_never_raises_and_explains(text, error):
    result = parse(text, SCHEMA)
    assert result["items"] == [] and error in result["errors"][0]


def test_parse_keeps_invalid_items_with_their_errors():
    result = parse(block([GOOD, BAD]), SCHEMA)
    assert [r["index"] for r in result["items"]] == [0]
    assert result["invalid"][0]["item"] == BAD and result["invalid"][0]["errors"]


# -- engine integration ---------------------------------------------------------------------
class Scripted:
    """Returns the queued texts in order (a deterministic fake provider)."""

    def __init__(self, texts):
        self.texts, self.prompts = list(texts), []
        self.capabilities = dict(CAPABILITIES)

    def generate(self, prompt, condition, index, temperature, seed):
        self.prompts.append(prompt)
        return Response(
            text=self.texts.pop(0),
            model="fake",
            execution={"inference_occurred": True, "mocked": False},
        )


def _experiment(**extra) -> Experiment:
    values = {
        "schema_version": 1,
        "name": "structured",
        "objective": "cache designs",
        "mode": "dream",
        "baseline": Generation(candidates=1, temperature=0.2),
        "generation": Generation(candidates=1, temperature=1.1),
        "max_calls": 3,
        "evidence": [Evidence(id="s", text="ledger", facts={})],
        "provider": ProviderConfig(kind="mock"),
        "output_schema": SCHEMA,
    }
    values.update(extra)
    return Experiment(**values)


def test_structured_items_are_recorded_and_the_schema_reaches_the_prompt(tmp_path):
    provider = Scripted([block([GOOD]), block([GOOD, BAD])])
    path = run(_experiment(), tmp_path, provider_override=provider)
    artifacts = load_run(path)
    assert '"enum": ["low", "medium", "high"]' in provider.prompts[0]
    candidate = artifacts["candidates"][0]
    assert candidate["structured"]["items"][0]["item"] == GOOD
    assert candidate["structured"]["invalid"][0]["item"] == BAD  # preserved, not dropped
    assert artifacts["manifest"]["structured_template"] == "structured/v1"
    assert artifacts["manifest"]["status"] == "COMPLETE"


def test_one_bounded_repair_keeps_both_texts(tmp_path):
    provider = Scripted([block([GOOD]), "IDEA: forgot the block", block([GOOD])])
    path = run(_experiment(structured_repairs=1), tmp_path, provider_override=provider)
    artifacts = load_run(path)
    record = artifacts["candidates"][0]["structured"]
    assert record["repaired"] is True and record["items"][0]["item"] == GOOD
    assert "found 0" in record["original_errors"][0]
    assert artifacts["candidates"][0]["text"] == "IDEA: forgot the block"  # original kept
    assert "did not satisfy the schema" in provider.prompts[-1]
    assert artifacts["manifest"]["call_count"] == 3


def test_repair_is_skipped_when_the_call_budget_is_spent(tmp_path):
    provider = Scripted([block([GOOD]), "IDEA: no block"])
    path = run(_experiment(structured_repairs=1, max_calls=2), tmp_path, provider_override=provider)
    record = load_run(path)["candidates"][0]["structured"]
    assert record["repaired"] is False and record["repair_skipped"] == "CALL_BUDGET_EXHAUSTED"


def test_no_repair_unless_requested(tmp_path):
    provider = Scripted([block([GOOD]), "IDEA: no block"])
    run(_experiment(), tmp_path, provider_override=provider)
    assert len(provider.prompts) == 2


def test_repairs_need_a_schema():
    with pytest.raises(ValueError, match="requires output_schema"):
        _experiment(output_schema=None, structured_repairs=1)


def test_domain_validator_verdicts_are_recorded_and_never_change_items(tmp_path):
    script = tmp_path / "check.py"
    script.write_text(
        textwrap.dedent(
            """
            import json, sys
            item = json.load(sys.stdin)
            ok = item.get("cost", 0) <= 3
            print(json.dumps({"valid": ok, "errors": [] if ok else ["too expensive"]}))
            """
        )
    )
    validator = CommandValidator(f"{sys.executable} {script}")
    expensive = {**GOOD, "cost": 9}
    provider = Scripted([block([GOOD]), block([GOOD, expensive])])
    path = run(
        _experiment(), tmp_path / "runs", provider_override=provider, structured_validator=validator
    )
    items = load_run(path)["candidates"][0]["structured"]["items"]
    assert items[0]["domain_validation"] == {"valid": True, "errors": []}
    assert items[1]["domain_validation"] == {"valid": False, "errors": ["too expensive"]}
    assert items[1]["item"] == expensive


def test_broken_validator_is_reported_not_trusted(tmp_path):
    assert CommandValidator("/nonexistent/validator")(GOOD)["valid"] is False


def test_retention_disabled_keeps_only_counts(tmp_path):
    provider = Scripted([block([GOOD]), block([GOOD, BAD])])
    path = run(_experiment(retain_text=False), tmp_path, provider_override=provider)
    structured = load_run(path)["candidates"][0]["structured"]
    assert structured == {
        "retention_disabled": True,
        "valid_items": 1,
        "invalid_items": 1,
        "repaired": False,
    }


# -- exports and catalog --------------------------------------------------------------------
def test_canonical_exports_keep_source_identifiers(tmp_path):
    provider = Scripted([block([GOOD]), block([GOOD])])
    path = run(_experiment(), tmp_path, provider_override=provider)
    rows = collect(path)
    assert {r["source"]["run_id"] for r in rows} == {path.name}
    assert len(json.loads(export(rows, "json"))) == 2
    assert len(export(rows, "jsonl").splitlines()) == 2
    markdown = export(rows, "md")
    assert "## Coalesced cache fills" in markdown and path.name in markdown


def test_templates_only_fill_plain_placeholders():
    text = render("# {title} {title.__class__} {{literal}} {missing}", GOOD)
    assert text == "# Coalesced cache fills {title.__class__} {literal} "


def test_catalog_imports_structured_items_as_discoveries(tmp_path):
    provider = Scripted([block([GOOD]), block([{**GOOD, "advantages": ["fewer fetches"]}])])
    path = run(_experiment(), tmp_path / "runs", provider_override=provider)
    items = discoveries_from_run(path, "software")
    structured = [d for d in items if "structured_output" in d.origin.transformations]
    assert {d.title for d in structured} == {"Coalesced cache fills"}
    candidate_item = next(d for d in structured if d.advantages)
    assert candidate_item.mechanism == "one fetch per key"
    assert candidate_item.metadata["item"] == {"risk": "low", "cost": 2}
    assert candidate_item.origin.generated_by_howldream is True
    catalog = DiscoveryCatalog.create(tmp_path / "cat", "ws")
    assert len(catalog.add(items, "t")["added"]) == len(items)


# -- review findings (structured review, 2026-12-04) -------------------------------------------
def test_deeply_nested_model_output_cannot_abort_parsing():
    """Blocker: a RecursionError escaped and interrupted the run."""
    result = parse("```json\n" + "[" * 100000 + "]" * 100000 + "\n```", SCHEMA)
    # Depending on the interpreter, json.loads either hits the recursion limit (an error) or
    # parses it and the depth cap rejects the item (invalid, body omitted). Never accepted.
    assert result["items"] == []
    assert result["errors"] == ["unusable JSON: RecursionError"] or (
        result["invalid"][0]["item"] == "[omitted: nested too deeply]"
    )
    big = parse("```json\n[" + '"x",' * 100000 + '"x"]\n```', SCHEMA)
    assert "longer than" in big["errors"][0]


def test_deep_output_does_not_interrupt_a_run(tmp_path):
    deep = "```json\n" + "[" * 50000 + "]" * 50000 + "\n```"
    provider = Scripted([block([GOOD]), deep])
    artifacts = load_run(run(_experiment(), tmp_path, provider_override=provider))
    assert artifacts["manifest"]["status"] == "COMPLETE"
    structured = artifacts["candidates"][0]["structured"]
    if structured["invalid"]:  # Python 3.14+ parses it; the depth cap rejects the item
        rejected = structured["invalid"][0]
        assert rejected["item"] == "[omitted: nested too deeply]"
        assert "nested deeper" in rejected["errors"][0]
    else:  # Python <= 3.13: json.loads itself hits the recursion limit
        assert structured["items"] == [] and structured["errors"] == [
            "unusable JSON: RecursionError"
        ]


@pytest.mark.parametrize(
    "bad",
    [
        {"type": "integer", "minimum": "3"},
        {"type": "string", "maxLength": "x"},
        {"type": "string", "minLength": -1},
        {"enum": 5},
        {"type": "object", "properties": ["a"]},
        {"type": ["string"]},
        {"type": "object", "required": "ab"},
        {"type": "object", "additionalProperties": {"type": "string"}},
        {"type": "string", "description": 5},
    ],
)
def test_malformed_schema_values_are_rejected_up_front(bad):
    """Blocker: these passed check_schema and crashed inside validate() mid-run."""
    with pytest.raises(ValueError):
        check_schema(bad)


def test_overly_deep_schemas_are_rejected_with_value_error():
    schema: dict = {"type": "string"}
    for _ in range(1500):
        schema = {"type": "array", "items": schema}
    with pytest.raises(ValueError, match="nested deeper"):
        check_schema(schema)
    with pytest.raises(ValueError):
        _experiment(output_schema=schema)


def test_non_standard_numbers_and_type_strict_enums():
    assert parse("```json\n[NaN]\n```", {"type": "number"})["errors"]
    assert validate(True, {"enum": [1]}) != []
    assert validate(2.0, {"type": "integer"}) == []
    assert parse('```JSON\r\n["a"]\r\n```', {"type": "string"})["items"]


@pytest.mark.parametrize(
    "stdout", ['{"valid": true, "errors": 5}', '{"valid": true, "errors": null}', "[" * 5000]
)
def test_misbehaving_validators_never_abort_and_never_pass(tmp_path, stdout):
    script = tmp_path / "v.py"
    script.write_text(f"import sys\nsys.stdout.write({stdout!r})\n")
    assert CommandValidator(f"{sys.executable} {script}")(GOOD)["valid"] is False


def test_validator_exit_status_and_environment(tmp_path, monkeypatch):
    script = tmp_path / "v.py"
    script.write_text(
        "import json, os, sys\n"
        "print(json.dumps({'valid': True, 'errors': [str('HOWLDREAM_API_KEY' in os.environ)]}))\n"
        "sys.exit(int(sys.argv[1]))\n"
    )
    monkeypatch.setenv("HOWLDREAM_API_KEY", "secret-value")
    assert CommandValidator(f"{sys.executable} {script} 1")(GOOD) == {
        "valid": False,
        "errors": ["validator exited with status 1"],
    }
    assert CommandValidator(f"{sys.executable} {script} 0")(GOOD)["errors"] == [
        "False"
    ]  # no secret env


class FailingRepair(Scripted):
    def __init__(self, texts, failure):
        super().__init__(texts)
        self.failure = failure

    def generate(self, prompt, *args, **kwargs):
        if "did not satisfy the schema" in prompt:
            self.prompts.append(prompt)
            raise self.failure
        return super().generate(prompt, *args, **kwargs)


def test_failed_repairs_are_recorded_as_errors(tmp_path):
    from howl_provider_core import ProviderError

    provider = FailingRepair(["IDEA: x"] * 4, ProviderError("rate limit reached"))
    exp = _experiment(
        structured_repairs=1, max_calls=8, generation=Generation(candidates=3, temperature=1.1)
    )
    manifest = load_run(run(exp, tmp_path, provider_override=provider))["manifest"]
    repair_errors = [e for e in manifest["errors"] if e["code"] == "STRUCTURED_REPAIR_FAILURE"]
    assert len(repair_errors) == 4 and {e["failure"]["category"] for e in repair_errors} == {
        "RATE_LIMIT"
    }
    # Successful generations between them reset the count, as for an isolated HTTP 429.
    assert "stop_reason" not in manifest or not manifest["stop_reason"].startswith("PROVIDER_")
    assert manifest["status"] == "PARTIAL" and manifest["call_count"] == 8


def test_a_hard_failure_during_repair_stops_the_run(tmp_path):
    from howl_provider_core import ProviderError

    provider = FailingRepair(["IDEA: x"] * 4, ProviderError("401 unauthorized"))
    exp = _experiment(
        structured_repairs=1, max_calls=8, generation=Generation(candidates=3, temperature=1.1)
    )
    manifest = load_run(run(exp, tmp_path, provider_override=provider))["manifest"]
    assert manifest["stop_reason"] == "PROVIDER_AUTHENTICATION"
    assert manifest["call_count"] == 2


def test_interrupt_during_repair_keeps_the_original_and_counts_the_call(tmp_path):
    provider = FailingRepair([block([GOOD]), "IDEA: forgot"], KeyboardInterrupt())
    with pytest.raises(KeyboardInterrupt):
        run(_experiment(structured_repairs=1), tmp_path, provider_override=provider)
    artifacts = load_run(next(tmp_path.iterdir()))
    assert len(artifacts["baseline"]) == 1 and len(artifacts["candidates"]) == 1
    assert artifacts["manifest"]["call_count"] == 3


def test_repair_keeps_the_original_parse(tmp_path):
    provider = Scripted([block([GOOD]), block([GOOD, BAD]), block([])])
    record = load_run(run(_experiment(structured_repairs=1), tmp_path, provider_override=provider))[
        "candidates"
    ][0]["structured"]
    assert record["repaired"] and record["items"] == []
    assert record["original"]["items"][0]["item"] == GOOD
    assert record["original"]["invalid"][0]["item"] == BAD


def test_recovery_counts_repairs_and_keeps_the_template(tmp_path, monkeypatch):
    from howldream import engine
    from howldream.engine import recover_run

    class Died(BaseException):
        pass

    monkeypatch.setattr(engine, "persist", lambda *_a, **_k: (_ for _ in ()).throw(Died()))
    provider = Scripted([block([GOOD]), "IDEA: forgot", block([GOOD])])
    with pytest.raises(Died):
        run(_experiment(structured_repairs=1), tmp_path, provider_override=provider)
    monkeypatch.undo()
    path = next(tmp_path.iterdir())
    recover_run(path)
    artifacts = load_run(path)
    assert artifacts["manifest"]["call_count"] == 3
    assert artifacts["manifest"]["structured_template"] == "structured/v1"
    assert artifacts["candidates"][0]["structured"]["repaired"] is True


def test_model_output_cannot_forge_reserved_catalog_metadata(tmp_path):
    forged = {**GOOD, "domain_validation": {"valid": True, "errors": []}, "condition": "baseline"}
    loose = {**SCHEMA, "additionalProperties": True}
    provider = Scripted([block([GOOD]), block([forged])])
    path = run(_experiment(output_schema=loose), tmp_path / "runs", provider_override=provider)
    item = next(
        d
        for d in discoveries_from_run(path, "x")
        if d.origin.candidate_id.startswith(path.name + "/candidates")
    )
    assert item.metadata["condition"] == "dream"
    assert "domain_validation" not in item.metadata
    assert item.metadata["item"]["domain_validation"] == {"valid": True, "errors": []}


def test_one_oversize_item_is_skipped_not_fatal(tmp_path):
    loose = {"type": "object", "properties": {"title": {"type": "string"}}}
    huge = {"title": "big", "blob": "x" * 30000}
    provider = Scripted([block([GOOD]), block([huge, {"title": "fine"}])])
    path = run(_experiment(output_schema=loose), tmp_path / "runs", provider_override=provider)
    warnings: list[str] = []
    titles = {d.title for d in discoveries_from_run(path, "x", warnings=warnings)}
    assert "fine" in titles and "big" not in titles and warnings


def test_json_block_does_not_inflate_claims_or_scores(tmp_path):
    lines = "IDEA: Coalesce cache fills.\nASSUMPTION: one fetch per key is enough."
    plain = load_run(
        run(
            _experiment(output_schema=None),
            tmp_path / "a",
            provider_override=Scripted([lines, lines]),
        )
    )
    with_block = lines + "\n```json\n" + json.dumps([GOOD]) + "\n```"
    structured = load_run(
        run(_experiment(), tmp_path / "b", provider_override=Scripted([with_block, with_block]))
    )
    assert len(structured["claims"]) == len(plain["claims"])
    unit = structured["discovery"]["units"][0]
    import hashlib

    assert unit["source_hash"] == hashlib.sha256(with_block.encode()).hexdigest()
    start, end = unit["source_span"]
    assert with_block[start:end].startswith("IDEA:")


def test_markdown_export_handles_scalars_and_escapes_html():
    rows = [
        {
            "source": {"run_id": "r", "candidate_id": "c", "item_index": 0},
            "item": "<img src=x onerror=alert(1)>",
        }
    ]
    text = export(rows, "md")
    assert "<img" not in text and "&lt;img" in text
    assert render("{value} {{x}}", "\u0000x\u0001") == "\u0000x\u0001 {x}"


def test_over_deep_items_are_rejected_without_storing_their_body():
    deep: object = "leaf"
    for _ in range(40):
        deep = [deep]
    result = parse("```json\n" + json.dumps([deep, GOOD]) + "\n```", SCHEMA)
    assert result["invalid"][0]["item"] == "[omitted: nested too deeply]"
    assert result["items"][0]["item"] == GOOD


def test_backticks_inside_json_strings_do_not_end_the_block():
    item = {"title": "t", "mechanism": "use ```bash``` here", "risk": "low"}
    assert parse(block([item]), SCHEMA)["items"][0]["item"] == item


def test_api_validator_exceptions_are_recorded_not_raised(tmp_path):
    def broken(item):
        raise TypeError("boom")

    provider = Scripted([block([GOOD]), block([GOOD])])
    path = run(_experiment(), tmp_path, provider_override=provider, structured_validator=broken)
    entry = load_run(path)["candidates"][0]["structured"]["items"][0]
    assert entry["domain_validation"] == {"valid": False, "errors": ["validator failed: TypeError"]}


def test_command_validator_capped_never_raises_its_own_timeout():
    validator = CommandValidator("check", timeout=30)
    assert validator.capped(None) is validator
    assert validator.capped(30) is validator
    assert validator.capped(600) is validator
    short = validator.capped(2)
    assert short is not validator
    assert (short.timeout, validator.timeout) == (2, 30)
    assert short.argv == validator.argv
    assert short.capped(600).timeout == 2  # a cap only ever lowers


def test_a_capped_validator_times_out_into_an_invalid_verdict():
    import time

    validator = CommandValidator(
        f'{sys.executable} -c "import time; time.sleep(5)"', timeout=30
    ).capped(1)
    started = time.monotonic()
    verdict = validator(GOOD)
    assert verdict == {"valid": False, "errors": ["validator unavailable: TimeoutExpired"]}
    assert time.monotonic() - started < 4
