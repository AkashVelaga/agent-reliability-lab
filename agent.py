
"""
Experiment 001: Reliable Task Agent

A beginner-friendly demonstration of:
- Task interpretation
- Tool selection
- Tool execution
- Input validation
- Error handling
"""

def calculator(expression):
    """Safely evaluate basic arithmetic expressions."""
    import ast
    import operator

    operations = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
    }

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in operations:
            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Div) and right == 0:
                raise ValueError("Division by zero is not allowed.")

            return operations[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp) and isinstance(
            node.op, (ast.UAdd, ast.USub)
        ):
            value = evaluate(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value

        raise ValueError("Unsupported arithmetic expression.")

    if not isinstance(expression, str) or not expression.strip():
        raise ValueError("Expression cannot be empty.")

    if len(expression) > 100:
        raise ValueError("Expression is too long.")

    try:
        tree = ast.parse(expression, mode="eval")
        return evaluate(tree)
    except (SyntaxError, ZeroDivisionError, TypeError, OverflowError):
        raise ValueError("Invalid arithmetic expression.") from None


def select_tool(task):
    """Choose a tool based on the requested task."""
    if task.startswith("calculate:"):
        return calculator

    return None


def run_agent(task):
    """Interpret a task, select a tool, and execute it."""
    print("\n[AGENT] Received task:", task)

    if not isinstance(task, str) or not task.strip():
        print("[ERROR] Task cannot be empty.")
        return

    tool = select_tool(task)

    if tool is None:
        print("[AGENT] No suitable tool found.")
        return

    print("[AGENT] Tool selected: Calculator")

    expression = task[len("calculate:"):].strip()

    try:
        result = tool(expression)
        print("[AGENT] Execution successful.")
        print("[RESULT]", result)

    except ValueError as error:
        print("[ERROR]", error)


if __name__ == "__main__":
    print("=== Agent Reliability Lab ===")
    print("Experiment 001: Reliable Task Agent")
    print("Example: calculate: 25 * 4")
    print("Type 'exit' to stop.")

    while True:
        user_task = input("\nEnter task: ").strip()

        if user_task.lower() == "exit":
            print("Agent stopped.")
            break

        run_agent(user_task)
