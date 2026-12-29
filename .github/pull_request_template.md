## Summary

<!-- Describe what this PR changes and why. -->

## Checklist

- [ ] PR title and non-merge commits follow [Conventional Commits](https://github.com/tabularium-orbis/choros/blob/main/CONTRIBUTING.md#commits-and-pr-titles)
- [ ] `python generate.py --check` passes
- [ ] `ruff format --check .` passes
- [ ] `ruff check .` passes
- [ ] `mypy --strict --exclude '_generated.*\.py$' src/choros` passes
- [ ] `python -m build` passes
- [ ] `python -m pip install dist/*.whl` passes
- [ ] `python -m unittest discover -s tests` passes
- [ ] Added or updated unit tests for new or changed behavior
