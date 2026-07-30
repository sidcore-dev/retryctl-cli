"""Core retry-loop logic for retryctl-cli.

`run_with_retries` takes the actual process execution and sleeping in
as callables so it can be exercised in tests without spawning real
subprocesses or waiting on real timers.
"""
from __future__ import annotations

from typing import Callable, Sequence

Runner = Callable[[Sequence[str]], int]
Sleeper = Callable[[float], None]
Reporter = Callable[[int, int, int], None]


class RetryctlError(ValueError):
    """Raised when retry parameters are invalid."""


def compute_backoff(base: float, attempt: int) -> float:
    """Delay in seconds to wait after a failed `attempt` (1-indexed), doubling each time."""
    if attempt < 1:
        raise RetryctlError("attempt must be at least 1")
    return base * (2 ** (attempt - 1))


def run_with_retries(
    command: Sequence[str],
    retries: int,
    backoff: float,
    runner: Runner,
    sleeper: Sleeper,
    reporter: Reporter | None = None,
) -> int:
    """Run `command` via `runner`, retrying on non-zero exit up to `retries` attempts total.

    Waits `compute_backoff(backoff, attempt)` seconds (via `sleeper`) between
    attempts. Returns the exit code of the final attempt.
    """
    if retries < 1:
        raise RetryctlError("retries must be at least 1")
    if backoff < 0:
        raise RetryctlError("backoff must be 0 or greater")

    exit_code = 1
    for attempt in range(1, retries + 1):
        exit_code = runner(command)
        if reporter is not None:
            reporter(attempt, exit_code, retries)
        if exit_code == 0:
            return exit_code
        if attempt < retries:
            sleeper(compute_backoff(backoff, attempt))

    return exit_code
