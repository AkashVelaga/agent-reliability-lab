"""Experiment 003: validate scenarios and evaluate simulated tool outcomes."""

from pathlib import Path
import sys

# Make Experiment 002 importable when this script is run from the repository root
# or directly by its absolute/relative file path.
RECOVERY_DIRECTORY = Path(__file__).resolve().parents[1] / "02-tool-failure-recovery"
sys.path.insert(0, str(RECOVERY_DIRECTORY))

from recovery_agent import execute_with_retry, unreliable_tool  # noqa: E402


REQUIRED_FIELDS = {
    "name",
    "failures_before_success",
    "max_retries",
    "expected_success",
}


def validate_scenarios(scenarios):
    """Validate every scenario before any simulated tool is executed."""
    if not isinstance(scenarios, list):
        raise ValueError("Scenarios must be provided as a list.")

    for index, scenario in enumerate(scenarios):
        if not isinstance(scenario, dict):
            raise ValueError(f"Scenario {index} must be a dictionary.")

        missing = REQUIRED_FIELDS - scenario.keys()
        if missing:
            raise ValueError(
                f"Scenario {index} is missing fields: {sorted(missing)}"
            )

        name = scenario["name"]
        failures = scenario["failures_before_success"]
        retries = scenario["max_retries"]
        expected = scenario["expected_success"]

        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Scenario {index} has an invalid name.")
        if type(failures) is not int or failures < 0:
            raise ValueError(
                f"Scenario {index}: failures_before_success must be a "
                "non-negative integer."
            )
        if type(retries) is not int or retries < 0:
            raise ValueError(
                f"Scenario {index}: max_retries must be a non-negative integer."
            )
        if type(expected) is not bool:
            raise ValueError(
                f"Scenario {index}: expected_success must be a boolean."
            )


def run_evaluation(scenarios, verbose=True):
    """Run validated scenarios and return evaluation and task metrics."""
    validate_scenarios(scenarios)

    total = len(scenarios)
    passed = 0
    failed = 0
    task_successes = 0
    total_attempts = 0

    if verbose:
        print("\n=== Agent Reliability Evaluation ===")

    for scenario in scenarios:
        tool = unreliable_tool(scenario["failures_before_success"])
        result = execute_with_retry(tool, max_retries=scenario["max_retries"])

        actual_success = result["success"]
        expected_success = scenario["expected_success"]
        task_successes += int(actual_success)

        evaluation_passed = actual_success == expected_success
        if evaluation_passed:
            passed += 1
            status = "PASS"
        else:
            failed += 1
            status = "FAIL"

        total_attempts += result["attempts"]

        if verbose:
            print(f"\nScenario: {scenario['name']}")
            print(f"Expected success: {expected_success}")
            print(f"Actual success: {actual_success}")
            print(f"Attempts: {result['attempts']}")
            print(f"Evaluation: {status}")

    pass_rate = passed / total * 100 if total else 0.0
    evaluation_failure_rate = failed / total * 100 if total else 0.0
    task_success_rate = task_successes / total * 100 if total else 0.0
    task_failure_rate = (total - task_successes) / total * 100 if total else 0.0
    average_attempts = total_attempts / total if total else 0.0

    metrics = {
        "total": total,
        "passed": passed,
        "failed": failed,
        "pass_rate": pass_rate,
        "failure_rate": evaluation_failure_rate,
        "task_success_rate": task_success_rate,
        "task_failure_rate": task_failure_rate,
        "average_attempts": average_attempts,
    }

    if verbose:
        print("\n=== Evaluation Summary ===")
        print(f"Total scenarios: {total}")
        print(f"Passed evaluations: {passed}")
        print(f"Failed evaluations: {failed}")
        print(f"Evaluation pass rate: {pass_rate:.2f}%")
        print(f"Evaluation failure rate: {evaluation_failure_rate:.2f}%")
        print(f"Task success rate: {task_success_rate:.2f}%")
        print(f"Task failure rate: {task_failure_rate:.2f}%")
        print(f"Average execution attempts: {average_attempts:.2f}")

    return metrics


if __name__ == "__main__":
    DEFAULT_SCENARIOS = [
        {
            "name": "Immediate success",
            "failures_before_success": 0,
            "max_retries": 3,
            "expected_success": True,
        },
        {
            "name": "Recovery after temporary failures",
            "failures_before_success": 2,
            "max_retries": 3,
            "expected_success": True,
        },
        {
            "name": "Retry limit exhausted",
            "failures_before_success": 5,
            "max_retries": 3,
            "expected_success": False,
        },
    ]
    run_evaluation(DEFAULT_SCENARIOS)
