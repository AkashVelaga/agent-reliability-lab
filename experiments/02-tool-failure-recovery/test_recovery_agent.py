import unittest

from recovery_agent import (
    TemporaryToolError,
    execute_with_retry,
    unreliable_tool,
)


class TestRecoveryAgent(unittest.TestCase):
    def test_success_after_two_failures(self):
        result = execute_with_retry(unreliable_tool(2), max_retries=3)
        self.assertTrue(result["success"])
        self.assertEqual(result["attempts"], 3)

    def test_failure_after_retry_limit(self):
        result = execute_with_retry(unreliable_tool(5), max_retries=2)
        self.assertFalse(result["success"])
        self.assertEqual(result["attempts"], 3)

    def test_success_without_retry(self):
        result = execute_with_retry(unreliable_tool(0), max_retries=0)
        self.assertTrue(result["success"])
        self.assertEqual(result["attempts"], 1)

    def test_negative_retry_limit_is_rejected(self):
        with self.assertRaises(ValueError):
            execute_with_retry(unreliable_tool(), max_retries=-1)

    def test_non_integer_retry_limit_is_rejected(self):
        with self.assertRaises(ValueError):
            execute_with_retry(unreliable_tool(), max_retries=2.5)

    def test_boolean_retry_limit_is_rejected(self):
        with self.assertRaises(ValueError):
            execute_with_retry(unreliable_tool(), max_retries=True)

    def test_invalid_failure_count_is_rejected(self):
        for value in (-1, 1.5, True):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    unreliable_tool(value)

    def test_non_callable_tool_is_rejected(self):
        with self.assertRaises(ValueError):
            execute_with_retry(None)

    def test_unexpected_error_is_not_retried(self):
        attempts = {"count": 0}

        def broken_tool():
            attempts["count"] += 1
            raise RuntimeError("Unexpected programming error")

        with self.assertRaises(RuntimeError):
            execute_with_retry(broken_tool, max_retries=3)

        self.assertEqual(attempts["count"], 1)

    def test_temporary_error_type_is_specific(self):
        self.assertTrue(issubclass(TemporaryToolError, Exception))


if __name__ == "__main__":
    unittest.main()
