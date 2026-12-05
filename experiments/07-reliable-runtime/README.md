# Experiment 007 — Reliable Tool Execution Runtime

## Purpose

This experiment connects the earlier components into one local execution path:

1. The tool registry restricts invocation to explicitly registered tools and validates arguments/results.
2. The retry policy decides whether another attempt is allowed, using the failure category, total-attempt limit, and side-effect/idempotency guard.
3. Each attempt is recorded in the structured trace format.
4. The failure analyzer summarizes the recorded events and identifies whether the run recovered.

This is a deterministic synchronous demonstration, not a distributed agent runtime or production service.

## Execution flow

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
        +------ failure/success event
        |                |
        v                v
 Retry / Stop        Structured Trace
                         |
                         v
                   Failure Analyzer
                         |
                         v
                  Execution Report
```

## Run

From the repository root:

```bash
python experiments/07-reliable-runtime/reliable_runtime.py
```

The demonstration uses a simulated timeout followed by success. Sleep is injected as a no-op so it does not wait in real time.

## Test

```bash
python -m unittest discover -s experiments/07-reliable-runtime -p "test_*.py" -v
```

Tests cover transient recovery, validation and unknown errors, idempotency safeguards, unregistered tools, contract failures, trace metrics, and sensitive exception-message omission.

## Trace behavior

Each attempted invocation produces one event compatible with Experiment 004:

- `run_id`
- `tool`
- `attempt`
- `status`
- `error_type` for failures
- `duration_ms`

Raw exception messages are deliberately omitted by default because tool errors may contain credentials, identifiers, or other sensitive values.

## Limitations

- Execution is synchronous and in-process.
- The tool registry is not a sandbox.
- Trace events remain in memory; there is no persistent exporter.
- The retry policy cannot verify remote idempotency-key enforcement.
- The example uses simulated tools and errors, not real external services or LLM reasoning.
