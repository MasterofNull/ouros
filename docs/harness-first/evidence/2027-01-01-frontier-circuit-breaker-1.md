## Objective

Limit consecutive failed RSI remediations and cumulative incident token use.

## Workflow/Session IDs

FRONTIER-CIRCUIT-BREAKER-1 R2, codex-20270101-024532-qfd731.

## Delegation Decision

Bounded Codex implementation with integration reserved for the orchestrator.

## Commands Executed

```sh
python3 scripts/testing/test-rsi-circuit-breaker.py
python3 -m py_compile scripts/ai/lib/rsi_circuit_breaker.py scripts/automation/prsi-orchestrator.py scripts/testing/test-rsi-circuit-breaker.py
bash scripts/governance/tier0.d/check-ci-test-coverage.sh
bash scripts/governance/tier0.d/check-contracts.sh --ci
bash scripts/governance/repo-structure-lint.sh
```

## Validation Evidence

All five commands exited zero. Two tests passed, covering persisted limits and dispatch call order.

## Rollback Plan

Revert the slice as a unit and retain runtime counters for inspection.

## Residual Risk

Delegate receipts currently lack measured usage. Dispatch charges the queued estimate for completed repairs and zero for refunded failures when usage is absent. Live dispatch remains unverified.

## Hint Feedback

Expose measured token totals in structured delegate receipts.

## R3

A delegate timeout increments the consecutive failure count from one to two and blocks the next attempt.

```text
$ python3 scripts/testing/test-rsi-circuit-breaker.py
...
----------------------------------------------------------------------
Ran 3 tests in 0.051s

OK
exit 0
$ python3 -m py_compile scripts/ai/lib/rsi_circuit_breaker.py scripts/automation/prsi-orchestrator.py scripts/testing/test-rsi-circuit-breaker.py

exit 0
$ bash scripts/governance/tier0.d/check-ci-test-coverage.sh
[tier0.d/check-ci-test-coverage] PASS (1072 tests: 989 declared, 83 exempt)
exit 0
$ bash scripts/governance/tier0.d/check-contracts.sh --ci
[tier0.d/check-contracts] PASS: contracts (29 decisions, 2 endpoints, 9 tools, 349 exceptions; base ratchet applied)
[tier0.d/check-contracts] PASS: boundaries (1579 files scanned, 709 calls within the dated baseline, 0 new violations)
exit 0
$ bash scripts/governance/repo-structure-lint.sh
[repo-structure] PASS: structure policy checks passed (all).
exit 0
```
