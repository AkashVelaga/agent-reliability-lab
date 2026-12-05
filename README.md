# Agent Reliability Lab

**An open-source learning and experimentation project about the engineering practices that make AI agent workflows more reliable.**

[![Python Tests](https://github.com/AkashVelaga/agent-reliability-lab/actions/workflows/tests.yml/badge.svg)](https://github.com/AkashVelaga/agent-reliability-lab/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/)

## What this project is

Agent Reliability Lab explores reliability concepts through small, deterministic Python experiments and technical notes. The current experiments demonstrate constrained tool execution, bounded retries, scenario-based evaluation, structured failure-trace analysis, safe retry policy decisions, tool contract validation, and an integrated execution path.

**Scope and honesty:** the current implementations are educational simulations and analysis utilities. They are not autonomous LLM agents, production infrastructure, or benchmarks of model reasoning. The repository documents those limits rather than implying capabilities it does not have.

## Experiments

| Experiment | What it demonstrates | Main topics |
|---|---|---|
| [001 — Reliable Task Agent](experiments/01-reliable-task-agent/README.md) | A deterministic task router and restricted arithmetic tool | Input validation, constrained execution, error handling |
| [002 — Tool Failure Recovery](experiments/02-tool-failure-recovery/README.md) | A simulated unreliable tool and bounded retry controller | Retry budgets, transient errors, unexpected error propagation |
| [003 — Agent Evaluation](experiments/03-agent-evaluation/README.md) | Scenario validation and outcome/metric calculation | Expected vs actual behavior, task success, evaluation pass rate |
| [004 — Agent Failure Analysis](experiments/04-agent-failure-analysis/README.md) | Classification and aggregation of structured execution traces | Failure categories, conservative retry guidance, recovery outcomes |
| [005 — Safe Retry Policy](experiments/05-safe-retry-policy/README.md) | A testable retry policy with backoff and idempotency safeguards | Attempt budgets, jitter, side-effect safety |
| [006 — Tool Contracts](experiments/06-tool-contracts/README.md) | An allowlisted registry with input and output contract validation | Tool registration, argument validation, output validation |
| [007 — Reliable Runtime](experiments/07-reliable-runtime/README.md) | An integrated registered-tool, retry, and trace-analysis execution path | End-to-end reliability flow, recovery reporting, trace hygiene |

## Quick start

Requirements: Python 3.12 or a compatible Python 3 release. The experiments use only the Python standard library.

Run an experiment from the repository root:

```bash
python experiments/01-reliable-task-agent/agent.py
python experiments/02-tool-failure-recovery/recovery_agent.py
python experiments/03-agent-evaluation/evaluation.py
python experiments/04-agent-failure-analysis/failure_analyzer.py
python experiments/05-safe-retry-policy/retry_policy.py
python experiments/06-tool-contracts/tool_registry.py
python experiments/07-reliable-runtime/reliable_runtime.py
```

Run the test suites:

```bash
python -m unittest discover -s experiments/01-reliable-task-agent -p "test_*.py" -v
python -m unittest discover -s experiments/02-tool-failure-recovery -p "test_*.py" -v
python -m unittest discover -s experiments/03-agent-evaluation -p "test_*.py" -v
python -m unittest discover -s experiments/04-agent-failure-analysis -p "test_*.py" -v
python -m unittest discover -s experiments/05-safe-retry-policy -p "test_*.py" -v
python -m unittest discover -s experiments/06-tool-contracts -p "test_*.py" -v
python -m unittest discover -s experiments/07-reliable-runtime -p "test_*.py" -v
```

GitHub Actions runs all seven test suites and smoke-tests the four CLI demonstrations on pushes to `main` and pull requests targeting `main`.

## Repository layout

```text
agent-reliability-lab/
├── .github/
│   └── workflows/
│       └── tests.yml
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
├── .gitignore
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

## Reliability concepts explored

- Validate inputs before running work.
- Restrict tools to explicitly supported operations.
- Retry only known transient failures, with a finite retry budget.
- Separate **evaluation pass rate** from **task success rate**.
- Classify structured failure traces using explicit error identifiers; treat unknown failures conservatively.
- Apply backoff and attempt limits, and guard retries of side-effecting calls with idempotency requirements.
- Register tools using an explicit allowlist and validate inputs and outputs.
- Connect tool invocation, retry policy, and trace analysis into a single deterministic execution path.

## Current limitations

- Tool failures are simulated; no external services are called.
- The task agent uses deterministic routing, not an LLM.
- The evaluation dataset is small and hand-authored.
- Failure-analysis categories are based on explicit alias mappings, not inferred root causes.
- The safe retry example cannot verify remote server-side idempotency-key enforcement.
- The tool registry is not a sandbox, permission system, full JSON Schema implementation, or LLM tool-calling runtime.
- The integrated runtime is synchronous, in-memory, and single-process.
- There is no distributed retry coordination, persistent memory, production tracing backend, or monitoring system.
- Passing unit tests demonstrates behavior for the tested cases; it does not establish production readiness.

## Project documentation

- [Agent fundamentals](docs/01-agent-fundamentals.md)
- [Project architecture](docs/07-project-architecture.md)
- [Engineering case study and CI evidence](docs/08-engineering-case-study.md)
- [Contribution guidelines](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)

## Contributing

Issues and pull requests are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md), explain the problem a change addresses, and include tests for behavior changes.

## Maintainer

**Akash Velaga** · [@AkashVelaga](https://github.com/AkashVelaga)

---

This project is maintained as a public learning record. Features, results, and limitations are documented as implemented.
