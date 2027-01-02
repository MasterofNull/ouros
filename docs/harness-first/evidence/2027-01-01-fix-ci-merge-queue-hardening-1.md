## Objective
Keep Gitleaks scanning when GitHub removes a queue ref before SARIF upload.

## Workflow/Session IDs
FIX-CI-MERGE-QUEUE-HARDEN-1 / codex-20270101-101900-zjc7qn

## Delegation Decision
One delegated CI slice covering workflow conditions and regression checks.

## Commands Executed
python3 scripts/testing/test-ci-merge-queue-hardening.py
bash scripts/governance/tier0.d/check-ci-test-coverage.sh
bash scripts/governance/tier0.d/check-activation-manifest.sh

## Validation Evidence
Two tests passed. Coverage passed with 989 declared and 83 exempt. Activation reported 58 entries, zero failures and zero warnings.

## Rollback Plan
Revert the slice commit to restore the previous upload condition and concurrency key.

## Residual Risk
Static tests cannot establish live GitHub queue behavior. Queue scans omit SARIF publication.

## Hint Feedback
CodeQL already groups by ref. Gitleaks now uses the PR number when available and the ref otherwise.
