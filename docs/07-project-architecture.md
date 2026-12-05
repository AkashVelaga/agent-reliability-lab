# Agent Reliability Lab — Project Architecture

## 1. Project scope

Agent Reliability Lab is an educational project exploring reliability engineering concepts through deterministic Python simulations.

The repository currently contains three experiments:

1. A constrained task router and arithmetic tool.
2. A simulated unreliable tool with a bounded retry controller.
3. A scenario evaluator that validates inputs and compares expected outcomes with actual execution results.

These are learning prototypes, not an autonomous LLM agent or production service.

## 2. Repository architecture

\`\`\`text
Repository
├── docs/
│   ├── 01-agent-fundamentals.md
│   └── 07-project-architecture.md
├── experiments/
│   ├── 01-reliable-task-agent/
│   ├── 02-tool-failure-recovery/
│   └── 03-agent-evaluation/
└── .github/workflows/
    └── tests.yml
\`\`\`

Each experiment contains its implementation, tests, and a README describing its purpose and limitations.

## 3. Experiment responsibilities

### Experiment 001 — Reliable Task Agent

- Routes a narrow \`calculate:\` task to a calculator.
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

## 4. Data flow

\`\`\`text
Evaluation Scenario
       |
       v
Input Validation
       |
       v
Simulated Tool
       |
       v
Bounded Retry Controller
       |
       v
Actual Outcome
       |
       v
Expected vs Actual Comparison
       |
       v
Evaluation Metrics
\`\`\`

## 5. Continuous integration

GitHub Actions checks out the repository, sets up Python 3.12, and runs the three experiment test suites independently. A failure in any suite fails the workflow.

The workflow is a regression check for the tested deterministic behavior. It is not a security certification or production-readiness assessment.

## 6. Technology

| Technology | Purpose |
|---|---|
| Python | Experiment implementations |
| Python AST | Restricted arithmetic parsing |
| unittest | Automated tests |
| Git and GitHub | Version control and collaboration |
| GitHub Actions | Continuous integration |
| Markdown | Documentation |

No third-party Python packages are required by the current experiments.

## 7. Known limitations and future direction

The current project does not implement LLM reasoning, real API calls, persistent memory, distributed execution, tracing infrastructure, latency monitoring, or statistical benchmarking.

Future experiments may investigate structured execution traces, failure classification, idempotency, backoff policies, tool-selection evaluation, and carefully scoped LLM integrations. Such capabilities should be added with explicit tests and limitations.
