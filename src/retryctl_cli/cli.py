"""Command-line entry point for retryctl-cli."""
from __future__ import annotations

import argparse
import subprocess
import sys
import time

from .core import RetryctlError, run_with_retries


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="retryctl-cli",
        description="Run a command and retry it on non-zero exit, with exponential backoff.",
        usage="retryctl-cli [--retries N] [--backoff SECONDS] -- COMMAND [ARGS...]",
    )
    parser.add_argument(
        "--retries", type=int, default=3, help="Total number of attempts before giving up (default: 3)"
    )
    parser.add_argument(
        "--backoff",
        type=float,
        default=1.0,
        help="Seconds to wait before the first retry, doubling after each failed attempt (default: 1)",
    )
    return parser


def _split_command(argv: list[str]) -> tuple[list[str], list[str]]:
    """Split argv into (retryctl-cli's own args, the command to run)."""
    if "--" in argv:
        idx = argv.index("--")
        return argv[:idx], argv[idx + 1 :]
    return argv, []


def _run(command: list[str]) -> int:
    return subprocess.run(command).returncode


def _report(attempt: int, exit_code: int, retries: int) -> None:
    print(f"retryctl-cli: attempt {attempt}/{retries} exited with code {exit_code}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    raw_argv = sys.argv[1:] if argv is None else list(argv)
    own_args, command = _split_command(raw_argv)

    parser = build_parser()
    args = parser.parse_args(own_args)

    if not command:
        print("retryctl-cli: error: no command given (use -- COMMAND ...)", file=sys.stderr)
        return 2

    try:
        return run_with_retries(command, args.retries, args.backoff, _run, time.sleep, _report)
    except RetryctlError as exc:
        print(f"retryctl-cli: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
