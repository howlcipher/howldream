"""A JSON loader for untrusted helper output: no ambiguity, no non-finite numbers."""

from __future__ import annotations

import json
import math
from typing import Any


def _no_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    keys = [key for key, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate key in JSON object")
    return dict(pairs)


def _reject_constant(name: str) -> Any:
    raise ValueError(f"non-finite JSON constant {name} is not valid JSON")


def _finite_float(text: str) -> float:
    value = float(text)
    if not math.isfinite(value):
        raise ValueError(f"JSON number {text[:20]!r} overflows to a non-finite value")
    return value


def strict_loads(text: str) -> Any:
    """json.loads that refuses duplicate keys (at any depth) and non-finite numbers.

    Parsers disagree on which duplicate wins, so a verdict such as
    ``{"matched": "false", "matched": true}`` is ambiguous. NaN, the infinities and numbers
    that overflow to infinity (``1e400``) are not valid JSON values either. Every refusal is
    a ValueError.
    """
    return json.loads(
        text,
        object_pairs_hook=_no_duplicate_keys,
        parse_constant=_reject_constant,
        parse_float=_finite_float,
    )
