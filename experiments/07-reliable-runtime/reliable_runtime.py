"""Experiment 007: integrate tool contracts, retries, and trace analysis."""

from pathlib import Path
import json
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
for module_directory in (
    ROOT / "04-agent-failure-analysis",
    ROOT / "05-safe-retry-policy",
    ROOT / "06-tool-contracts",
):
    sys.path.insert(0, str(module_directory))

from failure_analyzer import analyze_trace  # noqa: E402
from retry_policy import RetryPolicy, execute_with_retry  # noqa: E402
from tool_registry import ToolRegistry  # noqa: E402


def execute_reliably(
    registry,
    tool_name,
    arguments,
    policy,
    *,
    run_id="run-001",
    side_effecting=False,
    idempotent=False,
    idempotency_key=None,
    clock=time.perf_counter,
    sleep=time.sleep,
    random_value_generator=random.random,
):
    """Invoke a registered tool with retry safeguards and structured tracing.

    Each attempt is recorded using Experiment 004's trace format. Raw exception
    messages are intentionally omitted to reduce the risk of logging secrets.
    """
    if not isinstance(registry, ToolRegistry):
        raise ValueError("registry must be a ToolRegistry")
    if not isinstance(policy, RetryPolicy):
        raise ValueError("policy must be a RetryPolicy")
    if not isinstance(tool_name, str) or not tool_name.strip():
        raise ValueError("tool_name must be a non-empty string")
    if not isinstance(run_id, str) or not run_id.strip():
        raise ValueError("run_id must be a non-empty string")
    if not callable(clock):
        raise ValueError("clock must be callable")

    trace = []
    attempt_counter = {"count": 0}

    def timed_operation():
        attempt_counter["count"] += 1
        attempt = attempt_counter["count"]
        started_at = clock()

        try:
            result = registry.invoke(tool_name, arguments)
        except Exception as error:
            finished_at = clock()
            duration_ms = max(0.0, (finished_at - started_at) * 1000)
            trace.append(
                {
                    "run_id": run_id,
                    "tool": tool_name,
                    "attempt": attempt,
                    "status": "failure",
                    "error_type": type(error).__name__,
                    "duration_ms": duration_ms,
                }
            )
            raise
        else:
            finished_at = clock()
            duration_ms = max(0.0, (finished_at - started_at) * 1000)
            trace.append(
                {
                    "run_id": run_id,
                    "tool": tool_name,
                    "attempt": attempt,
                    "status": "success",
                    "duration_ms": duration_ms,
                }
            )
            return result

    execution = execute_with_retry(
        timed_operation,
        policy,
        side_effecting=side_effecting,
        idempotent=idempotent,
        idempotency_key=idempotency_key,
        sleep=sleep,
        random_value_generator=random_value_generator,
    )

    return {
        "execution": execution,
        "trace": trace,
        "analysis": analyze_trace(trace),
    }


def main():
    """Run a deterministic end-to-end example without real sleep delays."""
    attempts = {"count": 0}

    def simulated_lookup(customer_id):
        attempts["count"] += 1
        if attempts["count"] == 1:
            raise TimeoutError("simulated backend timeout")
        return {"customer_id": customer_id, "status": "active"}

    registry = ToolRegistry()
    from tool_registry import ToolContract

    registry.register(
        ToolContract(
            name="lookup_customer",
            handler=simulated_lookup,
            input_schema={"customer_id": "string"},
            required_inputs=("customer_id",),
            output_type="object",
        )
    )

    report = execute_reliably(
        registry,
        "lookup_customer",
        {"customer_id": "customer-123"},
        RetryPolicy(max_attempts=3, jitter_ratio=0),
        sleep=lambda delay: None,
        random_value_generator=lambda: 0.5,
    )
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
