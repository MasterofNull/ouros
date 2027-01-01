## Objective
Record packaged CLI usage under the configured repository and recognize promoted commands.

## Workflow/Session IDs
FIX-USAGE-TELEMETRY-OUROS-1

## Delegation Decision
One bounded implementation with independent review pending.

## Commands Executed
python3 scripts/testing/test-aq-usage-logging.py

## Validation Evidence
Before the fix the shell fixture stopped with `AssertionError: aq-fakesh: missing OUROS_REPO_ROOT ledger`.
After the fix both wrapped fixtures appended to the configured ledger and the audit recognized ouros-memory for aq-memory.

## Rollback Plan
Revert the slice commit.

## Residual Risk
The temporary fixture uses restricted directory permissions. Installed packages require separate validation.

## Hint Feedback
Locate shell hooks by AQ_USAGE_LEDGER in aq-shim.sh.
