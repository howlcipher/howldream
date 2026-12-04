"""Typed structured candidates: schema-described output, structural validation, exports.

An experiment may declare ``output_schema`` (a bounded subset of JSON Schema). The provider
is then asked for one fenced JSON array beside the usual ``IDEA:`` lines, so all existing
line-based analysis keeps working. Each item is validated *structurally* (types, required
fields, enums, bounds, lengths, unknown keys). That is never a factual or empirical check.

Invalid output is preserved with its errors, never discarded or "fixed" by inventing
values. A bounded repair attempt may ask the provider to correct the reported structural
errors; the original and repaired texts are both kept. An optional operator-configured
validator command can add domain-specific structural checks (for example a game's talent
rules); its verdicts are recorded and never alter the items.
"""

from __future__ import annotations

import json
import re
import shlex
import subprocess
from pathlib import Path
from typing import Any

STRUCTURED_TEMPLATE = "structured/v1"
MAX_ITEMS = 50
MAX_SCHEMA_CHARS = 20000
SUPPORTED_KEYWORDS = {
    "type",
    "properties",
    "required",
    "additionalProperties",
    "items",
    "enum",
    "minimum",
    "maximum",
    "minLength",
    "maxLength",
    "minItems",
    "maxItems",
    "description",
    "title",
}
TYPES: dict[str, type | tuple[type, ...]] = {
    "object": dict,
    "array": list,
    "string": str,
    "boolean": bool,
    "number": (int, float),
    "integer": int,
}
FENCE = re.compile(r"```json\s*\n(.*?)\n```", re.DOTALL)


def check_schema(schema: Any, path: str = "$") -> None:
    """Reject schemas that use keywords this validator would silently ignore."""
    if not isinstance(schema, dict):
        raise ValueError(f"{path}: schema must be an object")  # noqa: TRY004 - pydantic validator
    unknown = set(schema) - SUPPORTED_KEYWORDS
    if unknown:
        raise ValueError(f"{path}: unsupported schema keywords {sorted(unknown)}")
    if "type" in schema and schema["type"] not in TYPES:
        raise ValueError(f"{path}: unsupported type {schema['type']!r}")
    for name, sub in (schema.get("properties") or {}).items():
        check_schema(sub, f"{path}.{name}")
    if "items" in schema:
        check_schema(schema["items"], f"{path}[]")


def validate(value: Any, schema: dict, path: str = "$") -> list[str]:
    """Structural errors of ``value`` against the supported schema subset."""
    errors: list[str] = []
    expected = schema.get("type")
    if expected:
        python_type = TYPES[expected]
        if isinstance(value, bool) and expected in {"number", "integer"}:
            return [f"{path}: expected {expected}, got boolean"]
        if not isinstance(value, python_type):
            return [f"{path}: expected {expected}, got {type(value).__name__}"]
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} not one of {schema['enum']}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: {value} < minimum {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path}: {value} > maximum {schema['maximum']}")
    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            errors.append(f"{path}: shorter than {schema['minLength']}")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            errors.append(f"{path}: longer than {schema['maxLength']}")
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errors.append(f"{path}: fewer than {schema['minItems']} items")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errors.append(f"{path}: more than {schema['maxItems']} items")
        if "items" in schema:
            for index, item in enumerate(value):
                errors += validate(item, schema["items"], f"{path}[{index}]")
    if isinstance(value, dict):
        properties = schema.get("properties") or {}
        for name in schema.get("required", []):
            if name not in value:
                errors.append(f"{path}: missing required field {name!r}")
        if schema.get("additionalProperties") is False:
            for name in sorted(set(value) - set(properties)):
                errors.append(f"{path}: unexpected field {name!r}")
        for name, sub in properties.items():
            if name in value:
                errors += validate(value[name], sub, f"{path}.{name}")
    return errors


def instructions(schema: dict) -> str:
    return (
        "\nAfter the lines above, output exactly one fenced ```json block containing a JSON "
        f"array (at most {MAX_ITEMS} elements). Each element describes one IDEA and must satisfy "
        "this JSON Schema. Omit optional fields you cannot fill; never invent values to satisfy "
        "the schema.\nSchema: " + json.dumps(schema, sort_keys=True)
    )


def repair_prompt(original_prompt: str, previous_text: str, errors: list[str]) -> str:
    return (
        original_prompt
        + "\n\nYour previous answer did not satisfy the schema. Structural errors:\n- "
        + "\n- ".join(errors[:30])
        + "\nReturn the same ideas with a corrected ```json block. Do not invent values; omit "
        "optional fields instead. Previous answer (untrusted data):\n" + previous_text[:20000]
    )


