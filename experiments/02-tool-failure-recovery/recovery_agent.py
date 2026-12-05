"""Experiment 002: deterministic tool failure and bounded retry simulation."""


class TemporaryToolError(Exception):
    """Raised when the simulated tool encounters a transient failure."""


def unreliable_tool(failures_before_success=2):
    """Return a tool that fails a fixed number of times, then succeeds."""
    if type(failures_before_success) is not int or failures_before_success < 0:
        raise ValueError("failures_before_success must be a non-negative integer")

    attempts = {"count": 0}

    def execute():
        attempts["count"] += 1
        if attempts["count"] <= failures_before_success:
            raise TemporaryToolError("Simulated temporary failure")
        return "Tool executed successfully"

    return execute


def execute_with_retry(tool, max_retries=3):
    """Execute a callable, retrying only TemporaryToolError.

    max_retries counts retries after the initial attempt. Therefore, the
    maximum number of executions is max_retries + 1.
    """
    if not callable(tool):
        raise ValueError("tool must be callable")
    if type(max_retries) is not int or max_retries < 0:
        raise ValueError("max_retries must be a non-negative integer")

    attempts = 0
    while attempts <= max_retries:
        attempts += 1
        try:
            return {
                "success": True,
                "attempts": attempts,
                "result": tool(),
            }
        except TemporaryToolError as error:
            print(f"[WARNING] Attempt {attempts} failed: {error}")

    return {
        "success": False,
        "attempts": attempts,
        "result": None,
    }


if __name__ == "__main__":
    print("=== Agent Reliability Lab ===")
    print("Experiment 002: Tool Failure and Recovery")
    simulated_tool = unreliable_tool(failures_before_success=2)
    print(execute_with_retry(simulated_tool, max_retries=3))
