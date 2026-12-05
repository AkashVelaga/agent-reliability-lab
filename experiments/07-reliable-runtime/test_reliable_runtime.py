import unittest

from reliable_runtime import execute_reliably
from retry_policy import RetryPolicy
from tool_registry import ToolContract, ToolRegistry


class FakeClock:
    def __init__(self):
        self.value = 0.0

    def __call__(self):
        self.value += 0.01
        return self.value


class TestReliableRuntime(unittest.TestCase):
    def make_registry(self, name, handler, schema=None, required=(), output="object"):
        registry = ToolRegistry()
        registry.register(
            ToolContract(
                name=name,
                handler=handler,
                input_schema=schema or {},
                required_inputs=required,
                output_type=output,
            )
        )
        return registry

    def test_transient_failure_recovers_and_trace_is_analyzed(self):
        state = {"calls": 0}
        sleeps = []

        def lookup(customer_id):
            state["calls"] += 1
            if state["calls"] == 1:
                raise TimeoutError("temporary timeout")
            return {"customer_id": customer_id}

        registry = self.make_registry(
            "lookup",
            lookup,
            {"customer_id": "string"},
            ("customer_id",),
        )
        report = execute_reliably(
            registry,
            "lookup",
            {"customer_id": "c-100"},
            RetryPolicy(max_attempts=3, jitter_ratio=0),
            clock=FakeClock(),
            sleep=sleeps.append,
            random_value_generator=lambda: 0.5,
        )

        self.assertTrue(report["execution"]["success"])
        self.assertTrue(report["execution"]["recovered"])
        self.assertEqual(report["execution"]["attempts"], 2)
        self.assertEqual([event["status"] for event in report["trace"]], [
            "failure", "success"
        ])
        self.assertEqual(report["analysis"]["recovered_run_count"], 1)
        self.assertEqual(report["analysis"]["failure_category_counts"]["timeout"], 1)
        self.assertEqual(sleeps, [0.25])

    def test_validation_error_stops_without_retry(self):
        calls = {"count": 0}

        def invalid_operation():
            calls["count"] += 1
            raise ValueError("invalid input")

        registry = self.make_registry("validate", invalid_operation)
        report = execute_reliably(
            registry,
            "validate",
            {},
            RetryPolicy(),
            clock=FakeClock(),
            sleep=lambda delay: self.fail("should not sleep"),
        )

        self.assertFalse(report["execution"]["success"])
        self.assertEqual(calls["count"], 1)
        self.assertEqual(report["analysis"]["failure_category_counts"]["validation"], 1)

    def test_unknown_error_stops_without_retry(self):
        calls = {"count": 0}

        def broken():
            calls["count"] += 1
            raise RuntimeError("unclassified")

        registry = self.make_registry("broken", broken)
        report = execute_reliably(
            registry,
            "broken",
            {},
            RetryPolicy(),
            clock=FakeClock(),
            sleep=lambda delay: self.fail("should not sleep"),
        )

        self.assertFalse(report["execution"]["success"])
        self.assertEqual(calls["count"], 1)
        self.assertEqual(report["analysis"]["failure_category_counts"]["unknown"], 1)

    def test_side_effecting_operation_requires_idempotency(self):
        calls = {"count": 0}

        def charge(amount):
            calls["count"] += 1
            raise TimeoutError("remote outcome is uncertain")

        registry = self.make_registry(
            "charge",
            charge,
            {"amount": "number"},
            ("amount",),
        )
        report = execute_reliably(
            registry,
            "charge",
            {"amount": 10.0},
            RetryPolicy(),
            side_effecting=True,
            idempotent=False,
            clock=FakeClock(),
            sleep=lambda delay: self.fail("unsafe retry attempted"),
        )

        self.assertFalse(report["execution"]["success"])
        self.assertEqual(calls["count"], 1)
        self.assertIn("idempotency", report["execution"]["stop_reason"])

    def test_idempotent_side_effect_can_recover_when_key_is_provided(self):
        calls = {"count": 0}

        def charge(amount, idempotency_key):
            calls["count"] += 1
            if calls["count"] == 1:
                raise TimeoutError("outcome unknown")
            return {"charged": amount, "key": idempotency_key}

        registry = self.make_registry(
            "charge",
            charge,
            {"amount": "number", "idempotency_key": "string"},
            ("amount", "idempotency_key"),
        )
        report = execute_reliably(
            registry,
            "charge",
            {"amount": 10.0, "idempotency_key": "charge-req-1"},
            RetryPolicy(max_attempts=2, jitter_ratio=0),
            side_effecting=True,
            idempotent=True,
            idempotency_key="charge-req-1",
            clock=FakeClock(),
            sleep=lambda delay: None,
            random_value_generator=lambda: 0.5,
        )

        self.assertTrue(report["execution"]["success"])
        self.assertEqual(report["execution"]["attempts"], 2)
        self.assertEqual(report["execution"]["result"]["key"], "charge-req-1")

    def test_unregistered_tool_is_traced_as_not_found(self):
        report = execute_reliably(
            ToolRegistry(),
            "missing",
            {},
            RetryPolicy(),
            clock=FakeClock(),
            sleep=lambda delay: self.fail("unknown tool should not retry"),
        )
        self.assertFalse(report["execution"]["success"])
        self.assertEqual(report["analysis"]["failure_category_counts"]["not_found"], 1)

    def test_invalid_arguments_are_traced_and_handler_is_not_called(self):
        calls = {"count": 0}

        def handler(value):
            calls["count"] += 1
            return {"value": value}

        registry = self.make_registry(
            "echo",
            handler,
            {"value": "string"},
            ("value",),
        )
        report = execute_reliably(
            registry,
            "echo",
            {"value": 42},
            RetryPolicy(),
            clock=FakeClock(),
            sleep=lambda delay: self.fail("contract error should not retry"),
        )
        self.assertEqual(calls["count"], 0)
        self.assertEqual(report["analysis"]["failure_category_counts"]["validation"], 1)

    def test_raw_exception_message_is_not_written_to_trace(self):
        def secret_error():
            raise RuntimeError("password=do-not-log")

        registry = self.make_registry("secret", secret_error)
        report = execute_reliably(
            registry,
            "secret",
            {},
            RetryPolicy(),
            clock=FakeClock(),
        )
        self.assertNotIn("message", report["trace"][0])
        self.assertNotIn("do-not-log", str(report["trace"]))

    def test_invalid_run_and_tool_names_are_rejected_before_execution(self):
        registry = ToolRegistry()
        with self.assertRaisesRegex(ValueError, "run_id"):
            execute_reliably(registry, "tool", {}, RetryPolicy(), run_id=" ")
        with self.assertRaisesRegex(ValueError, "tool_name"):
            execute_reliably(registry, " ", {}, RetryPolicy())

    def test_trace_events_include_non_negative_durations(self):
        registry = self.make_registry("ok", lambda: {"ok": True})
        report = execute_reliably(
            registry,
            "ok",
            {},
            RetryPolicy(),
            clock=FakeClock(),
        )
        self.assertEqual(report["trace"][0]["status"], "success")
        self.assertGreaterEqual(report["trace"][0]["duration_ms"], 0)
        self.assertEqual(report["analysis"]["event_count"], 1)


if __name__ == "__main__":
    unittest.main()
