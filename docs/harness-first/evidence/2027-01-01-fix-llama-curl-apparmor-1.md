# FIX-LLAMA-CURL-APPARMOR-1

## Objective

Address 36 reported curl readiness denials involving disconnected nscd socket lookup and passwd reads.

## Workflow/Session IDs

FIX-LLAMA-CURL-APPARMOR-1 / codex-20270101-095125-8pox5g

## Delegation Decision

The orchestrator assigned one bounded profile change and local verification to Codex.

## Commands Executed

- `python3 -m py_compile scripts/testing/test-llama-curl-apparmor.py`
- `python3 scripts/testing/test-llama-curl-apparmor.py`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`
- `bash scripts/governance/tier0.d/check-activation-manifest.sh`

## Validation Evidence

All four commands exited 0. Both tests passed in 31.786 seconds. Source and evaluated policy contain attach_disconnected and both explicit read denials. CI coverage counted 989 declared tests and 83 exemptions. The activation manifest reported 58 entries, zero failures and zero warnings.

## Rollback Plan

Revert the slice and assess the profile through the standard deployment workflow.

## Residual Risk

Deployment and live journal verification remain pending as of 2027-01-01. Attaching disconnected paths can affect path matching throughout the profile.

## Hint Feedback

Check the evaluated profile alongside source text to catch rendering differences.
