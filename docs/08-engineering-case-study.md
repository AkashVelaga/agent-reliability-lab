# Engineering Case Study — Agent Reliability Lab

## Project summary

Agent Reliability Lab is a public, standard-library Python learning project that explores selected reliability practices through deterministic experiments. Its purpose is to make execution failures, retry behavior, evaluation, tool contracts, and trace analysis observable and testable.

**Important scope note:** the current repository does not implement an autonomous LLM agent, a production orchestration service, or a benchmark of model reasoning. The examples use deterministic local handlers and simulated failures.

Repository: https://github.com/AkashVelaga/agent-reliability-lab

## The engineering problem addressed

An introductory tool-using workflow can appear successful while hiding important failure modes:

- Invalid inputs may reach a handler.
- A transient error may be retried without a finite budget.
- A permanent error may be retried needlessly.
- A scenario evaluator may report expected failures as successful evaluations without distinguishing task success.
- A malformed or incomplete trace may produce misleading analysis.
- A retry after a timeout may repeat a side effect unless idempotency is considered.
- A tool interface may accept unexpected arguments or return an unexpected type.
- Separate reliability components may work alone but fail when combined.

The project addresses these points incrementally, with a separate experiment and automated tests for each capability.

## Implemented experiments

| Experiment | Capability | Engineering concern |
|---|---|---|
| 001 — Reliable Task Agent | Deterministic task routing and restricted arithmetic | Input validation and constrained execution |
| 002 — Tool Failure Recovery | Simulated transient failures and bounded retries | Retry limits and exception classification |
| 003 — Agent Evaluation | Scenario validation and expected/actual outcome comparison | Evaluation correctness and metric interpretation |
| 004 — Agent Failure Analysis | Structured trace validation and explicit error categorization | Observability and conservative failure handling |
| 005 — Safe Retry Policy | Capped exponential backoff, jitter, attempt budgets, idempotency guard | Avoiding unsafe or wasteful retries |
| 006 — Tool Contracts | Explicit tool allowlist with input/output type validation | Contract enforcement before and after execution |
| 007 — Reliable Runtime | Integrates tool registry, retry policy, trace generation, and analysis | End-to-end reliability behavior |

## Integrated execution flow

```text
Tool name + arguments
        |
        v
Explicit tool registry
        |
        v
Input contract validation
        |
        v
Retry policy and safety checks
        |
        v
Tool handler attempt
        |
        +------> structured event for each attempt
                         |
                         v
                  Failure analysis
                         |
                         v
                 Execution report
```

Experiment 007 demonstrates this flow locally. Its trace events omit raw exception messages by default, reducing the chance that a secret embedded in an exception is copied into the trace.

## Verification evidence

The default branch's post-merge GitHub Actions run on **5 December 2026** completed successfully:

- [Python Tests — main branch run](https://github.com/AkashVelaga/agent-reliability-lab/actions/runs/47489472675)
- Python 3.12 CI environment.
- All seven experiment test suites passed.
- Four command-line smoke tests passed.

| Suite | Tests passed |
|---|---:|
| Experiment 001 | 9 |
| Experiment 002 | 10 |
| Experiment 003 | 11 |
| Experiment 004 | 24 |
| Experiment 005 | 26 |
| Experiment 006 | 26 |
| Experiment 007 | 10 |
| **Total** | **116** |

The test counts above are from the workflow logs for the default-branch run. They are not a coverage percentage or a claim that every possible input has been tested.

## Engineering decisions and lessons

### 1. Separate expected behavior from task success

An evaluation scenario can pass because the implementation behaved as expected, even when the task itself was expected to fail. Experiment 003 therefore reports evaluation pass rate separately from actual task success rate.

### 2. Treat unknown failures conservatively

Experiment 004 classifies failures from explicit error-type identifiers. Unknown identifiers are not automatically retryable. Free-text messages are retained as optional trace context but do not determine the classification.

### 3. Count the initial call in the attempt budget

Experiment 005 defines `max_attempts` as the maximum number of total operation calls, including the first call. The tests cover this boundary to avoid the common ambiguity between retries and attempts.

### 4. A retryable error is not necessarily safe to repeat

A timeout does not prove that a side-effecting request failed. The remote service may have completed the operation before the response was lost. Experiment 005 therefore requires an idempotency declaration and a non-empty key before retrying side-effecting operations. This local example checks caller-provided metadata; it cannot verify that a remote service durably enforces the key.

### 5. Validate before invoking handlers

Experiment 006 rejects unknown tool names, missing required fields, unexpected fields, and mismatched basic types before calling a handler. It validates the top-level output type after the handler returns.

### 6. Test components together

Experiment 007 checks that the tool registry, retry policy, and trace analyzer work in one execution path. The cross-component tests cover recovery, permanent errors, unknown tools, contract failures, idempotency safeguards, and trace output.

## What this project does not claim

- It does not use an LLM to reason or choose tools.
- It does not call a real external API.
- It does not provide a production sandbox or permission framework.
- It does not persist traces or idempotency records.
- It does not implement distributed retry coordination.
- It does not establish statistical performance or reliability guarantees.
- A passing unit-test suite is not a production-readiness or security certification.

## Reproducibility

Requirements: Python 3.12 or a compatible Python 3 release. No third-party Python packages are required by the current experiments.

Run all test suites from the repository root:

```bash
python -m unittest discover -s experiments/01-reliable-task-agent -p "test_*.py" -v
python -m unittest discover -s experiments/02-tool-failure-recovery -p "test_*.py" -v
python -m unittest discover -s experiments/03-agent-evaluation -p "test_*.py" -v
python -m unittest discover -s experiments/04-agent-failure-analysis -p "test_*.py" -v
python -m unittest discover -s experiments/05-safe-retry-policy -p "test_*.py" -v
python -m unittest discover -s experiments/06-tool-contracts -p "test_*.py" -v
python -m unittest discover -s experiments/07-reliable-runtime -p "test_*.py" -v
```

Or rely on the same suites and CLI smoke tests in [GitHub Actions](https://github.com/AkashVelaga/agent-reliability-lab/actions/workflows/tests.yml).

## Development transparency

AI assistance was used during parts of the implementation and documentation process. The repository's claims are limited to the code and test evidence that can be inspected and rerun. Anyone presenting or extending the project should be able to explain the retry semantics, validation rules, failure classifications, and limitations—not just point to a passing badge.
