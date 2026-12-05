# Experiment 004 — Agent Failure Analysis

## Purpose

This experiment analyzes structured tool-execution traces. It classifies recorded failures, applies a conservative retry-guidance policy, and summarizes whether a run recovered or ended with a failure.

This is a deterministic trace-analysis utility. It does not call tools, infer root causes from natural-language messages, or evaluate a real LLM agent.

## Failure categories

Classification is based on explicit `error_type` identifiers and a documented alias table.

| Category | Typical identifiers | Retry guidance |
|---|---|---|
| Timeout | `TimeoutError`, `ReadTimeout`, `504` | Potentially retry; first check outcome and idempotency |
| Transient | `ConnectionError`, `503`, `TemporaryToolError` | Bounded retry with backoff where safe |
| Rate limit | `RateLimitError`, `429` | Respect `Retry-After` and use bounded backoff |
| Validation | `ValidationError`, `400` | Correct the request; do not repeat unchanged input |
| Authentication | `Unauthorized`, `401` | Verify/refresh credentials securely |
| Permission | `PermissionError`, `403` | Verify identity, scopes, and policy |
| Not found | `NotFoundError`, `404` | Verify the resource identifier |
| Conflict | `ConflictError`, `409` | Re-read state and resolve the conflict |
| Unknown | Any unrecognized identifier | Do not automatically retry |

Unknown failures default to non-retryable. Free-text messages are retained only as trace context; they do not influence classification.

## Trace schema

Each event is a JSON object with:

- `run_id`: non-empty identifier for one logical tool operation.
- `tool`: non-empty tool name. A run cannot change tools.
- `attempt`: positive integer, starting at 1 and increasing by one per run.
- `status`: `success` or `failure`.
- `error_type`: required for failures and omitted for successes.
- `message`: optional sanitized diagnostic text.
- `duration_ms`: optional finite non-negative number.

A run ends at its first success event. Events after success, missing attempts, repeated attempts, and invalid fields are rejected. The full trace is validated before aggregation.

## Run the sample

From the repository root:

```bash
python experiments/04-agent-failure-analysis/failure_analyzer.py
```

Pass a different JSON file as the optional first argument:

```bash
python experiments/04-agent-failure-analysis/failure_analyzer.py path/to/trace.json
```

The analyzer prints a JSON report containing run/event counts, failure-category counts, retry guidance, recovery outcomes, and average attempts.

## Run tests

```bash
python -m unittest discover -s experiments/04-agent-failure-analysis -p "test_*.py" -v
```

## Important interpretation limits

- A run ending in failure means the final event in the supplied trace is a failure. It does not prove that a configured retry budget was exhausted; the trace could be incomplete.
- A retryable classification is guidance, not permission to retry blindly. Operations with side effects require idempotency protection and outcome checks.
- The mapping is explicit and intentionally conservative. Vendor-specific error names may need a reviewed alias.
- This experiment does not establish a statistical benchmark, a definitive root cause, or production readiness.