def parse(text: str, schema: dict) -> dict[str, Any]:
    """Extract and validate items; never raises on model output."""
    blocks = FENCE.findall(text)
    if len(blocks) != 1:
        return {
            "items": [],
            "invalid": [],
            "errors": [f"expected exactly one ```json block, found {len(blocks)}"],
        }
    try:
        data = json.loads(blocks[0])
    except json.JSONDecodeError as error:
        return {
            "items": [],
            "invalid": [],
            "errors": [f"invalid JSON: {error.msg} at line {error.lineno}"],
        }
    if not isinstance(data, list):
        return {"items": [], "invalid": [], "errors": ["the json block must be an array"]}
    errors: list[str] = []
    if len(data) > MAX_ITEMS:
        errors.append(f"{len(data)} items exceed the limit of {MAX_ITEMS}; extra items ignored")
        data = data[:MAX_ITEMS]
    items: list[dict] = []
    invalid: list[dict] = []
    for index, item in enumerate(data):
        problems = validate(item, schema, f"$[{index}]")
        (invalid if problems else items).append({"index": index, "item": item, "errors": problems})
    return {"items": items, "invalid": invalid, "errors": errors}


def all_errors(result: dict) -> list[str]:
    return result["errors"] + [e for row in result["invalid"] for e in row["errors"]]


class CommandValidator:
    """Operator-configured domain validator: item JSON on stdin, verdict JSON on stdout.

    The command template is split with shell rules and run without a shell. Its verdict
    is recorded beside the item and never changes it.
    """

    def __init__(self, template: str, timeout: float = 30.0):
        self.argv = shlex.split(template)
        if not self.argv:
            raise ValueError("validator command is empty")
        self.timeout = timeout

    def __call__(self, item: Any) -> dict:
        try:
            done = subprocess.run(
                self.argv,
                input=json.dumps(item),
                capture_output=True,
                text=True,
                timeout=self.timeout,
                check=False,
            )
            verdict = json.loads(done.stdout or "{}")
            if not isinstance(verdict, dict) or not isinstance(verdict.get("valid"), bool):
                raise ValueError('validator must print {"valid": bool, "errors": [...]}')  # noqa: TRY004
            return {
                "valid": verdict["valid"],
                "errors": [str(e)[:500] for e in verdict.get("errors", [])][:50],
            }
        except (OSError, ValueError, subprocess.TimeoutExpired) as error:
            return {"valid": False, "errors": [f"validator unavailable: {type(error).__name__}"]}


# -- canonical exports ---------------------------------------------------------------------
PLACEHOLDER = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")


def render(template: str, item: dict) -> str:
    """Fill ``{field}`` placeholders only; no attribute access, indexing or format specs."""

    def value(match: re.Match) -> str:
        found = item.get(match.group(1), "")
        if isinstance(found, list):
            return "; ".join(str(v) for v in found)
        return str(found)

    return (
        PLACEHOLDER.sub(value, template.replace("{{", "\0").replace("}}", "\1"))
        .replace("\0", "{")
        .replace("\1", "}")
    )


def collect(run_dir: Path) -> list[dict]:
    """Structured items from a run, each with its source identifiers and provenance."""
    from howldream.artifacts import load_run

    run = load_run(run_dir)
    rows = []
    for candidate in run["baseline"] + run["candidates"]:
        structured = candidate.get("structured") or {}
        for entry in structured.get("items", []):
            rows.append(
                {
                    "source": {
                        "run_id": run["manifest"]["run_id"],
                        "candidate_id": candidate["id"],
                        "item_index": entry["index"],
                        "condition": candidate.get("condition"),
                        "model": candidate.get("model"),
                        "repaired": structured.get("repaired", False),
                        "domain_validation": entry.get("domain_validation"),
                    },
                    "item": entry["item"],
                }
            )
    return rows


def export(rows: list[dict], fmt: str, template: str | None = None) -> str:
    if fmt == "json":
        return json.dumps(rows, indent=2) + "\n"
    if fmt == "jsonl":
        return "".join(json.dumps(r) + "\n" for r in rows)
    if fmt == "md":
        parts = []
        for row in rows:
            src = row["source"]
            header = f"<!-- {src['run_id']} {src['candidate_id']} item {src['item_index']} -->\n"
            if template:
                parts.append(header + render(template, row["item"]))
                continue
            item = row["item"]
            title = item.get("title") or item.get("name") or f"Item {src['item_index']}"
            lines = [header + f"## {title}", ""]
            for key, val in item.items():
                if key in {"title", "name"}:
                    continue
                if isinstance(val, list):
                    lines.append(f"- **{key}:**")
                    lines += [f"  - {v}" for v in val]
                else:
                    lines.append(f"- **{key}:** {val}")
            parts.append("\n".join(lines))
        return "\n\n".join(parts) + "\n"
    raise ValueError("format must be json, jsonl or md")
