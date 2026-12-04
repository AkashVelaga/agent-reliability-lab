
"""
Experiment 003: Agent Evaluation Framework

Features:
- Input scenario validation
- Expected vs actual outcome comparison
- Evaluation pass and failure rates
- Actual task success and failure rates
- Average execution attempts
- Empty dataset handling
"""

from pathlib import Path
import sys


# Import Experiment 002
recovery_directory = (
    Path(__file__).resolve().parents[1]
    / "02-tool-failure-recovery"
)

sys.path.insert(0, str(recovery_directory))

from recovery_agent import unreliable_tool, execute_with_retry


def validate_scenarios(scenarios):
    """Validate every scenario before executing any tool."""

    if not isinstance(scenarios, list):
        raise ValueError("Scenarios must be provided as a list.")

    required_fields = {
        "name",
        "failures_before_success",
        "max_retries",
        "expected_success"
    }

    for index, scenario in enumerate(scenarios):

        if not isinstance(scenario, dict):
            raise ValueError(
                f"Scenario {index} must be a dictionary."
            )

        missing = required_fields - scenario.keys()

        if missing:
            raise ValueError(
                f"Scenario {index} is missing fields: "
                f"{sorted(missing)}"
            )

        name = scenario["name"]
        failures = scenario["failures_before_success"]
        retries = scenario["max_retries"]
        expected = scenario["expected_success"]

        if not isinstance(name, str) or not name.strip():
            raise ValueError(
                f"Scenario {index} has an invalid name."
            )

        if type(failures) is not int or failures < 0:
            raise ValueError(
                f"Scenario {index}: failures_before_success "
                "must be a non-negative integer."
            )

        if type(retries) is not int or retries < 0:
            raise ValueError(
                f"Scenario {index}: max_retries "
                "must be a non-negative integer."
            )

        if type(expected) is not bool:
            raise ValueError(
                f"Scenario {index}: expected_success "
                "must be a boolean."
            )


def run_evaluation(scenarios):
    """Execute validated scenarios and calculate metrics."""

    validate_scenarios(scenarios)

    total = len(scenarios)
    passed = 0
    failed = 0
    task_successes = 0
    total_attempts = 0

    print("\n=== Agent Reliability Evaluation ===")

    for scenario in scenarios:

        tool = unreliable_tool(
            failures_before_success=
            scenario["failures_before_success"]
        )

        result = execute_with_retry(
            tool,
            max_retries=scenario["max_retries"]
        )

        actual_success = result["success"]
        expected_success = scenario["expected_success"]

        if actual_success:
            task_successes += 1

        evaluation_passed = (
            actual_success == expected_success
        )

        if evaluation_passed:
            passed += 1
            status = "PASS"
        else:
            failed += 1
            status = "FAIL"

        total_attempts += result["attempts"]

        print(f"\nScenario: {scenario['name']}")
        print(f"Expected success: {expected_success}")
        print(f"Actual success: {actual_success}")
        print(f"Attempts: {result['attempts']}")
        print(f"Evaluation: {status}")

    # Calculate metrics safely
    pass_rate = passed / total * 100 if total else 0
    evaluation_failure_rate = failed / total * 100 if total else 0

    task_success_rate = (
        task_successes / total * 100 if total else 0
    )

    task_failure_rate = (
        (total - task_successes) / total * 100
        if total else 0
    )

    average_attempts = (
        total_attempts / total if total else 0
    )

    print("\n=== Evaluation Summary ===")
    print(f"Total scenarios: {total}")
    print(f"Passed evaluations: {passed}")
    print(f"Failed evaluations: {failed}")
    print(f"Evaluation pass rate: {pass_rate:.2f}%")
    print(
        f"Evaluation failure rate: "
        f"{evaluation_failure_rate:.2f}%"
    )
    print(f"Task success rate: {task_success_rate:.2f}%")
    print(f"Task failure rate: {task_failure_rate:.2f}%")
    print(f"Average execution attempts: {average_attempts:.2f}")

    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "pass_rate": pass_rate,
        "failure_rate": evaluation_failure_rate,
        "task_success_rate": task_success_rate,
        "task_failure_rate": task_failure_rate,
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
