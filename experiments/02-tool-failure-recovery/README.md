# Experiment 002 — Tool Failure and Recovery

## Purpose

Simulate temporary tool failures and demonstrate a bounded retry controller. No external API is called.

## Behavior

- The simulated tool fails a configurable number of times.
- The retry controller retries only \`TemporaryToolError\`.
- \`max_retries\` counts retries after the initial attempt.
- Unexpected exceptions, such as programming errors, propagate immediately.
- Invalid retry and failure-count settings are rejected.

## Run

\`\`\`bash
python experiments/02-tool-failure-recovery/recovery_agent.py
\`\`\`

## Test

\`\`\`bash
python -m unittest discover -s experiments/02-tool-failure-recovery -p "test_*.py" -v
\`\`\`

## Retry semantics

A \`max_retries\` value of 3 permits one initial execution plus up to three retries, for a maximum of four attempts.

## Production considerations

Real systems must consider idempotency, request timeouts, exponential backoff, rate limits, retry budgets, and whether an error is safe to retry. This simulation does not implement those mechanisms.

## Limitations

Failures are deterministic and in-memory. There is no network call, backoff, persistence, asynchronous execution, or external-service integration.
