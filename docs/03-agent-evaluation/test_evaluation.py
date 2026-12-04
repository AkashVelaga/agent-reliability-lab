
import unittest

from evaluation import run_evaluation


class TestAgentEvaluation(unittest.TestCase):

    def test_all_scenarios_pass(self):
        scenarios = [
            {
                "name": "Immediate success",
                "failures_before_success": 0,
                "max_retries": 3,
                "expected_success": True
            },
            {
                "name": "Recovery after failures",
                "failures_before_success": 2,
                "max_retries": 3,
                "expected_success": True
            },
            {
                "name": "Retry exhaustion",
                "failures_before_success": 5,
                "max_retries": 3,
                "expected_success": False
            }
        ]

        result = run_evaluation(scenarios)

        self.assertEqual(result["total"], 3)
        self.assertEqual(result["passed"], 3)
        self.assertEqual(result["failed"], 0)
        self.assertEqual(result["pass_rate"], 100.0)

    def test_empty_scenarios(self):
        result = run_evaluation([])

        self.assertEqual(result["total"], 0)
        self.assertEqual(result["passed"], 0)
        self.assertEqual(result["failed"], 0)
        self.assertEqual(result["pass_rate"], 0.0)


if __name__ == "__main__":
    unittest.main()
