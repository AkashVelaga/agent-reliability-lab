# Experiment 001 — Reliable Task Agent

## Purpose

A deterministic, beginner-friendly example of routing a narrowly defined task to a restricted arithmetic tool.

This is not an LLM-powered or autonomous agent. The task router uses a fixed string prefix.

## Behavior

- Accepts tasks beginning with \`calculate:\`.
- Parses arithmetic using Python's AST.
- Supports addition, subtraction, multiplication, division, and unary plus/minus.
- Rejects unsupported syntax and division by zero.
- Limits expression length.

## Run

From the repository root:

\`\`\`bash
python experiments/01-reliable-task-agent/agent.py
\`\`\`

Example input:

\`\`\`text
calculate: 25 * 4
\`\`\`

## Test

\`\`\`bash
python -m unittest discover -s experiments/01-reliable-task-agent -p "test_*.py" -v
\`\`\`

## Limitations

This is a small deterministic demonstration. It is not a general-purpose expression engine, sandbox for arbitrary code, or LLM agent.
