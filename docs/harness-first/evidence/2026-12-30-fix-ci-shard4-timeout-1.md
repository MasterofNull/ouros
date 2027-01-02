## Objective

Give the shard 4 sudo wildcard test 300 seconds and guard the budget and reason in tests-aq.

## Workflow/Session IDs

FIX-CI-SHARD4-TIMEOUT-1, codex-20261230-155921-lhd4to

## Delegation Decision

One delegated worker handled the manifest, regression test and evidence.

## Commands Executed

- `python3 -m py_compile scripts/testing/test-ci-shard4-timeout-budget.py`
- `python3 -m unittest scripts/testing/test-ci-shard4-timeout-budget.py`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`

## Validation Evidence

Run 52864702181 reached the 120s limit on a 2-core ubuntu-latest runner (wall=120.1s, rc=124).
Compilation passed. One unit test passed in 0.002s. Coverage passed with 967 declared and 88 exempt tests.

## Rollback Plan

Revert the timeout entry, both registrations and regression test together to restore the default budget.

## Residual Risk

The next CI run must confirm whether 300 seconds suffices. The timeout obscured the full runtime.

## Hint Feedback

The measured CI failure provided the basis for the override. The local hints supplied no runner timing.
