
import unittest

from agent import calculator, select_tool, run_agent


class TestReliableTaskAgent(unittest.TestCase):

    def test_addition(self):
        self.assertEqual(calculator("25 * 4"), 100)

    def test_subtraction(self):
        self.assertEqual(calculator("20 - 5"), 15)

    def test_division(self):
        self.assertEqual(calculator("100 / 5"), 20)

    def test_division_by_zero(self):
        with self.assertRaises(ValueError):
            calculator("10 / 0")

    def test_invalid_expression(self):
        with self.assertRaises(ValueError):
            calculator("hello")

    def test_unsupported_expression(self):
        with self.assertRaises(ValueError):
            calculator("__import__('os')")

    def test_empty_expression(self):
        with self.assertRaises(ValueError):
            calculator("")

    def test_unknown_tool(self):
        self.assertIsNone(select_tool("hello"))

    def test_calculator_tool_selection(self):
        self.assertIsNotNone(select_tool("calculate: 5 + 3"))


if __name__ == "__main__":
    unittest.main()
