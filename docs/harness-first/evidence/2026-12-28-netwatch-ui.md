## Objective

Show egress activity and download the EBOM from Security.

## Workflow/Session IDs

NETWATCH-3b · codex-20261229-035750-vjqbl1

## Delegation Decision

The assigned delegate implemented the UI and fixture. Integration review belongs to the orchestrator.

## Commands Executed

- `node --check assets/dashboard.js`
- `python3 -m py_compile scripts/testing/test-dashboard-netwatch-ui.py`
- `python3 scripts/testing/test-dashboard-netwatch-ui.py`
- `python3 scripts/testing/run-test-group.py tests-dashboard`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`

## Validation Evidence

All commands exited zero. The fixture checked escaped anomaly text, zero flows, idle and unavailable states and the download filename. The dashboard runner reported 28/28. Coverage passed with 941 declared and 88 exempt tests.

## Rollback Plan

Revert the UI, fixture, CI registration and evidence together.

## Residual Risk

Live endpoint field names and browser download behavior remain unverified.

## Hint Feedback

The dashboard group reports 28 tests after registration. Run the fixture independently to confirm execution.
