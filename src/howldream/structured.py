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

import copy
import json
import re
import shlex
from pathlib import Path
from typing import Any

from howldream.process import run_group
from howldream.strictjson import strict_loads
from howldream.timeouts import check_cap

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
FENCE = re.compile(r"```json[ \t]*\r?\n(.*?)\r?\n```[ \t]*(?=\r?\n|$)", re.DOTALL | re.IGNORECASE)


MAX_ITEM_DEPTH = 32


def nesting_depth(value: Any, limit: int = MAX_ITEM_DEPTH) -> int:
    """Iterative nesting depth (stops counting past ``limit``), safe on hostile input."""
    deepest, stack = 0, [(value, 0)]
    while stack:
        current, depth = stack.pop()
        deepest = max(deepest, depth)
        if deepest > limit:
            return deepest
        if isinstance(current, dict):
            stack.extend((v, depth + 1) for v in current.values())
        elif isinstance(current, list):
            stack.extend((v, depth + 1) for v in current)
    return deepest


def _no_constants(name: str) -> Any:
    raise ValueError(f"non-standard JSON constant {name}")


MAX_SCHEMA_DEPTH = 20
MAX_BLOCK_CHARS = 200_000


def _number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def check_schema(schema: Any, path: str = "$", depth: int = 0) -> None:
    """Reject schemas this validator would ignore or crash on; raises only ValueError."""
    if depth > MAX_SCHEMA_DEPTH:
        raise ValueError(f"{path}: schema nested deeper than {MAX_SCHEMA_DEPTH}")
    if not isinstance(schema, dict):
        raise ValueError(f"{path}: schema must be an object")  # noqa: TRY004 - pydantic validator
    unknown = set(schema) - SUPPORTED_KEYWORDS
    if unknown:
        raise ValueError(f"{path}: unsupported schema keywords {sorted(unknown)}")
    if "type" in schema and (not isinstance(schema["type"], str) or schema["type"] not in TYPES):
        raise ValueError(f"{path}: unsupported type {schema['type']!r}")
    for key in ("minimum", "maximum"):
        if key in schema and not _number(schema[key]):
            raise ValueError(f"{path}: {key} must be a number")
    for key in ("minLength", "maxLength", "minItems", "maxItems"):
        value = schema.get(key, 0)
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{path}: {key} must be a non-negative integer")
    required = schema.get("required", [])
    if not isinstance(required, list) or not all(isinstance(r, str) for r in required):
        raise ValueError(f"{path}: required must be a list of strings")
    if "enum" in schema and not isinstance(schema["enum"], list):
        raise ValueError(f"{path}: enum must be a list")
    if "additionalProperties" in schema and not isinstance(schema["additionalProperties"], bool):
        raise ValueError(
            f"{path}: additionalProperties must be true or false (schemas unsupported)"
        )
    for key in ("description", "title"):
        if key in schema and not isinstance(schema[key], str):
            raise ValueError(f"{path}: {key} must be a string")
    properties = schema.get("properties", {})
    if not isinstance(properties, dict):
        raise ValueError(f"{path}: properties must be an object")  # noqa: TRY004
    for name, sub in properties.items():
        check_schema(sub, f"{path}.{name}", depth + 1)
    if "items" in schema:
        check_schema(schema["items"], f"{path}[]", depth + 1)


def validate(value: Any, schema: dict, path: str = "$") -> list[str]:
    """Structural errors of ``value`` against the supported schema subset."""
    errors: list[str] = []
    expected = schema.get("type")
    if expected:
        python_type = TYPES[expected]
        if isinstance(value, bool) and expected in {"number", "integer"}:
            return [f"{path}: expected {expected}, got boolean"]
        integral_float = expected == "integer" and isinstance(value, float) and value.is_integer()
        if not isinstance(value, python_type) and not integral_float:
            return [f"{path}: expected {expected}, got {type(value).__name__}"]
    if "enum" in schema and not any(
        type(value) is type(option) and value == option for option in schema["enum"]
    ):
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
    if len(blocks[0]) > MAX_BLOCK_CHARS:
        return {
            "items": [],
            "invalid": [],
            "errors": [f"json block longer than {MAX_BLOCK_CHARS} characters"],
        }
    try:
        data = json.loads(blocks[0], parse_constant=_no_constants)
    except json.JSONDecodeError as error:
        return {
            "items": [],
            "invalid": [],
            "errors": [f"invalid JSON: {error.msg} at line {error.lineno}"],
        }
    except (RecursionError, ValueError) as error:
        return {"items": [], "invalid": [], "errors": [f"unusable JSON: {type(error).__name__}"]}
    if not isinstance(data, list):
        return {"items": [], "invalid": [], "errors": ["the json block must be an array"]}
    errors: list[str] = []
    if len(data) > MAX_ITEMS:
        errors.append(f"{len(data)} items exceed the limit of {MAX_ITEMS}; extra items ignored")
        data = data[:MAX_ITEMS]
    items: list[dict] = []
    invalid: list[dict] = []
    for index, item in enumerate(data):
        if nesting_depth(item) > MAX_ITEM_DEPTH:
            # Never store or walk hostile nesting; keep the fact that an item was rejected.
            invalid.append(
                {
                    "index": index,
                    "item": "[omitted: nested too deeply]",
                    "errors": [f"$[{index}]: nested deeper than {MAX_ITEM_DEPTH}"],
                }
            )
            continue
        try:
            problems = validate(item, schema, f"$[{index}]")
        except RecursionError:
            problems = [f"$[{index}]: nested too deeply to validate"]
        (invalid if problems else items).append({"index": index, "item": item, "errors": problems})
    return {"items": items, "invalid": invalid, "errors": errors}


