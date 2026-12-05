"""Experiment 005: conservative retry decisions with backoff and safety guards."""

from dataclasses import dataclass
import json
import math
import random
import sys
import time
from pathlib import Path

FAILURE_ANALYSIS_DIRECTORY = (
    Path(__file__).resolve().parents[1] / "04-agent-failure-analysis"
)
sys.path.insert(0, str(FAILURE_ANALYSIS_DIRECTORY))

from failure_analyzer import classify_failure  # noqa: E402


def _is_finite_number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


@dataclass(frozen=True)
class RetryPolicy:
    """Retry settings; max_attempts includes the initial operation call."""

    max_attempts: int = 4
    base_delay_seconds: float = 0.25
    max_delay_seconds: float = 4.0
    jitter_ratio: float = 0.2

    def __post_init__(self):
        if type(self.max_attempts) is not int or self.max_attempts < 1:
            raise ValueError("max_attempts must be a positive integer")

        numeric_settings = {
            "base_delay_seconds": self.base_delay_seconds,
            "max_delay_seconds": self.max_delay_seconds,
            "jitter_ratio": self.jitter_ratio,
        }
        for name, value in numeric_settings.items():
            if not _is_finite_number(value) or value < 0:
                raise ValueError(f"{name} must be a finite non-negative number")

        if self.max_delay_seconds < self.base_delay_seconds:
            raise ValueError("max_delay_seconds cannot be below base_delay_seconds")
        if self.jitter_ratio > 1:
            raise ValueError("jitter_ratio must be between 0 and 1")


def calculate_backoff(attempt, policy, random_value=0.5):
    """Calculate capped exponential backoff with symmetric proportional jitter.

    attempt is the number of the failed call that just completed (starts at 1).
    random_value is injectable and must be between 0 and 1 inclusive.
    """
    if type(attempt) is not int or attempt < 1:
        raise ValueError("attempt must be a positive integer")
    if not isinstance(policy, RetryPolicy):
        raise ValueError("policy must be a RetryPolicy")
    if not _is_finite_number(random_value) or not 0 <= random_value <= 1:
        raise ValueError("random_value must be a finite number between 0 and 1")

    if policy.base_delay_seconds == 0:
        exponential_delay = 0.0
    else:
        try:
            exponential_delay = math.ldexp(
                float(policy.base_delay_seconds), attempt - 1
            )
        except OverflowError:
            exponential_delay = float(policy.max_delay_seconds)

    capped_delay = min(
        float(policy.max_delay_seconds),
        exponential_delay,
    )
    jitter_factor = 1 + (
        (float(random_value) * 2 - 1) * float(policy.jitter_ratio)
    )
    jittered_delay = capped_delay * jitter_factor
    return min(
        float(policy.max_delay_seconds),
        max(0.0, jittered_delay),
    )


def should_retry(
    error_type,
    current_attempt,
    policy,
    *,
    side_effecting=False,
    idempotent=False,
    idempotency_key=None,
    random_value=0.5,
):
    """Return a retry decision and its reason without executing an operation."""
    if type(current_attempt) is not int or current_attempt < 1:
        raise ValueError("current_attempt must be a positive integer")
    if not isinstance(policy, RetryPolicy):
        raise ValueError("policy must be a RetryPolicy")
    if type(side_effecting) is not bool or type(idempotent) is not bool:
        raise ValueError("side_effecting and idempotent must be booleans")

    classification = classify_failure(error_type)

    decision = {
        "retry": False,
        "category": classification["category"],
        "reason": "",
        "delay_seconds": 0.0,
    }

    if not classification["retryable"]:
        decision["reason"] = (
            f"failure category '{classification['category']}' is not retryable"
        )
        return decision

    if current_attempt >= policy.max_attempts:
        decision["reason"] = "maximum attempts reached"
        return decision

    if side_effecting:
        key_is_present = (
            isinstance(idempotency_key, str) and bool(idempotency_key.strip())
        )
        if not idempotent or not key_is_present:
            decision["reason"] = (
                "side-effecting operations require an idempotency declaration "
                "and a non-empty idempotency key"
            )
            return decision

    decision["retry"] = True
    decision["reason"] = "failure is retryable and policy safeguards are satisfied"
    decision["delay_seconds"] = calculate_backoff(
        current_attempt,
        policy,
        random_value=random_value,
    )
    return decision


def execute_with_retry(
    operation,
    policy,
    *,
    side_effecting=False,
    idempotent=False,
    idempotency_key=None,
    sleep=time.sleep,
    random_value_generator=random.random,
):
    """Execute a synchronous callable under a validated retry policy.

    Unknown and non-retryable exceptions stop immediately. The supplied sleep
    and random functions are injectable so tests can run without real waiting
    or nondeterministic jitter.
    """
    if not callable(operation):
        raise ValueError("operation must be callable")
    if not isinstance(policy, RetryPolicy):
        raise ValueError("policy must be a RetryPolicy")
    if not callable(sleep):
        raise ValueError("sleep must be callable")
    if not callable(random_value_generator):
        raise ValueError("random_value_generator must be callable")
    if type(side_effecting) is not bool or type(idempotent) is not bool:
        raise ValueError("side_effecting and idempotent must be booleans")

    retry_delays = []
    last_error_type = None
    last_category = None

    for attempt in range(1, policy.max_attempts + 1):
        try:
            result = operation()
            return {
                "success": True,
                "attempts": attempt,
                "result": result,
                "error_type": last_error_type,
                "failure_category": last_category,
                "recovered": bool(retry_delays),
                "retry_delays": retry_delays,
                "stop_reason": "operation succeeded",
            }
        except Exception as error:
            last_error_type = type(error).__name__
            classification = classify_failure(last_error_type)
            last_category = classification["category"]

            # Decide without consuming randomness when a retry is impossible.
            decision = should_retry(
                last_error_type,
                attempt,
                policy,
                side_effecting=side_effecting,
                idempotent=idempotent,
                idempotency_key=idempotency_key,
            )

            if not decision["retry"]:
                return {
                    "success": False,
                    "attempts": attempt,
                    "result": None,
                    "error_type": last_error_type,
                    "failure_category": last_category,
                    "recovered": False,
                    "retry_delays": retry_delays,
                    "stop_reason": decision["reason"],
                }

            delay = calculate_backoff(
                attempt,
                policy,
                random_value=random_value_generator(),
            )
            retry_delays.append(delay)
            sleep(delay)

    # The loop always returns on success or on the final failed attempt.
    raise RuntimeError("retry controller reached an unexpected state")


def main():
    """Run a deterministic demonstration without sleeping in real time."""
    attempt_counter = {"count": 0}
    recorded_delays = []

    def simulated_operation():
        attempt_counter["count"] += 1
        if attempt_counter["count"] < 3:
            raise TimeoutError("Simulated transient timeout")
        return "Simulated operation completed"

    result = execute_with_retry(
        simulated_operation,
        RetryPolicy(
            max_attempts=4,
            base_delay_seconds=0.25,
            max_delay_seconds=2.0,
            jitter_ratio=0.0,
        ),
        sleep=recorded_delays.append,
        random_value_generator=lambda: 0.5,
    )
    result["recorded_sleep_requests"] = recorded_delays
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
