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
    """Kill the command; never raise, so cleanup runs and the original error propagates.

    On POSIX the group is always signalled, even when the leader was already reaped (an
    interruption can reap it while workers it started still run in the group): a process
    group id is not reused while the group has members, so ``killpg`` either reaches the
    surviving members or fails with ProcessLookupError because the group is empty.
    howl-provider-core's command runtime does the same. Only the direct-child kill, used
    where there are no process groups, is guarded by ``returncode``: a reaped pid may belong
    to another process by now.
    """
    if GROUP_KILL:
        try:
            os.killpg(process.pid, signal.SIGKILL)
            return
        except ProcessLookupError:
            return
        except OSError:
            pass  # for example PermissionError: fall back to the direct child
    if process.returncode is None:
        with contextlib.suppress(OSError):
            process.kill()


# Longest the cleanup after a kill may take, whatever descendants survive.
CLEANUP_SECONDS = 1.0


def _close_pipes(process: subprocess.Popen) -> None:
    for stream in (process.stdin, process.stdout, process.stderr):
        if stream is not None:
            with contextlib.suppress(Exception):
                stream.close()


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
    _close_pipes(process)
    with contextlib.suppress(Exception):
        process.wait(timeout=CLEANUP_SECONDS)
    # Still unreaped: leave the killed process to the OS rather than wait without a limit.


def run_group(
    argv: Sequence[str],
    *,
    timeout: float,
    input_text: str | None = None,
    env: Mapping[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run a command with a group kill; stdout is decoded as strict UTF-8, stderr is dropped.

    Raises ``subprocess.TimeoutExpired`` after killing and reaping the whole group, and
    ``UnicodeDecodeError`` for stdout that is not UTF-8. Nobody reads stderr, so it goes to
    /dev/null and can never fail a call.
    """
    # Managed by hand, not as a context manager: its exit would wait without a limit for a
    # killed leader that cannot be reaped (for example stuck in uninterruptible I/O).
    process = subprocess.Popen(  # nosec B603 - no shell; argv is operator-configured
        list(argv),
        stdin=subprocess.PIPE if input_text is not None else subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        env=dict(env) if env is not None else None,
        shell=False,
        start_new_session=GROUP_KILL,
    )
    try:
        raw, _ = process.communicate(
            input_text.encode("utf-8") if input_text is not None else None, timeout=timeout
        )
    except BaseException:
        _kill(process)
        _reap(process)
        raise
    finally:
        _close_pipes(process)
    return subprocess.CompletedProcess(list(argv), process.returncode, raw.decode("utf-8"), "")
