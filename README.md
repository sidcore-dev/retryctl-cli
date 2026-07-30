# retryctl-cli

A small, dependency-free command-line tool that runs a given command and
retries it automatically on non-zero exit, using exponential backoff
between attempts.

## Why

Flaky commands — a curl call against a service that's still starting up,
a deploy step racing a DNS change — shouldn't need a hand-rolled bash
retry loop every time. `retryctl-cli` wraps any command with configurable
retries and backoff, and reports exactly what happened on stderr.

## Install

```bash
pip install .
```

This installs a `retryctl-cli` command on your PATH.

## Usage

```bash
retryctl-cli --retries 5 --backoff 2 -- curl -sf https://example.com
```

Everything after `--` is run exactly as given. Example output (to stderr)
when a command fails twice before succeeding:

```
retryctl-cli: attempt 1/5 exited with code 7
retryctl-cli: attempt 2/5 exited with code 7
retryctl-cli: attempt 3/5 exited with code 0
```

The command's own stdout/stderr pass through untouched on every attempt.
`retryctl-cli` exits with the exit code of the final attempt, so it's
safe to chain in scripts:

```bash
retryctl-cli -- ./flaky-deploy.sh && echo "deployed"
```

### Options

| Flag              | Description                                                              |
|-------------------|-----------------------------------------------------------------------------|
| `--retries N`     | Total number of attempts before giving up (default: 3)                       |
| `--backoff SECONDS` | Seconds to wait before the first retry, doubling after each failed attempt (default: 1) |

### Exit codes

- The exit code of the command's final attempt (`0` if it eventually succeeded)
- `2` — no command was given, or `--retries`/`--backoff` were invalid

## Development

```bash
pip install -e .
python -m unittest discover -s tests -v
```

## License

All rights reserved. This code is public for viewing and reference only —
no license is granted to use, copy, modify, or redistribute it. See
[LICENSE](LICENSE) for details.
