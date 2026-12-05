# Experiment 005 — Safe Retry Policy

## Purpose

This experiment adds an explicit retry policy on top of Experiment 004's failure categories. It demonstrates bounded exponential backoff, proportional jitter, attempt limits, and a guard against unsafe retries of side-effecting operations.

It is a local synchronous demonstration. It does not call external APIs or persist idempotency keys.

## Policy rules

A retry is allowed only when all of these are true:

1. The error type maps to a retryable category in Experiment 004.
2. The current attempt is below the configured total-attempt limit.
3. If the operation is side-effecting, the caller declares it idempotent and supplies a non-empty idempotency key.

Unknown errors default to non-retryable. The initial operation call counts as attempt 1; `max_attempts=4` means at most four total calls, not one call plus four retries.

## Backoff

The delay grows exponentially from the base delay, is capped at the maximum delay, and can include symmetric proportional jitter.

```text
raw delay = base delay × 2^(failed attempt - 1)
capped delay = min(raw delay, maximum delay)
jittered delay = capped delay × (1 ± jitter ratio)
```

The random input is injectable. Tests use a fixed value so they do not depend on randomness.

## Run the demonstration

From the repository root:

```bash
python experiments/05-safe-retry-policy/retry_policy.py
```

The demonstration injects a no-op sleep recorder, so it prints requested delays without waiting in real time.

## Run tests

```bash
python -m unittest discover -s experiments/05-safe-retry-policy -p "test_*.py" -v
```

## Safety notes

A timeout does not prove that a side-effecting request failed; the remote service may have completed it before the response was lost. A retry can duplicate the operation unless the remote service actually enforces the supplied idempotency key. This example only checks that the caller declares idempotency and passes a non-empty key; it does not verify server-side enforcement.

The policy's `retryable` result is guidance, not a universal guarantee that a retry is safe. Production systems also need operation-specific semantics, persistent idempotency records, deadlines, rate-limit handling, retry budgets, and observability.
