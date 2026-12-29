## Objective

Prevent stale audit checks from triggering HUD alerts through denied sudo probes.

## Workflow/Session IDs

FIX-SUDO-HUD-SPAM, 2026-12-29.

## Delegation Decision

The delegate owns the smoke check and tests-aq regression. The orchestrator owns integration gates.

## Commands Executed

```sh
rg -n 'sudo\s+-n' scripts/governance/tier0.d/ scripts/testing/smoke-*.sh
bash -n scripts/testing/smoke-security-audit-compliance.sh && python3 -m unittest scripts/testing/test-smoke-security-audit-no-sudo.py && ruff check scripts/testing/test-smoke-security-audit-no-sudo.py && basedpyright scripts/testing/test-smoke-security-audit-no-sudo.py
python3 -m py_compile scripts/testing/test-smoke-security-audit-no-sudo.py
```

## Validation Evidence

The sole probe was at smoke-security-audit-compliance.sh line 65. The final scan returned zero matches. Bash syntax and Python compilation passed. Both tests passed. Ruff passed and Basedpyright reported zero errors, warnings and notes. JSON parsing confirmed tests-aq paths and tests registration.

## Rollback Plan

Revert the slice together to restore the previous refresh behavior and CI registration.

## Residual Risk

Non-root runs can accept a stale report with a warning. Live service refresh and HUD behavior remain unverified.

## Hint Feedback

Check the effective UID before starting the service. Redirecting stderr leaves journal events intact.
