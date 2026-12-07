# Contributing

Fixes and new controls are welcome. Keep changes small and reviewable.

## Adding or changing a control

1. Edit `controls/controls.yaml`. Use the next free ID in the right family (`SRC`, `GHA`, `GL`, `RUN`, `SEC`, `DEP`, `ART`, `MON`).
2. Every control needs `title`, `severity`, `platform`, `rationale`, `implement`, and `verify`.
3. `verify` must be something a reviewer can actually run or click through. "Ensure X is configured" is not a verify step.
4. Run the validator before you open a PR:

   ```bash
   pip install -r requirements.txt
   python scripts/validate_catalog.py
   python scripts/check_workflows.py tests/fixtures/good
   python scripts/run_fixture_tests.py
   ```

## Adding a workflow lint rule

- Add the rule to `scripts/check_workflows.py` with an ID that maps to a control.
- Add one failing fixture under `tests/fixtures/bad/` and list the expected finding in `tests/fixtures/expected.yaml`.
- Keep rules static. The checker reads your own workflow files. It does not call any API or touch other people's repositories.

## Scope

This repo is for people who own and run pipelines. Material that explains how to attack someone else's pipeline will not be merged.

## Style

Short sentences. Concrete steps. No marketing language. Do not use em dashes.
