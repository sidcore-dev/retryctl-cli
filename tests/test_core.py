import unittest

from retryctl_cli.core import RetryctlError, compute_backoff, run_with_retries


class TestComputeBackoff(unittest.TestCase):
    def test_first_attempt_delay_equals_base(self) -> None:
        self.assertEqual(compute_backoff(1.0, 1), 1.0)

    def test_delay_doubles_each_attempt(self) -> None:
        self.assertEqual(compute_backoff(2.0, 1), 2.0)
        self.assertEqual(compute_backoff(2.0, 2), 4.0)
        self.assertEqual(compute_backoff(2.0, 3), 8.0)

    def test_rejects_zero_attempt(self) -> None:
        with self.assertRaises(RetryctlError):
            compute_backoff(1.0, 0)


class TestRunWithRetries(unittest.TestCase):
    def test_returns_immediately_on_success(self) -> None:
        calls: list[str] = []

        def runner(cmd):
            calls.append("run")
            return 0

        sleeps: list[float] = []
        exit_code = run_with_retries(["cmd"], retries=3, backoff=1, runner=runner, sleeper=sleeps.append)
        self.assertEqual(exit_code, 0)
        self.assertEqual(len(calls), 1)
        self.assertEqual(sleeps, [])

    def test_retries_until_success(self) -> None:
        exit_codes = iter([1, 1, 0])

        def runner(cmd):
            return next(exit_codes)

        sleeps: list[float] = []
        exit_code = run_with_retries(["cmd"], retries=5, backoff=1, runner=runner, sleeper=sleeps.append)
        self.assertEqual(exit_code, 0)
        self.assertEqual(sleeps, [1, 2])

    def test_returns_last_exit_code_after_exhausting_retries(self) -> None:
        def runner(cmd):
            return 7

        sleeps: list[float] = []
        exit_code = run_with_retries(["cmd"], retries=3, backoff=1, runner=runner, sleeper=sleeps.append)
        self.assertEqual(exit_code, 7)
        self.assertEqual(sleeps, [1, 2])

    def test_single_retry_never_sleeps(self) -> None:
        def runner(cmd):
            return 1

        sleeps: list[float] = []
        run_with_retries(["cmd"], retries=1, backoff=5, runner=runner, sleeper=sleeps.append)
        self.assertEqual(sleeps, [])

    def test_reporter_called_for_each_attempt(self) -> None:
        exit_codes = iter([1, 0])

        def runner(cmd):
            return next(exit_codes)

        reports: list[tuple[int, int, int]] = []
        run_with_retries(
            ["cmd"], retries=3, backoff=0, runner=runner, sleeper=lambda s: None,
            reporter=lambda a, c, r: reports.append((a, c, r)),
        )
        self.assertEqual(reports, [(1, 1, 3), (2, 0, 3)])

    def test_rejects_retries_below_one(self) -> None:
        with self.assertRaises(RetryctlError):
            run_with_retries(["cmd"], retries=0, backoff=1, runner=lambda c: 0, sleeper=lambda s: None)

    def test_rejects_negative_backoff(self) -> None:
        with self.assertRaises(RetryctlError):
            run_with_retries(["cmd"], retries=1, backoff=-1, runner=lambda c: 0, sleeper=lambda s: None)


if __name__ == "__main__":
    unittest.main()
