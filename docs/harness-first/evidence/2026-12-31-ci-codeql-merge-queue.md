## Objective

Run Analyze (python) on merge groups for ruleset 28629929.

## Workflow/Session IDs

CodeQL / analyze · CI-CODEQL-MERGE-QUEUE-1 · codex-20261231-151819-dd6sk7

## Delegation Decision

The delegate owns the workflow, contract test, CI registration and evidence. The orchestrator owns integration.

## Commands Executed

```sh
python3 -m py_compile scripts/testing/test-codeql-workflow.py
python3 scripts/testing/test-codeql-workflow.py
python3 -m json.tool config/ci-checks.json >/dev/null
```

## Validation Evidence

All three exited 0. Contract test output

```
PASS: CodeQL triggers, Python check name, permissions and three SHA pins
```

## Rollback Plan

Revert the integrated change after confirming another provider supplies the required merge queue check.

## Residual Risk

GitHub check publication and ruleset matching require a live merge group. The local test checks exact lines and can fail on formatting changes.

## Hint Feedback

Check the merge_group event explicitly when testing required checks.
