import unittest

from retry_policy import (
    RetryPolicy,
    calculate_backoff,
    execute_with_retry,
    should_retry,
)


class TestRetryPolicyValidation(unittest.TestCase):
    def test_max_attempts_must_be_positive_integer(self):
        for value in (0, -1, 1.5, True):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    RetryPolicy(max_attempts=value)

    def test_delay_settings_must_be_finite_and_non_negative(self):
        for value in (-0.1, float("nan"), float("inf"), True):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    RetryPolicy(base_delay_seconds=value)

    def test_max_delay_cannot_be_below_base_delay(self):
        with self.assertRaisesRegex(ValueError, "cannot be below"):
            RetryPolicy(base_delay_seconds=2.0, max_delay_seconds=1.0)

    def test_jitter_ratio_must_be_between_zero_and_one(self):
        for value in (-0.1, 1.1):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    RetryPolicy(jitter_ratio=value)

    def test_calculate_backoff_rejects_invalid_attempt(self):
        policy = RetryPolicy()
        for attempt in (0, -1, 1.5, True):
            with self.subTest(attempt=attempt):
                with self.assertRaises(ValueError):
                    calculate_backoff(attempt, policy)

    def test_calculate_backoff_rejects_invalid_random_value(self):
        policy = RetryPolicy()
        for value in (-0.1, 1.1, float("nan"), True):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    calculate_backoff(1, policy, random_value=value)


class TestBackoffCalculation(unittest.TestCase):
    def test_exponential_backoff_without_jitter(self):
        policy = RetryPolicy(
            max_attempts=5,
            base_delay_seconds=0.5,
            max_delay_seconds=10,
            jitter_ratio=0,
        )
        self.assertEqual(calculate_backoff(1, policy), 0.5)
        self.assertEqual(calculate_backoff(2, policy), 1.0)
        self.assertEqual(calculate_backoff(3, policy), 2.0)

    def test_backoff_is_capped(self):
        policy = RetryPolicy(
            max_attempts=10,
            base_delay_seconds=1,
            max_delay_seconds=3,
            jitter_ratio=0,
        )
        self.assertEqual(calculate_backoff(8, policy), 3.0)

    def test_jitter_is_bounded(self):
        policy = RetryPolicy(
            base_delay_seconds=1,
            max_delay_seconds=10,
            jitter_ratio=0.2,
        )
        self.assertAlmostEqual(calculate_backoff(1, policy, 0), 0.8)
        self.assertAlmostEqual(calculate_backoff(1, policy, 1), 1.2)

    def test_jittered_delay_never_exceeds_cap(self):
        policy = RetryPolicy(
            base_delay_seconds=2,
            max_delay_seconds=2,
            jitter_ratio=1,
        )
        self.assertEqual(calculate_backoff(5, policy, 1), 2.0)

    def test_zero_base_delay_stays_zero(self):
        policy = RetryPolicy(base_delay_seconds=0, max_delay_seconds=0)
        self.assertEqual(calculate_backoff(100, policy), 0.0)


class TestRetryDecisions(unittest.TestCase):
    def test_timeout_can_be_retried_before_attempt_limit(self):
        decision = should_retry("TimeoutError", 1, RetryPolicy(jitter_ratio=0))
        self.assertTrue(decision["retry"])
        self.assertEqual(decision["category"], "timeout")
        self.assertEqual(decision["delay_seconds"], 0.25)

    def test_validation_error_is_not_retried(self):
        decision = should_retry("ValidationError", 1, RetryPolicy())
        self.assertFalse(decision["retry"])
        self.assertEqual(decision["category"], "validation")

    def test_unknown_error_is_not_retried(self):
        decision = should_retry("SomeNewError", 1, RetryPolicy())
        self.assertFalse(decision["retry"])
        self.assertEqual(decision["category"], "unknown")

    def test_max_attempts_includes_initial_call(self):
        decision = should_retry("TimeoutError", 4, RetryPolicy(max_attempts=4))
        self.assertFalse(decision["retry"])
        self.assertEqual(decision["reason"], "maximum attempts reached")

    def test_side_effecting_call_requires_idempotency_declaration(self):
        decision = should_retry(
            "TimeoutError",
            1,
            RetryPolicy(),
            side_effecting=True,
            idempotent=False,
            idempotency_key="request-123",
        )
        self.assertFalse(decision["retry"])
        self.assertIn("idempotency", decision["reason"])

    def test_side_effecting_call_requires_non_empty_key(self):
        decision = should_retry(
            "TimeoutError",
            1,
            RetryPolicy(),
            side_effecting=True,
            idempotent=True,
            idempotency_key=" ",
        )
        self.assertFalse(decision["retry"])

    def test_idempotent_side_effect_can_be_retried_with_key(self):
        decision = should_retry(
            "TimeoutError",
            1,
            RetryPolicy(),
            side_effecting=True,
            idempotent=True,
            idempotency_key="request-123",
        )
        self.assertTrue(decision["retry"])


