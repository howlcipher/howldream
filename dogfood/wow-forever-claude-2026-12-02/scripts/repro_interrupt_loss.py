"""Reproduce HDC-OBS: an interruption during a multi-call run loses completed generations.

Runs a three-call mock dream experiment with a provider that succeeds twice and then raises
KeyboardInterrupt (the same path as Ctrl-C, a terminal close, or a supervisor stop). Reports
what was persisted to disk. Uses only a temporary directory and the offline mock provider.
"""

import json
import sys
import tempfile
from pathlib import Path

from howldream.engine import run
from howldream.providers import MockProvider
from howldream.schema import Evidence, Experiment, Generation, ProviderConfig


class InterruptingProvider(MockProvider):
    def __init__(self, fail_on: int):
        super().__init__()
        self.calls = 0
        self.fail_on = fail_on

    def generate(self, *args, **kwargs):
        self.calls += 1
        if self.calls == self.fail_on:
            raise KeyboardInterrupt
        return super().generate(*args, **kwargs)


def main() -> int:
    exp = Experiment(
        schema_version=1,
        name="interrupt-repro",
        objective="Find unconventional ways to detect hallucination.",
        mode="dream",
        baseline=Generation(candidates=1, temperature=0.2),
        generation=Generation(candidates=2, temperature=1.1),
        max_calls=3,
        evidence=[Evidence(id="s1", text="source ledger", facts={})],
        provider=ProviderConfig(kind="mock"),
    )
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        provider = InterruptingProvider(fail_on=3)
        try:
            run(exp, root, provider_override=provider)
            outcome = "completed"
        except KeyboardInterrupt:
            outcome = "interrupted"
        runs = [p for p in root.iterdir() if p.is_dir()]
        files = {p.name: sorted(f.name for f in p.iterdir()) for p in runs}
        saved = 0
        for p in runs:
            cand = p / "candidates.jsonl"
            base = p / "baseline.jsonl"
            for f in (cand, base):
                if f.exists():
                    saved += sum(1 for line in f.read_text().splitlines() if line.strip())
            ck = p / "checkpoint.jsonl"
            if ck.exists():
                saved = max(saved, sum(1 for _ in ck.read_text().splitlines()) - 1)
        print(
            json.dumps(
                {
                    "outcome": outcome,
                    "successful_provider_calls_before_interrupt": provider.calls - 1,
                    "run_dirs": files,
                    "generations_recoverable_from_disk": saved,
                },
                indent=2,
            )
        )
        return 0 if saved == provider.calls - 1 else 1


if __name__ == "__main__":
    sys.exit(main())
