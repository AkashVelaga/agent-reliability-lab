# Experiment 003: Agent Evaluation Framework

## Overview

This experiment introduces a basic evaluation framework for measuring the behavior of a simulated AI agent execution workflow.

Building an agent is not enough. Developers also need ways to determine whether it behaves as expected under different execution conditions.

This experiment explores that idea through predefined scenarios and measurable results.

**Important:** This is a deterministic evaluation prototype, not an evaluation of a production LLM-powered agent.

## Objectives

- Evaluate multiple execution scenarios.
- Compare expected and actual outcomes.
- Calculate evaluation pass rates.
- Calculate evaluation failure rates.
- Measure average execution attempts.
- Handle empty evaluation datasets.

## Evaluation Metrics

### 1. Evaluation Pass Rate

Measures the percentage of scenarios where actual behavior matches expected behavior.

Formula:

`(Passed Evaluations / Total Evaluations) × 100`

### 2. Evaluation Failure Rate

Measures the percentage of scenarios where actual behavior differs from expected behavior.

Formula:

`(Failed Evaluations / Total Evaluations) × 100`

### 3. Average Execution Attempts

Measures the average number of tool execution attempts across evaluated scenarios.

Formula:

`Total Execution Attempts / Total Scenarios`

### 4. Task Success Rate

Measures the percentage of tasks that actually completed successfully.

Formula:

`(Successful Tasks / Total Tasks) × 100`

Task success rate and evaluation pass rate are different metrics. An expected failure can still count as a passing evaluation.

## Architecture

```text
Evaluation Scenarios
        |
        v
   Scenario Runner
        |
        v
  Agent Execution
        |
        v
 Expected vs Actual
        |
        v
   Result Scoring
        |
        v
  Metric Calculation
        |
        v
 Evaluation Summary
```

## Files

| File | Purpose |
|---|---|
| evaluation.py | Evaluation runner and metric calculation |
| test_evaluation.py | Automated evaluation tests |

## Requirements

- Python 3.12 or compatible Python 3 version.
- No third-party dependencies.
- Experiment 002 must be available in the repository.

## Run the Experiment

From the repository root:

```bash
python experiments/03-agent-evaluation/evaluation.py
```

## Run Automated Tests

```bash
python -m unittest discover -s experiments/03-agent-evaluation -p "test_*.py" -v
```

## Understanding the Results

The initial experiment contains three predefined scenarios:

1. Immediate successful execution.
2. Successful execution after temporary failures.
3. Expected failure after retry exhaustion.

The evaluation checks whether actual behavior matches the expected outcome.

The initial three scenarios are a demonstration dataset, not a statistically representative benchmark.

## Current Limitations

- Uses simulated tool execution.
- Does not evaluate LLM reasoning quality.
- Contains only three predefined scenarios.
- Does not measure latency or token consumption.
- Does not test real-world API integrations.
- Does not provide statistical confidence intervals.

## Future Improvements

- Add larger evaluation datasets.
- Introduce randomized test scenarios.
- Measure execution latency.
- Evaluate tool-selection accuracy.
- Compare different agent implementations.
- Add structured execution traces.
- Explore LLM-based evaluation with human verification.

## Key Takeaway

Agent evaluation should focus on observable outcomes rather than assumptions about model intelligence.

A useful evaluation framework needs clearly defined scenarios, expected outcomes, reproducible execution, and measurable results.

---

Part of [Agent Reliability Lab](https://github.com/AkashVelaga/agent-reliability-lab).
