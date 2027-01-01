## Objective

Share the ledger directory across dispatch and requeue. Check admission before charging estimates and retain stalled execution history.

Respect dispatch retry limits, check admission before daily reservation and reset incident accounting on approved requeue.

## Workflow/Session IDs

FRONTIER-CIRCUIT-BREAKER-1

## Delegation Decision

Bounded offline regression checks.

## Commands Executed

- python3 scripts/testing/test-rsi-circuit-breaker.py
- python3 scripts/testing/test-rsi-requeue.py

## Validation Evidence

The breaker suite passed 6 tests and the requeue suite passed 4. The breaker suite exercises retry overrides, incident directory isolation and requeue of an open circuit.

## Rollback Plan

Revert the follow-up commit.

## Residual Risk

Dispatch warns and proceeds when breaker state or configuration is invalid. Requeue skips incidents whose reset fails.

## Hint Feedback

Use the incident file parent when runtime and state directories are unset.
