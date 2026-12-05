# Changelog

Notable project changes are recorded here. Entries describe changes actually included in the repository.

## Unreleased

### Fixed
- Consolidate the three experiments under a consistent \`experiments/\` directory.
- Correct Experiment 003's import path to the Experiment 002 implementation.
- Restore real unittest coverage for Experiment 003 instead of duplicating its implementation in the test file.
- Correct architecture and run instructions to match the repository.

### Added
- GitHub Actions workflow for the three Python unittest suites.
- Python cache and environment exclusions in \`.gitignore\`.

## 0.1.0 — 2026-12-04

### Added
- Initial project documentation and objectives.
- Deterministic task execution example.
- Simulated tool failure and bounded retry example.
- Initial agent evaluation implementation and scenario-validation work.
- MIT license and contribution guidelines.

### Scope
- Educational deterministic prototypes; no LLM-powered agent or production service is implemented.
