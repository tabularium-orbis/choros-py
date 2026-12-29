# Contributing to choros-py

Report implementation bugs here. Send [source data corrections](https://github.com/tabularium-orbis/choros/issues/new?template=data_correction.yml)
upstream so all three libraries receive the fix.

## Pull requests

Keep changes focused and include regression tests for fixes. In a clean virtual environment, install the tools with `python -m pip install build ruff==0.17.7 mypy`. Run the tests against the installed wheel.

```sh
python generate.py --check
ruff format --check .
ruff check .
mypy --strict --exclude '_generated.*\.py$' src/choros
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests
```

## Commits and PR titles

Use [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/)
for the PR title and each non-merge commit. CI checks both. Write
`type(scope): description` with an optional lowercase scope. Add `!` before
the colon for a breaking change.

Use `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`,
`chore` or `revert`. Prefer the affected catalog or component as the scope.

- `feat(names): add localized country lookups`
- `fix(timezone): resolve legacy aliases`
- `chore(release): prepare the next release`

Fill in the PR template and report which checks you ran. Mark inapplicable
items as N/A and explain why.
