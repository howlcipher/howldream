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


MAX_BUDGET_SECONDS = 600


def budget_value(value: object) -> int | None:
    """The per-call budget as a plain integer from 1 to 600, else None.

    The one rule for a budget: ``run()`` refuses anything else, and replay and resume
    read a recorded budget back through it, so nothing run() accepts is later discarded.
    """
    if isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= MAX_BUDGET_SECONDS:
        return value
    return None
