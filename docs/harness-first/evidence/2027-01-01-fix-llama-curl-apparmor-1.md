# FIX-LLAMA-CURL-APPARMOR-1

## Objective

Quiet all 36 reported ai-llama-cpp denials without granting access.

| Process | Path | Access | Count |
| --- | --- | --- | --- |
| curl | /etc/passwd | r | 12 |
| curl | run/nscd/socket (disconnected) | r | 6 |
| llama-server | / | r | 17 |
| readiness-probe shell | /dev/tty | rw | 1 |

## Workflow/Session IDs

FIX-LLAMA-CURL-APPARMOR-1 / codex-20270101-095125-8pox5g

## Delegation Decision

The orchestrator assigned one bounded profile change and local verification to Codex.

## Commands Executed

- `python3 -m py_compile scripts/testing/test-llama-curl-apparmor.py`
- `python3 scripts/testing/test-llama-apparmor-contract.py`
- `python3 scripts/testing/test-llama-curl-apparmor.py`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`
- `bash scripts/governance/tier0.d/check-activation-manifest.sh`

## Validation Evidence

All five commands exited 0. The contract passed. Both profile tests passed in 4.899 seconds with a dirty Git tree warning from Nix. Source and evaluated policy contain attach_disconnected and all four deny rules. CI coverage counted 990 declared tests and 83 exemptions. The activation manifest reported 58 entries, zero failures and zero warnings.

## Rollback Plan

Revert the slice and assess the profile through the standard deployment workflow.

## Residual Risk

Deployment and live journal verification remain pending as of 2027-01-01. Attaching disconnected paths can affect path matching throughout the profile.

## Hint Feedback

Check the evaluated profile alongside source text to catch rendering differences.
