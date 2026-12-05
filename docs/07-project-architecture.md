# Agent Reliability Lab — Project Architecture

## 1. Project scope

Agent Reliability Lab is an educational project exploring reliability engineering concepts through deterministic Python simulations and analysis of structured trace data.

The repository currently contains seven experiments:

1. A constrained task router and arithmetic tool.
2. A simulated unreliable tool with a bounded retry controller.
3. A scenario evaluator that validates inputs and compares expected outcomes with actual execution results.
4. A structured trace analyzer that classifies failures and summarizes recovery outcomes.
5. A safe retry policy that combines failure classification, attempt limits, backoff, jitter, and an idempotency guard.
6. An allowlisted tool registry that validates inputs and outputs against declared contracts.
7. An integrated runtime that combines the tool registry, retry policy, structured trace generation, and trace analysis.

These are learning prototypes, not an autonomous LLM agent or production service.

## 2. Repository architecture

```text
Repository
├── docs/
│   ├── 01-agent-fundamentals.md
│   └── 07-project-architecture.md
├── experiments/
│   ├── 01-reliable-task-agent/
│   ├── 02-tool-failure-recovery/
│   ├── 03-agent-evaluation/
│   ├── 04-agent-failure-analysis/
│   ├── 05-safe-retry-policy/
│   ├── 06-tool-contracts/
│   └── 07-reliable-runtime/
└── .github/workflows/
    └── tests.yml
```

Each experiment contains its implementation, tests, and a README describing its purpose and limitations.

## 3. Experiment responsibilities

### Experiment 001 — Reliable Task Agent

- Routes a narrow `calculate:` task to a calculator.
- Parses arithmetic with Python's AST.
- Allows only an explicit set of operators.
- Rejects unsupported expressions and division by zero.

### Experiment 002 — Tool Failure Recovery

- Produces deterministic temporary failures for repeatable tests.
- Retries only the designated temporary exception.
- Enforces a maximum number of retries.
- Propagates unexpected exceptions.

### Experiment 003 — Agent Evaluation

- Validates all scenario inputs before execution.
- Runs the Experiment 002 simulation for each scenario.
- Compares actual success with the expected outcome.
- Reports evaluation pass/failure rates, task success/failure rates, and average attempts.

### Experiment 004 — Agent Failure Analysis

- Validates structured execution events before aggregation.
- Classifies explicit error-type identifiers using a documented alias map.
- Provides conservative retry guidance; unknown errors are not automatically retryable.
- Summarizes recovered runs, runs whose final recorded event is a failure, category counts, and attempt metrics.
- Does not infer root causes from free-text messages.

### Experiment 005 — Safe Retry Policy

- Uses Experiment 004's error classification.
- Counts the initial call in the total-attempt limit.
- Calculates capped exponential backoff with injectable proportional jitter.
- Blocks retries for non-retryable and unknown errors.
- Requires an idempotency declaration and key before retrying side-effecting operations.
- Injects sleep and randomness for deterministic unit tests.

### Experiment 006 — Tool Contracts

- Registers tools by explicit name in an allowlist.
- Validates required arguments, unexpected fields, and basic value types.
- Rejects invalid inputs before the handler executes.
- Validates the top-level output type.
- Propagates handler exceptions rather than disguising them as contract violations.

### Experiment 007 — Reliable Runtime

- Invokes tools only through the registered tool registry.
- Applies the safe retry policy to each invocation.
- Records each attempt in the Experiment 004 trace format.
- Omits raw exception messages by default to reduce accidental secret leakage.
- Analyzes the generated trace and reports recovery metrics.

## 4. Data flow

```text
Tool Name + Arguments
        |
        v
   Tool Registry
        |
        v
  Contract Validation
        |
        v
  Retry Policy Wrapper
        |
        v
  Tool Handler Attempt
        |
        +------ attempt event
        |              |
        v              v
 Retry / Stop     Structured Trace
                         |
                         v
                   Failure Analyzer
                         |
                         v
                  Execution Report
```

## 5. Continuous integration

GitHub Actions checks out the repository, sets up Python 3.12, and runs the seven experiment test suites independently. It also smoke-tests the sample CLIs for Experiments 004–007. A failure in any step fails the workflow.

The workflow is a regression check for tested deterministic behavior. It is not a security certification or production-readiness assessment.

## 6. Technology

| Technology | Purpose |
|---|---|
| Python | Experiment implementations |
| Python AST | Restricted arithmetic parsing |
| unittest | Automated tests |
| JSON | Structured trace input and analysis output |
| Git and GitHub | Version control and collaboration |
| GitHub Actions | Continuous integration |
| Markdown | Documentation |

No third-party Python packages are required by the current experiments.

## 7. Known limitations and future direction

The current project does not implement LLM reasoning, real API calls, persistent memory, distributed execution, persistent idempotency storage, production tracing, latency monitoring, or statistical benchmarking.

Failure categories are selected from explicit error identifiers. The safe retry example checks caller-provided idempotency metadata but cannot verify remote server-side enforcement.

The tool registry is an educational allowlist and contract checker. It is not an operating-system sandbox, permission framework, full JSON Schema implementation, or protection against a malicious handler.

The integrated runtime is synchronous and in-memory. It has no persistent trace exporter, cross-process coordination, durable replay, or production telemetry backend. Raw exception messages are omitted from trace events by default.

Future experiments may investigate tool-selection evaluation, structured telemetry, and carefully scoped LLM integrations. Such capabilities should be added with explicit tests and limitations.
