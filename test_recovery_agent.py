
import unittest

from recovery_agent import (
    unreliable_tool,
    execute_with_retry,
    TemporaryToolError
)


class TestRecoveryAgent(unittest.TestCase):

    def test_success_after_two_failures(self):
        tool = unreliable_tool(failures_before_success=2)

        result = execute_with_retry(tool, max_retries=3)

        self.assertTrue(result["success"])
        self.assertEqual(result["attempts"], 3)

    def test_failure_after_retry_limit(self):
        tool = unreliable_tool(failures_before_success=5)

        result = execute_with_retry(tool, max_retries=2)

        self.assertFalse(result["success"])
        self.assertEqual(result["attempts"], 3)

    def test_success_without_retry(self):
        tool = unreliable_tool(failures_before_success=0)

        result = execute_with_retry(tool, max_retries=0)

        self.assertTrue(result["success"])
        self.assertEqual(result["attempts"], 1)

    def test_invalid_retry_limit(self):
        tool = unreliable_tool()

        with self.assertRaises(ValueError):
            execute_with_retry(tool, max_retries=-1)

    def test_non_integer_retry_limit(self):
        tool = unreliable_tool()

        with self.assertRaises(ValueError):
            execute_with_retry(tool, max_retries=2.5)

    def test_unexpected_error_is_not_retried(self):
        attempts = {"count": 0}

        def broken_tool():
            attempts["count"] += 1
            raise RuntimeError("Unexpected programming error")

        with self.assertRaises(RuntimeError):
            execute_with_retry(broken_tool, max_retries=3)

        self.assertEqual(attempts["count"], 1)


if __name__ == "__main__":
    unittest.main()
