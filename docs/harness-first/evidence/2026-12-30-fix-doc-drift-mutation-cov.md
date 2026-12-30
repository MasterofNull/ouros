## Objective

Register the doc drift mutation test after #1148.

## Workflow/Session IDs

codex-20261230-074706-cvrmdz

## Delegation Decision

The delegate registered the existing test. The orchestrator owns integration.

## Commands Executed

`python3 scripts/testing/test-tier0d-gate-mutation.py` before and after the change.

## Validation Evidence

Baseline, exit 1

```
FAIL meta: check-doc-drift.sh: no mutation test (add Case entries here or name the covering test in COVERED_ELSEWHERE)
  FAILED: check-doc-drift.sh: no mutation test (add Case entries here or name the covering test in COVERED_ELSEWHERE) -- see above
gate-mutation: 57/58 passed, 0 skipped, 1 failed; 18 gates mutated here, 29 covered elsewhere
```

After registration, exit 0

```
gate-mutation: 58/58 passed, 0 skipped, 0 failed; 18 gates mutated here, 30 covered elsewhere
```

## Rollback Plan

Revert the mapping entry and rerun the mutation suite.

## Residual Risk

The coverage contract checks registration. The dedicated test runs separately.

## Hint Feedback

The failure message identified the registry to update.
