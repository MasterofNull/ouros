## Objective

Reserve PR capacity for required checks and prevent review-disposition cancellation on edits.

## Workflow/Session IDs

CI-PR-RUNNER-DIET-1, codex-20270101-224023-tbcaos.

## Delegation Decision

One isolated Codex slice covers the workflows and their regression checks.

## Commands Executed

```sh
python3 scripts/testing/test-ci-runner-diet.py
python3 scripts/testing/test-ci-workflow-consolidation.py
python3 scripts/testing/test-security-nix-closure-scan.py
python3 scripts/testing/test-security-workflow-grype-expiry-mode.py
python3 scripts/testing/test-review-disposition-check.py
python3 scripts/governance/ouros-preflight --json
```

## Validation Evidence

All six commands exited zero. Output excerpts in command order.

```
PASS: 5 workflows, 8 required jobs, 13 gated jobs, 3 PR filters

Workflow consolidation checks passed

.......
----------------------------------------------------------------------
Ran 7 tests in 0.002s

OK

..
----------------------------------------------------------------------
Ran 2 tests in 0.399s

OK

Ran 55 tests in 15.690s

OK
review rebound: PR diff unchanged
review rebound: PR diff unchanged

{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}

```

## Rollback Plan

Revert this commit through a PR to restore the previous triggers and cancellation policies.

## Residual Risk

A push can cancel an active scheduled or manual run sharing its ref. GitHub can replace pending runs even with cancellation disabled. Live runner utilization remains unmeasured.

## Hint Feedback

Check the prerequisite condition alongside the scan condition. The closure test pins the latter exactly.