def all_errors(result: dict) -> list[str]:
    return result["errors"] + [e for row in result["invalid"] for e in row["errors"]]


def _encodable(value: Any) -> bool:
    """True for a string that can be stored as UTF-8 (no lone surrogates)."""
    if not isinstance(value, str):
        return False
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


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

    def capped(self, seconds: float | None) -> CommandValidator:
        """A copy limited to min(own timeout, seconds) per item; self when unchanged."""
        if seconds is None:
            return self
        check_cap(seconds)
        if seconds >= self.timeout:
            return self
        clone = copy.copy(self)
        clone.timeout = seconds
        return clone

    ENV = ("PATH", "HOME", "LANG", "LC_ALL", "PYTHONPATH")
    MAX_OUTPUT = 100_000

    def __call__(self, item: Any) -> dict:
        import os

        env = {k: v for k, v in os.environ.items() if k in self.ENV}
        try:
            done = run_group(self.argv, input_text=json.dumps(item), timeout=self.timeout, env=env)
            if done.returncode != 0:
                return {
                    "valid": False,
                    "errors": [f"validator exited with status {done.returncode}"],
                }
            if len(done.stdout) > self.MAX_OUTPUT:
                # Never parse a prefix: what follows the cap could change the meaning.
                raise ValueError("validator output exceeds the size cap")
            verdict = strict_loads(done.stdout or "{}")
            errors = verdict.get("errors", []) if isinstance(verdict, dict) else None
            if (
                not isinstance(verdict, dict)
                or not isinstance(verdict.get("valid"), bool)
                or not isinstance(errors, list)
                or not all(_encodable(e) for e in errors)
            ):
                raise ValueError('validator must print {"valid": bool, "errors": [...]}')
            return {"valid": verdict["valid"], "errors": [e[:500] for e in errors][:50]}
        except Exception as error:  # noqa: BLE001 - a validator can never abort a run
            return {"valid": False, "errors": [f"validator unavailable: {type(error).__name__}"]}


# -- canonical exports ---------------------------------------------------------------------
TOKEN = re.compile(r"\{\{|\}\}|\{([A-Za-z_][A-Za-z0-9_]*)\}")


def _md(value: Any) -> str:
    """Model text is untrusted: neutralize raw HTML in Markdown output."""
    return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def render(template: str, item: Any) -> str:
    """Fill ``{field}`` placeholders only; ``{{`` and ``}}`` are literal braces. No attribute
    access, indexing or format specs; unknown fields render empty."""
    fields = item if isinstance(item, dict) else {"value": item}

    def value(match: re.Match) -> str:
        token = match.group(0)
        if token == "{{":
            return "{"
        if token == "}}":
            return "}"
        found = fields.get(match.group(1), "")
        return _md("; ".join(str(v) for v in found) if isinstance(found, list) else found)

    return TOKEN.sub(value, template)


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
            item = row["item"] if isinstance(row["item"], dict) else {"value": row["item"]}
            title = item.get("title") or item.get("name") or f"Item {src['item_index']}"
            lines = [header + f"## {_md(title)}", ""]
            for key, val in item.items():
                if key in {"title", "name"}:
                    continue
                if isinstance(val, list):
                    lines.append(f"- **{_md(key)}:**")
                    lines += [f"  - {_md(v)}" for v in val]
                else:
                    lines.append(f"- **{_md(key)}:** {_md(val)}")
            parts.append("\n".join(lines))
        return "\n\n".join(parts) + "\n"
    raise ValueError("format must be json, jsonl or md")
