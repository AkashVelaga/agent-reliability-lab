# Experiment 003 — Agent Evaluation

## Purpose

This experiment evaluates a deterministic simulated tool workflow against predefined scenarios. It checks whether actual execution behavior matches the expected outcome and reports separate evaluation and task metrics.

**This is not an LLM benchmark.** The tool is simulated, the scenarios are hand-authored, and the dataset is intentionally small.

## Metrics

- **Evaluation pass rate:** percentage of scenarios where actual behavior matched the expected outcome.
- **Evaluation failure rate:** percentage of scenarios where actual behavior differed from the expected outcome.
- **Task success rate:** percentage of scenarios where the simulated task actually succeeded.
- **Task failure rate:** percentage of scenarios where the simulated task failed.
- **Average attempts:** mean number of tool execution attempts per scenario.

An expected failure can be a correct evaluation result. Therefore, evaluation pass rate and task success rate are not interchangeable.

## Input validation

All scenarios are validated before any tool is executed. Each scenario must be a dictionary containing:

- \`name\`: non-empty string.
- \`failures_before_success\`: non-negative integer.
- \`max_retries\`: non-negative integer.
- \`expected_success\`: boolean.

Booleans are rejected for integer fields even though Python treats \`bool\` as a subclass of \`int\`.

## Run

From the repository root:

\`\`\`bash
python experiments/03-agent-evaluation/evaluation.py
\`\`\`

## Test

\`\`\`bash
python -m unittest discover -s experiments/03-agent-evaluation -p "test_*.py" -v
\`\`\`

The tests cover valid input, malformed scenarios, validation before tool execution, metric separation, and empty datasets.

## Limitations

- Tool behavior is simulated; no external services are called.
- There is no LLM reasoning or evaluation.
- The example dataset is not statistically representative.
- There are no latency, token-cost, or confidence-interval metrics.
