
"""
Experiment 002: Tool Failure and Recovery

Demonstrates:
- Simulated temporary failures
- Retry handling
- Maximum retry limits
- Execution attempt tracking
"""

class TemporaryToolError(Exception):
    """Represents a temporary tool failure."""
    pass


def unreliable_tool(failures_before_success=2):
    """Simulates a tool that fails temporarily."""

    attempts = {"count": 0}

    def execute():
        attempts["count"] += 1

        if attempts["count"] <= failures_before_success:
            raise TemporaryToolError("Simulated temporary failure")

        return "Tool executed successfully"

    return execute


def execute_with_retry(tool, max_retries=3):
    """Execute a tool with a controlled retry limit."""

    if type(max_retries) is not int or max_retries < 0:
        raise ValueError("max_retries must be a non-negative integer")

    attempts = 0

    while attempts <= max_retries:
        attempts += 1

        try:
            result = tool()

            return {
                "success": True,
                "attempts": attempts,
                "result": result
            }

        except TemporaryToolError as error:
            print(f"[WARNING] Attempt {attempts} failed: {error}")

    return {
        "success": False,
        "attempts": attempts,
        "result": None
    }


if __name__ == "__main__":

    print("=== Agent Reliability Lab ===")
    print("Experiment 002: Tool Failure and Recovery")

    tool = unreliable_tool(failures_before_success=2)

    result = execute_with_retry(tool, max_retries=3)

    print("\nFinal Result:")
    print(result)