class TestExecution(unittest.TestCase):
    def test_recovers_after_transient_failures_without_real_sleep(self):
        state = {"attempts": 0}
        sleeps = []

        def operation():
            state["attempts"] += 1
            if state["attempts"] < 3:
                raise TimeoutError("temporary")
            return "done"

        result = execute_with_retry(
            operation,
            RetryPolicy(max_attempts=4, jitter_ratio=0),
            sleep=sleeps.append,
            random_value_generator=lambda: 0.5,
        )

        self.assertTrue(result["success"])
        self.assertTrue(result["recovered"])
        self.assertEqual(result["attempts"], 3)
        self.assertEqual(result["result"], "done")
        self.assertEqual(sleeps, [0.25, 0.5])

    def test_non_retryable_error_stops_immediately(self):
        state = {"attempts": 0}

        def operation():
            state["attempts"] += 1
            raise ValueError("invalid request")

        result = execute_with_retry(operation, RetryPolicy())
        self.assertFalse(result["success"])
        self.assertEqual(result["attempts"], 1)
        self.assertEqual(state["attempts"], 1)
        self.assertEqual(result["failure_category"], "validation")

    def test_unknown_error_stops_immediately(self):
        state = {"attempts": 0}

        def operation():
            state["attempts"] += 1
            raise RuntimeError("unexpected")

        result = execute_with_retry(operation, RetryPolicy())
        self.assertFalse(result["success"])
        self.assertEqual(result["attempts"], 1)
        self.assertEqual(result["failure_category"], "unknown")

    def test_final_attempt_does_not_sleep_or_retry(self):
        state = {"attempts": 0}
        sleeps = []

        def operation():
            state["attempts"] += 1
            raise TimeoutError("still unavailable")

        result = execute_with_retry(
            operation,
            RetryPolicy(max_attempts=2, jitter_ratio=0),
            sleep=sleeps.append,
            random_value_generator=lambda: 0.5,
        )

        self.assertFalse(result["success"])
        self.assertEqual(result["attempts"], 2)
        self.assertEqual(state["attempts"], 2)
        self.assertEqual(sleeps, [0.25])
        self.assertEqual(result["stop_reason"], "maximum attempts reached")

    def test_side_effecting_operation_is_not_retried_without_key(self):
        state = {"attempts": 0}
        sleeps = []

        def operation():
            state["attempts"] += 1
            raise TimeoutError("outcome unknown")

        result = execute_with_retry(
            operation,
            RetryPolicy(),
            side_effecting=True,
            idempotent=True,
            idempotency_key=None,
            sleep=sleeps.append,
        )

        self.assertFalse(result["success"])
        self.assertEqual(state["attempts"], 1)
        self.assertEqual(sleeps, [])

    def test_non_callable_operation_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "operation"):
            execute_with_retry(None, RetryPolicy())

    def test_non_callable_sleep_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "sleep"):
            execute_with_retry(lambda: None, RetryPolicy(), sleep=None)

    def test_non_callable_random_generator_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "random_value_generator"):
            execute_with_retry(
                lambda: None,
                RetryPolicy(),
                random_value_generator=None,
            )


if __name__ == "__main__":
    unittest.main()
