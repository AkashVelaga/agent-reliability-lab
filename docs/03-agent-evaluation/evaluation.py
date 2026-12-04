
"""
Experiment 003: Agent Evaluation Framework

Measures:
- Task success rate
- Task failure rate
- Average execution attempts
- Expected vs actual outcomes
"""

from pathlib import Path
import sys

# Import the recovery implementation from Experiment 002.
recovery_directory = (
    Path(__file__).resolve().parents[1]
    / "02-tool-failure-recovery"
)

sys.path.insert(0, str(recovery_directory))

from recovery_agent import unreliable_tool, execute_with_retry


def run_evaluation(scenarios):
    """Run agent evaluations against predefined scenarios."""

    total = len(scenarios)
    successful = 0
    failed = 0
    total_attempts = 0

    print("\n=== Agent Reliability Evaluation ===")

    for scenario in scenarios:

        name = scenario["name"]
        failures = scenario["failures_before_success"]
        max_retries = scenario["max_retries"]
        expected = scenario["expected_success"]

        tool = unreliable_tool(
            failures_before_success=failures
        )

        result = execute_with_retry(
            tool,
            max_retries=max_retries
        )

        passed = result["success"] == expected

        if passed:
            successful += 1
            status = "PASS"
        else:
            failed += 1
            status = "FAIL"

        total_attempts += result["attempts"]

        print(f"\nScenario: {name}")
        print(f"Expected success: {expected}")
        print(f"Actual success: {result['success']}")
        print(f"Attempts: {result['attempts']}")
        print(f"Evaluation: {status}")

    success_rate = (successful / total) * 100 if total else 0
    failure_rate = (failed / total) * 100 if total else 0
    average_attempts = total_attempts / total if total else 0

    print("\n=== Evaluation Summary ===")
    print(f"Total scenarios: {total}")
    print(f"Passed evaluations: {successful}")
    print(f"Failed evaluations: {failed}")
    print(f"Evaluation pass rate: {success_rate:.2f}%")
    print(f"Evaluation failure rate: {failure_rate:.2f}%")
    print(f"Average execution attempts: {average_attempts:.2f}")

    return {
        "total": total,
        "passed": successful,
        "failed": failed,
        "pass_rate": success_rate,
        "failure_rate": failure_rate,
        "average_attempts": average_attempts
    }


if __name__ == "__main__":

    test_scenarios = [
        {
            "name": "Immediate success",
            "failures_before_success": 0,
            "max_retries": 3,
            "expected_success": True
        },
        {
            "name": "Recovery after temporary failures",
            "failures_before_success": 2,
            "max_retries": 3,
            "expected_success": True
        },
        {
            "name": "Retry limit exhausted",
            "failures_before_success": 5,
            "max_retries": 3,
            "expected_success": False
        }
    ]

    run_evaluation(test_scenarios)
