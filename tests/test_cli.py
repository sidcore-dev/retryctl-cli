import io
import sys
import unittest
from contextlib import redirect_stderr

from retryctl_cli.cli import main


class TestCli(unittest.TestCase):
    def test_successful_command_exits_zero(self) -> None:
        err = io.StringIO()
        with redirect_stderr(err):
            code = main(["--backoff", "0", "--", sys.executable, "-c", "import sys; sys.exit(0)"])
        self.assertEqual(code, 0)
        self.assertIn("attempt 1/3 exited with code 0", err.getvalue())

    def test_failing_command_retries_and_returns_last_code(self) -> None:
        err = io.StringIO()
        with redirect_stderr(err):
            code = main(
                ["--retries", "2", "--backoff", "0", "--", sys.executable, "-c", "import sys; sys.exit(5)"]
            )
        self.assertEqual(code, 5)
        self.assertIn("attempt 1/2 exited with code 5", err.getvalue())
        self.assertIn("attempt 2/2 exited with code 5", err.getvalue())

    def test_no_command_returns_error(self) -> None:
        code = main(["--retries", "2"])
        self.assertEqual(code, 2)

    def test_invalid_retries_returns_error(self) -> None:
        err = io.StringIO()
        with redirect_stderr(err):
            code = main(["--retries", "0", "--", sys.executable, "-c", "import sys; sys.exit(0)"])
        self.assertEqual(code, 2)

    def test_default_retries_is_three(self) -> None:
        err = io.StringIO()
        with redirect_stderr(err):
            main(["--backoff", "0", "--", sys.executable, "-c", "import sys; sys.exit(1)"])
        self.assertIn("attempt 3/3", err.getvalue())

    def test_arguments_after_double_dash_passed_through(self) -> None:
        err = io.StringIO()
        with redirect_stderr(err):
            code = main(
                ["--backoff", "0", "--", sys.executable, "-c", "import sys; sys.exit(int(sys.argv[1]))", "0"]
            )
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
