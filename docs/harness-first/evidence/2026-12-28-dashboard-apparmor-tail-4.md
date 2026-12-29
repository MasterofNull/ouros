## Objective

Allow three dashboard reads and inherited coreutils execution.

## Workflow/Session IDs

DASHBOARD-APPARMOR-TAIL-4 · codex-20261229-005539-qmyzjo

## Delegation Decision

The delegate staged the policy and CI test. The orchestrator owns activation.

## Commands Executed

```sh
nix-instantiate --parse nix/modules/services/mcp-servers.nix >/dev/null
python3 scripts/testing/test-dashboard-apparmor-rules.py
bash scripts/governance/tier0.d/check-ci-test-coverage.sh
python3 -m py_compile scripts/testing/test-dashboard-apparmor-rules.py
```

## Validation Evidence

All four commands exited zero. CI coverage counted 940 declared tests and 88 exemptions.

## Rollback Plan

Revert the slice and activate the previous policy through the standard deployment workflow.

## Residual Risk

The test checks source text. Post-switch audit counts remain unverified.

## Hint Feedback

Check exact directory paths and inherited execution within the dashboard profile.
