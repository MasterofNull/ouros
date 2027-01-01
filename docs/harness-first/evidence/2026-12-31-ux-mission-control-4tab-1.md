## Objective
Route Mission Control to dashboard lenses and retain the newest inspector event.

## Workflow/Session IDs
UX-MISSION-CONTROL-4TAB-1 / codex-20270101-063830-jz3rg3

## Delegation Decision
Bounded review fixes with orchestrator integration.

## Commands Executed
`python3 scripts/testing/test-ux-mission-control-4tab.py`

`node --check assets/dashboard.js`

`bash scripts/testing/check-harness-first-static-gates.sh`

`bash scripts/governance/check-script-header-standards.sh --changed --base origin/main --head HEAD`

`bash scripts/governance/tier0.d/check-ci-test-coverage.sh`

`bash scripts/governance/tier0.d/check-activation-manifest.sh`

## Validation Evidence
```text
node --check exited 0
Ran 3 tests in 0.123s
OK
PASS: harness-first static gates complete
[script-header] PASS: header standards validated (1 files checked).
[tier0.d/check-ci-test-coverage] PASS (1072 tests: 989 declared, 83 exempt)
[activation-manifest] 58 entries, 0 fail, 0 warn
```

## Rollback Plan
Revert the amended commit.

## Residual Risk
Node exercises mocked DOM interactions. Browser rendering remains unverified.

## Hint Feedback
Replay newest-first events to catch stale inspector selections.
