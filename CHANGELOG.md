# Changelog

Notable project changes are recorded here. Entries describe changes actually included in the repository.

## Unreleased

### Added
- Engineering case study summarizing the seven experiments, design decisions, current limitations, and verified CI evidence.

### Added
- Experiment 007: integrated registered-tool execution, safe retries, structured traces, and failure analysis.
- Cross-component tests for recovery, non-retryable failures, idempotency safeguards, and trace metrics.
- GitHub Actions coverage and a smoke test for the Experiment 007 CLI.

### Previous additions
- Experiment 006: explicit tool registry with input and output contract validation.
- Experiment 005: safe retry policy with capped exponential backoff, proportional jitter, and idempotency safeguards.
- Experiment 004: structured execution-trace failure analysis.
- Explicit error-type classification and conservative retry guidance.
- Per-run recovery summaries and failure-category metrics.

### Fixed
- Consolidate all experiments under a consistent `experiments/` directory.
- Correct Experiment 003's import path to the Experiment 002 implementation.
- Restore real unittest coverage for Experiment 003.
- Correct architecture and run instructions to match the repository.
- Classify tool-contract errors as validation failures and unregistered tool errors as not-found.

### Added (initial CI)
- GitHub Actions workflow for Python unittest suites.
- Python cache and environment exclusions in `.gitignore`.

## 0.1.0 — 2026-12-04

### Added
- Initial project documentation and objectives.
- Deterministic task execution example.
- Simulated tool failure and bounded retry example.
- Initial agent evaluation implementation and scenario-validation work.
- MIT license and contribution guidelines.

### Scope
- Educational deterministic prototypes; no LLM-powered agent or production service is implemented.
