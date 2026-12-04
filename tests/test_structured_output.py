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
    assert candidate_item.metadata["risk"] == "low" and candidate_item.metadata["cost"] == 2
    assert candidate_item.origin.generated_by_howldream is True
    catalog = DiscoveryCatalog.create(tmp_path / "cat", "ws")
    assert len(catalog.add(items, "t")["added"]) == len(items)
