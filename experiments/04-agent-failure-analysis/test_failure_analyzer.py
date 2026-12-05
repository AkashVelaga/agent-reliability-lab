import unittest

from failure_analyzer import analyze_trace, classify_failure, validate_trace


def failure_event(run_id="run-1", tool="search", attempt=1, error_type="TimeoutError"):
    return {
        "run_id": run_id,
        "tool": tool,
        "attempt": attempt,
        "status": "failure",
        "error_type": error_type,
        "message": "sample failure message",
    }


def success_event(run_id="run-1", tool="search", attempt=1):
    return {
        "run_id": run_id,
        "tool": tool,
        "attempt": attempt,
        "status": "success",
        "duration_ms": 12.5,
    }


class TestFailureClassification(unittest.TestCase):
    def test_timeout_is_retryable(self):
        result = classify_failure("TimeoutError")
        self.assertEqual(result["category"], "timeout")
        self.assertTrue(result["retryable"])

    def test_connection_error_is_transient(self):
        result = classify_failure("ConnectionError")
        self.assertEqual(result["category"], "transient")
        self.assertTrue(result["retryable"])

    def test_rate_limit_is_retryable(self):
        result = classify_failure("HTTP 429")
        self.assertEqual(result["category"], "rate_limit")
        self.assertTrue(result["retryable"])

    def test_validation_error_is_not_retryable(self):
        result = classify_failure("ValueError")
        self.assertEqual(result["category"], "validation")
        self.assertFalse(result["retryable"])

    def test_permission_error_is_not_retryable(self):
        result = classify_failure("PermissionError")
        self.assertEqual(result["category"], "permission")
        self.assertFalse(result["retryable"])

    def test_unknown_error_defaults_to_not_retryable(self):
        result = classify_failure("NewVendorSpecificFault")
        self.assertEqual(result["category"], "unknown")
        self.assertFalse(result["retryable"])

    def test_empty_error_type_is_rejected(self):
        with self.assertRaises(ValueError):
            classify_failure("  ")

    def test_tool_contract_error_is_validation(self):
        self.assertEqual(classify_failure("ToolContractError")["category"], "validation")

    def test_unregistered_tool_error_is_not_found(self):
        self.assertEqual(classify_failure("ToolNotFoundError")["category"], "not_found")


class TestTraceValidation(unittest.TestCase):
    def test_non_list_trace_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "list"):
            validate_trace(())

    def test_non_dictionary_event_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "dictionary"):
            validate_trace(["bad event"])

    def test_missing_required_field_is_rejected(self):
        event = success_event()
        del event["tool"]
        with self.assertRaisesRegex(ValueError, "missing fields"):
            validate_trace([event])

    def test_invalid_attempt_values_are_rejected(self):
        for attempt in (0, -1, 1.5, True):
            with self.subTest(attempt=attempt):
                with self.assertRaisesRegex(ValueError, "positive integer"):
                    validate_trace([success_event(attempt=attempt)])

    def test_invalid_status_is_rejected(self):
        event = success_event()
        event["status"] = "unknown"
        with self.assertRaisesRegex(ValueError, "status"):
            validate_trace([event])

    def test_failure_requires_error_type(self):
        event = {
            "run_id": "run-1",
            "tool": "search",
            "attempt": 1,
            "status": "failure",
        }
        with self.assertRaisesRegex(ValueError, "error_type"):
            validate_trace([event])

    def test_success_cannot_contain_error_type(self):
        event = success_event()
        event["error_type"] = "TimeoutError"
        with self.assertRaisesRegex(ValueError, "successful events"):
            validate_trace([event])

    def test_invalid_duration_is_rejected(self):
        for duration in (-1, float("nan"), True, "10"):
            with self.subTest(duration=duration):
                event = success_event()
                event["duration_ms"] = duration
                with self.assertRaisesRegex(ValueError, "duration_ms"):
                    validate_trace([event])

    def test_attempts_must_start_at_one_and_be_contiguous(self):
        with self.assertRaisesRegex(ValueError, "expected attempt 1"):
            validate_trace([success_event(attempt=2)])
        with self.assertRaisesRegex(ValueError, "expected attempt 2"):
            validate_trace([
                failure_event(attempt=1),
                success_event(attempt=3),
            ])

    def test_run_cannot_switch_tools(self):
        with self.assertRaisesRegex(ValueError, "cannot change tools"):
            validate_trace([
                failure_event(attempt=1, tool="search"),
                success_event(attempt=2, tool="database"),
            ])

    def test_events_cannot_follow_success(self):
        with self.assertRaisesRegex(ValueError, "after a run succeeds"):
            validate_trace([
                success_event(attempt=1),
                failure_event(attempt=2),
            ])


class TestTraceAnalysis(unittest.TestCase):
    def test_empty_trace_returns_zero_metrics(self):
        result = analyze_trace([])
        self.assertEqual(result["run_count"], 0)
        self.assertEqual(result["event_count"], 0)
        self.assertEqual(result["failure_count"], 0)
        self.assertEqual(result["recovered_run_count"], 0)
        self.assertEqual(result["runs_ending_in_failure"], 0)
        self.assertEqual(result["average_attempts"], 0.0)
        self.assertTrue(
            all(count == 0 for count in result["failure_category_counts"].values())
        )

    def test_reports_recovery_failure_categories_and_attempts(self):
        events = [
            failure_event("search-run", "search", 1, "TimeoutError"),
            success_event("search-run", "search", 2),
            failure_event("db-run", "database", 1, "ValidationError"),
            failure_event("api-run", "customer-api", 1, "HTTP 429"),
            failure_event("api-run", "customer-api", 2, "RateLimitError"),
            success_event("api-run", "customer-api", 3),
        ]

        result = analyze_trace(events)

        self.assertEqual(result["run_count"], 3)
        self.assertEqual(result["event_count"], 6)
        self.assertEqual(result["failure_count"], 4)
        self.assertEqual(result["recovered_run_count"], 2)
        self.assertEqual(result["runs_ending_in_failure"], 1)
        self.assertEqual(result["first_attempt_success_count"], 0)
        self.assertEqual(result["average_attempts"], 2.0)
        self.assertEqual(result["retryable_failure_count"], 3)
        self.assertEqual(result["non_retryable_failure_count"], 1)
        self.assertEqual(result["failure_category_counts"]["timeout"], 1)
        self.assertEqual(result["failure_category_counts"]["validation"], 1)
        self.assertEqual(result["failure_category_counts"]["rate_limit"], 2)
        self.assertTrue(result["runs"][0]["recovered"])
        self.assertEqual(result["runs"][1]["final_status"], "failure")

    def test_success_on_first_attempt_is_reported(self):
        result = analyze_trace([success_event()])
        self.assertEqual(result["first_attempt_success_count"], 1)
        self.assertEqual(result["recovered_run_count"], 0)
        self.assertEqual(result["runs_ending_in_failure"], 0)

    def test_invalid_trace_is_rejected_before_any_report_is_returned(self):
        events = [
            success_event("valid-run", "search", 1),
            failure_event("invalid-run", "search", 1, ""),
        ]
        with self.assertRaises(ValueError):
            analyze_trace(events)


if __name__ == "__main__":
    unittest.main()
