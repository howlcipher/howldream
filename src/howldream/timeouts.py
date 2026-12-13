"""Shared validation for per-call timeout caps."""

import math


def check_cap(seconds: object) -> float:
    """Return ``seconds`` when it is a positive finite number; never a bool or a string.

    A cap only lowers an operator's timeout, so a zero, negative, boolean or non-numeric
    value is a caller mistake, not a request to cap, and is refused rather than guessed.
    """
    if (
        isinstance(seconds, bool)
        or not isinstance(seconds, int | float)
        or not math.isfinite(seconds)
        or seconds <= 0
    ):
        raise ValueError(f"timeout cap must be a positive number of seconds, got {seconds!r}")
    return seconds  # type: ignore[return-value]
