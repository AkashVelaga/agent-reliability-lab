# Experiment 006 — Tool Contracts and Registry

## Purpose

This experiment provides a small allowlisted tool registry. A caller can invoke only tools that have been explicitly registered, and each tool has a declared input schema and output type.

The registry validates inputs before calling the handler and validates the returned value before returning it to the caller.

This is a deliberately small contract system, not a full JSON Schema implementation, sandbox, permission system, or LLM tool-calling runtime.

## Supported value types

| Contract type | Accepted Python value |
|---|---|
| `string` | String |
| `integer` | Exact integer; booleans are rejected |
| `number` | Finite integer or float; booleans are rejected |
| `boolean` | Boolean |
| `object` | Dictionary |
| `array` | List |
| `null` | `None` |

A contract declares the permitted input field names, which fields are required, and one expected output type. Extra input fields are rejected.

## Example

A tool is registered with an explicit name and contract:

```python
contract = ToolContract(
    name="add_numbers",
    handler=add_numbers,
    input_schema={"left": "integer", "right": "integer"},
    required_inputs=("left", "right"),
    output_type="integer",
)
registry.register(contract)
result = registry.invoke("add_numbers", {"left": 12, "right": 30})
```

Invalid arguments are rejected before the handler runs. Unknown tool names and duplicate registrations are rejected. Handler exceptions are propagated as-is.

## Run

From the repository root:

```bash
python experiments/06-tool-contracts/tool_registry.py
```

## Test

```bash
python -m unittest discover -s experiments/06-tool-contracts -p "test_*.py" -v
```

## Security and design limits

- Registration is an allowlist, not an operating-system sandbox.
- The registry does not impose per-tool authorization or resource limits.
- The contract checks basic Python types only; it does not validate nested object properties or semantic constraints.
- The handler executes in the current Python process with the process's permissions.
- Output validation checks the top-level result type, not the correctness or safety of its contents.
