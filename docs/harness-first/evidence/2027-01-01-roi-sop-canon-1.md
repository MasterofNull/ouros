# ROI-SOP-CANON-1

## Objective
Publish the priority ladder and friction controls across six canonical targets.

## Workflow/Session IDs
ROI-SOP-CANON-1 R2, codex-20270101-124022-4u5a4f.

## Delegation Decision
Bounded documentation slice with local compilation and orchestrator review.

## Commands Executed
`python3 scripts/governance/canon-compile.py --write` followed by

- `python3 scripts/governance/canon-compile.py --check`
- `bash scripts/governance/tier0.d/check-canon-drift.sh`
- `bash scripts/governance/tier0.d/check-instruction-budget.sh`
- `bash scripts/governance/tier0.d/check-agent-instruction-parity.sh`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`

## Validation Evidence
Six targets updated. Drift, instruction budget, parity and coverage passed. Coverage counted 989 declared and 83 exempt tests.

## Rollback Plan
Revert the slice as a unit and recheck canon drift.

## Residual Risk
Operational compliance requires measured cycle data.

## Hint Feedback
Check byte counts separately from line budgets.
