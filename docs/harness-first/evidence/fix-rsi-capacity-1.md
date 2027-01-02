## Objective
Reduce duplicate RSI incidents and allow explicit recovery at capacity.

## Workflow/Session IDs
FIX-RSI-CAPACITY-1, codex-20261230-173945-9m9x8w.

## Delegation Decision
One bounded headless implementation with isolated test ledgers.

## Commands Executed
- python3 scripts/testing/test-notify-rsi-watch-and-sandbox.py
- python3 scripts/testing/test-rsi-sweep.py
- bash scripts/governance/tier0.d/check-ci-test-coverage.sh
- scripts/governance/check-script-header-standards.sh --base origin/main --head HEAD

## Validation Evidence
Both suites passed including 62 sweep tests and the 1000 incident limit. Coverage passed. The precommit header comparison found no target scripts.

## Rollback Plan
Revert the slice and retain archive snapshots for reconciliation.

## Residual Risk
A failed ledger replacement can leave duplicate archive snapshots on retry. Preview stale selection with --dry-run before recovery.

## Hint Feedback
Use stable source paths and normalize report text while retaining event fingerprints for cursor tracking.
