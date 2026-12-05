# Contributing

Thank you for considering a contribution to Agent Reliability Lab.

The project is an educational codebase exploring reliability practices through deterministic, reproducible Python experiments. Contributions should improve technical accuracy, testability, clarity, or the usefulness of an experiment.

## Before opening a pull request

1. Check existing issues and pull requests for related work.
2. Open an issue first for substantial changes so the proposed scope can be discussed.
3. Create a focused branch from `main`.
4. Keep changes small enough to review and explain.

## Code expectations

- Use the Python standard library unless a dependency is justified.
- Validate inputs at public function boundaries.
- Catch only errors the code can handle meaningfully.
- Do not silently retry programming errors.
- Keep simulated behavior clearly labelled as simulated.
- Add or update unit tests for behavior changes.
- Document assumptions, limitations, and reproducible commands.

## Run the tests

Use Python 3.12 or a compatible Python 3 release. From the repository root:

```bash
python -m unittest discover -s experiments/01-reliable-task-agent -p "test_*.py" -v
python -m unittest discover -s experiments/02-tool-failure-recovery -p "test_*.py" -v
python -m unittest discover -s experiments/03-agent-evaluation -p "test_*.py" -v
python -m unittest discover -s experiments/04-agent-failure-analysis -p "test_*.py" -v
python -m unittest discover -s experiments/05-safe-retry-policy -p "test_*.py" -v
python -m unittest discover -s experiments/06-tool-contracts -p "test_*.py" -v
python -m unittest discover -s experiments/07-reliable-runtime -p "test_*.py" -v
```

All suites should complete successfully before submitting a code change.

## Pull request checklist

- [ ] The change has a clear purpose and limited scope.
- [ ] Tests were added or updated where appropriate.
- [ ] All experiment test commands pass.
- [ ] Documentation reflects actual behavior.
- [ ] No credentials, tokens, personal data, or generated cache files are included.
- [ ] Limitations and non-production status are not overstated.

Be respectful in reviews and focus feedback on observable code behavior.
