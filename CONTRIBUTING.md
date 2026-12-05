# Contributing

## Branches

- `main`: stable, reviewed snapshots.
- `develop`: integration branch.
- `feature/<short-task>`: one focused change per branch.

## Workflow

1. Open or select an issue with a clear acceptance criterion.
2. Create a feature branch from the latest `develop`.
3. Keep commits focused and use messages such as `feat(ocr): add confidence-aware output`.
4. Add or update tests and documentation.
5. Run `pytest -q` and `ruff check .`.
6. Open a pull request into `develop`; explain the change, tests and known limitations.

## Definition of Done

A task is complete only when:
- the implementation is present (not a placeholder);
- input validation and useful error messages are provided;
- relevant tests pass;
- configuration and documentation are updated;
- no dataset, private plate identifiers, credentials or large model weights are committed;
- research claims are supported by saved experiment evidence.

## Research changes

Never edit the held-out test set to improve a result. Record the manifest version/hash, commit, model checkpoint, configuration, random seed, environment and output path for every run. Do not hand-edit reported metrics.
