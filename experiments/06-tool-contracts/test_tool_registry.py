import unittest

from tool_registry import (
    ToolContract,
    ToolContractError,
    ToolNotFoundError,
    ToolRegistry,
    validate_arguments,
    validate_output,
)


class TestToolContractValidation(unittest.TestCase):
    def test_empty_tool_name_is_rejected(self):
        with self.assertRaisesRegex(ToolContractError, "tool name"):
            ToolContract("", lambda: None, {}, (), "null")

    def test_non_callable_handler_is_rejected(self):
        with self.assertRaisesRegex(ToolContractError, "callable"):
            ToolContract("sample", None, {}, (), "null")

    def test_non_dictionary_schema_is_rejected(self):
        with self.assertRaisesRegex(ToolContractError, "input_schema"):
            ToolContract("sample", lambda: None, [], (), "null")

    def test_empty_field_name_is_rejected(self):
        with self.assertRaisesRegex(ToolContractError, "field names"):
            ToolContract("sample", lambda: None, {" ": "string"}, (), "null")

    def test_unsupported_input_type_is_rejected(self):
        with self.assertRaisesRegex(ToolContractError, "unsupported input type"):
            ToolContract("sample", lambda: None, {"value": "date"}, (), "null")

    def test_required_inputs_must_be_list_or_tuple(self):
        with self.assertRaisesRegex(ToolContractError, "list or tuple"):
            ToolContract("sample", lambda: None, {}, "value", "null")

    def test_required_input_must_exist_in_schema(self):
        with self.assertRaisesRegex(ToolContractError, "missing from input_schema"):
            ToolContract("sample", lambda: None, {}, ("missing",), "null")

    def test_duplicate_required_inputs_are_rejected(self):
        with self.assertRaisesRegex(ToolContractError, "duplicates"):
            ToolContract(
                "sample",
                lambda value: value,
                {"value": "string"},
                ("value", "value"),
                "string",
            )

    def test_unsupported_output_type_is_rejected(self):
        with self.assertRaisesRegex(ToolContractError, "unsupported output type"):
            ToolContract("sample", lambda: None, {}, (), "decimal")


class TestArgumentValidation(unittest.TestCase):
    def setUp(self):
        self.contract = ToolContract(
            name="inspect",
            handler=lambda value: value,
            input_schema={
                "value": "string",
                "count": "integer",
                "ratio": "number",
                "enabled": "boolean",
                "metadata": "object",
                "items": "array",
                "optional": "null",
            },
            required_inputs=("value", "count"),
            output_type="string",
        )

    def test_valid_arguments_are_accepted(self):
        validate_arguments(
            self.contract,
            {
                "value": "hello",
                "count": 4,
                "ratio": 1.5,
                "enabled": True,
                "metadata": {"source": "test"},
                "items": [1, 2],
                "optional": None,
            },
        )

    def test_arguments_must_be_dictionary(self):
        with self.assertRaisesRegex(ToolContractError, "dictionary"):
            validate_arguments(self.contract, [1, 2])

    def test_missing_required_input_is_rejected(self):
        with self.assertRaisesRegex(ToolContractError, "missing required"):
            validate_arguments(self.contract, {"value": "hello"})

    def test_unexpected_input_is_rejected(self):
        with self.assertRaisesRegex(ToolContractError, "unexpected inputs"):
            validate_arguments(
                self.contract,
                {"value": "hello", "count": 1, "admin": True},
            )

    def test_boolean_is_not_accepted_as_integer(self):
        with self.assertRaisesRegex(ToolContractError, "integer"):
            validate_arguments(
                self.contract,
                {"value": "hello", "count": True},
            )

    def test_boolean_is_not_accepted_as_number(self):
        with self.assertRaisesRegex(ToolContractError, "number"):
            validate_arguments(
                self.contract,
                {"value": "hello", "count": 1, "ratio": True},
            )

    def test_non_finite_number_is_rejected(self):
        with self.assertRaisesRegex(ToolContractError, "number"):
            validate_arguments(
                self.contract,
                {"value": "hello", "count": 1, "ratio": float("nan")},
            )

    def test_wrong_object_and_array_types_are_rejected(self):
        with self.assertRaises(ToolContractError):
            validate_arguments(
                self.contract,
                {"value": "hello", "count": 1, "metadata": []},
            )
        with self.assertRaises(ToolContractError):
            validate_arguments(
                self.contract,
                {"value": "hello", "count": 1, "items": {}},
            )

    def test_wrong_boolean_and_null_types_are_rejected(self):
        with self.assertRaises(ToolContractError):
            validate_arguments(
                self.contract,
                {"value": "hello", "count": 1, "enabled": "true"},
            )
        with self.assertRaises(ToolContractError):
            validate_arguments(
                self.contract,
                {"value": "hello", "count": 1, "optional": "None"},
            )


class TestToolRegistry(unittest.TestCase):
    def test_registered_tool_can_be_invoked(self):
        registry = ToolRegistry()
        registry.register(
            ToolContract(
                "sum",
                lambda left, right: left + right,
                {"left": "integer", "right": "integer"},
                ("left", "right"),
                "integer",
            )
        )
        self.assertEqual(registry.invoke("sum", {"left": 2, "right": 3}), 5)

    def test_duplicate_registration_is_rejected(self):
        registry = ToolRegistry()
        contract = ToolContract("sum", lambda: 1, {}, (), "integer")
        registry.register(contract)
        with self.assertRaisesRegex(ToolContractError, "already registered"):
            registry.register(contract)

    def test_unregistered_tool_cannot_be_invoked(self):
        with self.assertRaises(ToolNotFoundError):
            ToolRegistry().invoke("shell", {})

    def test_invalid_arguments_never_reach_handler(self):
        calls = {"count": 0}

        def handler(value):
            calls["count"] += 1
            return value

        registry = ToolRegistry()
        registry.register(
            ToolContract("echo", handler, {"value": "string"}, ("value",), "string")
        )

        with self.assertRaises(ToolContractError):
            registry.invoke("echo", {"value": 10})
        self.assertEqual(calls["count"], 0)

    def test_handler_output_is_validated(self):
        registry = ToolRegistry()
        registry.register(
            ToolContract(
                "bad_output",
                lambda: "not an integer",
                {},
                (),
                "integer",
            )
        )
        with self.assertRaisesRegex(ToolContractError, "invalid output"):
            registry.invoke("bad_output", {})

    def test_handler_exceptions_are_propagated(self):
        def broken_handler():
            raise RuntimeError("handler failed")

        registry = ToolRegistry()
        registry.register(
            ToolContract("broken", broken_handler, {}, (), "null")
        )
        with self.assertRaisesRegex(RuntimeError, "handler failed"):
            registry.invoke("broken", {})

    def test_describe_returns_sorted_json_friendly_metadata(self):
        registry = ToolRegistry()
        registry.register(ToolContract("z_tool", lambda: 1, {}, (), "integer"))
        registry.register(ToolContract("a_tool", lambda: "ok", {}, (), "string"))

        description = registry.describe()
        self.assertEqual([item["name"] for item in description], ["a_tool", "z_tool"])
        self.assertNotIn("handler", description[0])

    def test_output_validation_rejects_boolean_for_integer(self):
        contract = ToolContract("count", lambda: True, {}, (), "integer")
        with self.assertRaisesRegex(ToolContractError, "expected type 'integer'"):
            validate_output(contract, True)


if __name__ == "__main__":
    unittest.main()
