## Objective

Flag public surface changes that lack accompanying documentation.

## Workflow/Session IDs

MF-2 / DOC-DRIFT-1 / codex-20261229-110102-yvl4qj

## Delegation Decision

The delegated slice covers the gate, tests and evidence. The orchestrator owns integration.

## Commands Executed

- `bash -n scripts/governance/tier0.d/check-doc-drift.sh`
- `python3 scripts/testing/test-check-doc-drift.py`
- `python3 -m py_compile scripts/testing/test-check-doc-drift.py`
- `ruff check scripts/testing/test-check-doc-drift.py`
- `basedpyright scripts/testing/test-check-doc-drift.py`
- `time scripts/governance/tier0.d/check-doc-drift.sh --pre-commit`

## Validation Evidence

```text
$ python3 scripts/testing/test-check-doc-drift.py
......
----------------------------------------------------------------------
Ran 6 tests in 0.046s

OK
```

Before the fix (rc=2)

```text
$ bash <(git show 49aef1fdb:scripts/governance/tier0.d/check-doc-drift.sh) --pre-deploy
Unknown argument: --pre-deploy
```

## Rollback Plan

Revert the integrated slice or select warning mode to keep diagnostics advisory.

## Residual Risk

A qualifying path can cover unrelated changes. The gate checks path presence and added marker lines. Commit text requires the caller to supply DOC_DRIFT_COMMIT_MESSAGE.

## Hint Feedback

Use --files for repeatable tests and --staged for index-only checks.
