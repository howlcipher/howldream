"""Run a helper command so a timeout ends it and everything it started.

``subprocess.run(timeout=...)`` kills only the direct child, so a helper that spawned a
grandchild would leave it running after the query was recorded as cut. On POSIX each
command runs in its own session (process group) and a timeout (or any interruption) kills
the whole group, mirroring how howl-provider-core reaps its command providers. There is no
shell, and argv, input, output capture and environment are the caller's.
"""

from __future__ import annotations

import contextlib
import os
import signal
import subprocess
from collections.abc import Mapping, Sequence

# Whether a timeout can kill the whole process tree (POSIX process groups).
GROUP_KILL = os.name == "posix"


def enforcement_label() -> str:
    """The honest manifest label for a command timeout on this platform."""
    return "hard_subprocess" if GROUP_KILL else "hard_subprocess_direct_child"


def _kill(process: subprocess.Popen) -> None:
    if GROUP_KILL:
        # The leader is not reaped yet, so its pid cannot have been reused as a group id.
        with contextlib.suppress(ProcessLookupError):
            os.killpg(process.pid, signal.SIGKILL)
    else:
        process.kill()


# Longest the cleanup after a kill may take, whatever descendants survive.
CLEANUP_SECONDS = 1.0


def _reap(process: subprocess.Popen) -> None:
    """Drain and reap a killed command in bounded time.

    With the whole group dead its pipes close at once. A descendant that escaped the group
    (its own setsid/setpgid) may still hold stdout or stderr open, so the drain is bounded:
    when it times out the pipes are closed and the already-killed leader is reaped.
    """
    drained = False
    with contextlib.suppress(Exception):  # cleanup must never mask the original error
        process.communicate(timeout=CLEANUP_SECONDS)
        drained = True
    if drained:
        return
    for stream in (process.stdin, process.stdout, process.stderr):
        if stream is not None:
            with contextlib.suppress(Exception):
                stream.close()
    with contextlib.suppress(Exception):
        process.wait(timeout=CLEANUP_SECONDS)


def run_group(
    argv: Sequence[str],
    *,
    timeout: float,
    input_text: str | None = None,
    env: Mapping[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    """Like ``subprocess.run(capture_output=True, text=True, check=False)`` with a group kill.

    Raises ``subprocess.TimeoutExpired`` after killing and reaping the whole group.
    """
    with subprocess.Popen(  # nosec B603 - no shell; argv is operator-configured
        list(argv),
        stdin=subprocess.PIPE if input_text is not None else subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=dict(env) if env is not None else None,
        shell=False,
        start_new_session=GROUP_KILL,
    ) as process:
        try:
            stdout, stderr = process.communicate(input_text, timeout=timeout)
        except BaseException:
            _kill(process)
            _reap(process)
            raise
        return subprocess.CompletedProcess(list(argv), process.returncode, stdout, stderr)
