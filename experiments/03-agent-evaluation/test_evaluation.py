import unittest
from unittest.mock import patch

from evaluation import run_evaluation, validate_scenarios


def valid_scenario(**overrides):
    scenario = {
        "name": "baseline",
        "failures_before_success": 0,
        "max_retries": 2,
        "expected_success": True,
    }
    scenario.update(overrides)
    return scenario


class TestScenarioValidation(unittest.TestCase):
    def test_valid_scenario_is_accepted(self):
        validate_scenarios([valid_scenario()])

    def test_non_list_input_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "list"):
            validate_scenarios((valid_scenario(),))

    def test_non_dictionary_scenario_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "dictionary"):
            validate_scenarios(["not a scenario"])

    def test_missing_required_field_is_rejected(self):
        scenario = valid_scenario()
        del scenario["max_retries"]
        with self.assertRaisesRegex(ValueError, "missing fields"):
            validate_scenarios([scenario])

    def test_empty_name_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "invalid name"):
            validate_scenarios([valid_scenario(name="  ")])

    def test_negative_or_non_integer_failure_count_is_rejected(self):
        for value in (-1, 1.2, True):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    validate_scenarios(
                        [valid_scenario(failures_before_success=value)]
                    )

    def test_negative_or_non_integer_retry_count_is_rejected(self):
        for value in (-1, 1.2, True):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    validate_scenarios([valid_scenario(max_retries=value)])

    def test_non_boolean_expected_outcome_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "boolean"):
            validate_scenarios([valid_scenario(expected_success=1)])

    def test_all_scenarios_are_validated_before_execution(self):
        scenarios = [
            valid_scenario(),
            valid_scenario(max_retries=-1),
        ]
        with patch("evaluation.unreliable_tool") as tool_factory:
            with self.assertRaises(ValueError):
                run_evaluation(scenarios, verbose=False)
            tool_factory.assert_not_called()


class TestEvaluationMetrics(unittest.TestCase):
    def test_evaluation_and_task_success_rates_are_distinct(self):
        scenarios = [
            valid_scenario(name="success"),
            valid_scenario(
                name="expected failure",
                failures_before_success=5,
                max_retries=2,
                expected_success=False,
            ),
        ]
        result = run_evaluation(scenarios, verbose=False)

        self.assertEqual(result["total"], 2)
        self.assertEqual(result["passed"], 2)
        self.assertEqual(result["failed"], 0)
        self.assertEqual(result["pass_rate"], 100.0)
        self.assertEqual(result["failure_rate"], 0.0)
        self.assertEqual(result["task_success_rate"], 50.0)
        self.assertEqual(result["task_failure_rate"], 50.0)
        self.assertEqual(result["average_attempts"], 2.0)

    def test_empty_scenario_list_returns_zero_metrics(self):
        result = run_evaluation([], verbose=False)

        self.assertEqual(result["total"], 0)
        self.assertEqual(result["passed"], 0)
        self.assertEqual(result["failed"], 0)
        self.assertEqual(result["pass_rate"], 0.0)
        self.assertEqual(result["failure_rate"], 0.0)
        self.assertEqual(result["task_success_rate"], 0.0)
        self.assertEqual(result["task_failure_rate"], 0.0)
        self.assertEqual(result["average_attempts"], 0.0)


if __name__ == "__main__":
    unittest.main()
