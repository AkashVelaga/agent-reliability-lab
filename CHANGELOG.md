# Changelog

Notable project changes are recorded here. Entries describe changes actually included in the repository.

## Unreleased

### Added
- Experiment 005: safe retry policy with capped exponential backoff, proportional jitter, and idempotency safeguards.
- Tests for retry-policy validation, retry decisions, attempt budgets, deterministic backoff, and execution behavior.
- GitHub Actions coverage and a smoke test for the Experiment 005 CLI.

### Previous additions
- Experiment 004: deterministic structured execution-trace failure analysis.
- Explicit error-type classification and conservative retry guidance.
- Per-run recovery summaries and failure-category metrics.
- Sample JSON trace and automated validation/classification tests.
- GitHub Actions smoke test for the failure analyzer CLI.

### Fixed
- Consolidate the original experiments under a consistent `experiments/` directory.
- Correct Experiment 003's import path to the Experiment 002 implementation.
- Restore real unittest coverage for Experiment 003.
- Correct architecture and run instructions to match the repository.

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
