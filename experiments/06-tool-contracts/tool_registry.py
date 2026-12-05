"""Experiment 006: explicit tool registration and contract validation."""

from dataclasses import dataclass
import json
import math


SUPPORTED_TYPES = {"string", "integer", "number", "boolean", "object", "array", "null"}


class ToolContractError(ValueError):
    """Raised when tool arguments, contracts, or outputs violate a contract."""


class ToolNotFoundError(LookupError):
    """Raised when code attempts to invoke a tool that is not registered."""


def _matches_type(value, expected_type):
    if expected_type == "string":
        return isinstance(value, str)
    if expected_type == "integer":
        return type(value) is int
    if expected_type == "number":
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return False
        try:
            return math.isfinite(value)
        except OverflowError:
            return False
    if expected_type == "boolean":
        return type(value) is bool
    if expected_type == "object":
        return isinstance(value, dict)
    if expected_type == "array":
        return isinstance(value, list)
    if expected_type == "null":
        return value is None
    return False


@dataclass(frozen=True)
class ToolContract:
    """A deliberately small contract for one callable tool."""

    name: str
    handler: object
    input_schema: dict
    required_inputs: tuple
    output_type: str

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip():
            raise ToolContractError("tool name must be a non-empty string")
        if not callable(self.handler):
            raise ToolContractError("tool handler must be callable")
        if not isinstance(self.input_schema, dict):
            raise ToolContractError("input_schema must be a dictionary")

        normalized_schema = {}
        for field, field_type in self.input_schema.items():
            if not isinstance(field, str) or not field.strip():
                raise ToolContractError("input field names must be non-empty strings")
            if field_type not in SUPPORTED_TYPES:
                raise ToolContractError(
                    f"unsupported input type for '{field}': {field_type!r}"
                )
            normalized_schema[field] = field_type

        if not isinstance(self.required_inputs, (list, tuple)):
            raise ToolContractError("required_inputs must be a list or tuple")
        required = tuple(self.required_inputs)
        if any(not isinstance(field, str) or not field.strip() for field in required):
            raise ToolContractError("required input names must be non-empty strings")
        if len(required) != len(set(required)):
            raise ToolContractError("required_inputs cannot contain duplicates")

        unknown_required = set(required) - set(normalized_schema)
        if unknown_required:
            raise ToolContractError(
                f"required inputs are missing from input_schema: "
                f"{sorted(unknown_required)}"
            )

        if self.output_type not in SUPPORTED_TYPES:
            raise ToolContractError(
                f"unsupported output type: {self.output_type!r}"
            )

        object.__setattr__(self, "input_schema", normalized_schema)
        object.__setattr__(self, "required_inputs", required)


def validate_arguments(contract, arguments):
    """Validate arguments before a tool handler is allowed to execute."""
    if not isinstance(contract, ToolContract):
        raise ToolContractError("contract must be a ToolContract")
    if not isinstance(arguments, dict):
        raise ToolContractError("tool arguments must be a dictionary")

    missing = set(contract.required_inputs) - arguments.keys()
    if missing:
        raise ToolContractError(f"missing required inputs: {sorted(missing)}")

    unexpected = arguments.keys() - contract.input_schema.keys()
    if unexpected:
        raise ToolContractError(f"unexpected inputs: {sorted(unexpected)}")

    for field, value in arguments.items():
        expected_type = contract.input_schema[field]
        if not _matches_type(value, expected_type):
            raise ToolContractError(
                f"input '{field}' must have type '{expected_type}'"
            )


def validate_output(contract, output):
    """Validate a handler's returned value against its declared output type."""
    if not isinstance(contract, ToolContract):
        raise ToolContractError("contract must be a ToolContract")
    if not _matches_type(output, contract.output_type):
        raise ToolContractError(
            f"tool '{contract.name}' returned an invalid output; "
            f"expected type '{contract.output_type}'"
        )


class ToolRegistry:
    """An allowlist of named tools and their input/output contracts."""

    def __init__(self):
        self._contracts = {}

    def register(self, contract):
        if not isinstance(contract, ToolContract):
            raise ToolContractError("only ToolContract instances can be registered")
        if contract.name in self._contracts:
            raise ToolContractError(
                f"tool '{contract.name}' is already registered"
            )
        self._contracts[contract.name] = contract

    def invoke(self, tool_name, arguments):
        """Validate, invoke one registered handler, then validate its output."""
        if not isinstance(tool_name, str) or not tool_name.strip():
            raise ToolNotFoundError("tool name must be a non-empty string")
        contract = self._contracts.get(tool_name)
        if contract is None:
            raise ToolNotFoundError(f"tool '{tool_name}' is not registered")

        validate_arguments(contract, arguments)
        output = contract.handler(**arguments)
        validate_output(contract, output)
        return output

    def describe(self):
        """Return JSON-friendly metadata without exposing handler objects."""
        return [
            {
                "name": contract.name,
                "input_schema": dict(contract.input_schema),
                "required_inputs": list(contract.required_inputs),
                "output_type": contract.output_type,
            }
            for contract in sorted(
                self._contracts.values(),
                key=lambda item: item.name,
            )
        ]


def main():
    """Run a small deterministic registered-tool demonstration."""

    def add_numbers(left, right):
        return left + right

    registry = ToolRegistry()
    registry.register(
        ToolContract(
            name="add_numbers",
            handler=add_numbers,
            input_schema={"left": "integer", "right": "integer"},
            required_inputs=("left", "right"),
            output_type="integer",
        )
    )

    output = registry.invoke(
        "add_numbers",
        {"left": 12, "right": 30},
    )
    print(json.dumps(
        {
            "registered_tools": registry.describe(),
            "invoked_tool": "add_numbers",
            "result": output,
        },
        indent=2,
        sort_keys=True,
    ))


if __name__ == "__main__":
    main()
