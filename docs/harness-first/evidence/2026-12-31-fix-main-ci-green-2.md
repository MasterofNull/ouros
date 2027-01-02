## Objective

Restore merge queue checks for delegation, maintenance, gate coverage, contracts and package counts.

## Workflow/Session IDs

FIX-MAIN-CI-GREEN-2 / codex-20261231-213718-ljvl36

## Delegation Decision

One bounded worker handled local fixes. Integration and CI belong to the orchestrator.

## Commands Executed

Inspected 1fe478991 and restored files via git show from daee3402d and b82bdaec6. Ran Python compilation, Bash syntax validation and these checks.

```
python3 scripts/testing/test-brief-lint.py
python3 scripts/testing/test-delegate-wrapper-shell-safety.py
python3 scripts/testing/test-system-maintenance-health.py
python3 scripts/testing/test-tier0d-gate-mutation.py
bash scripts/governance/tier0.d/check-contracts.sh
bash scripts/governance/repo-structure-lint.sh
```

## Validation Evidence

All six exited zero. Maintenance passed 12 tests and gate mutation passed 58 cases. The preview fixture now supplies required fields. Gemini rejects oversized file input before brief linting.

## Rollback Plan

Revert the integrated slice together with its baseline refresh.

## Coordinator fallback

`aq-pivot-brief` uses `HYBRID_COORDINATOR_URL`, then `HYBRID_URL`, then loopback on `HYBRID_PORT` (default 8003). This keeps memory lookup enabled in ordinary shells.

The package count baseline reflects one fewer package in nixpkgs 27.05.20261229 using `check-package-count-drift.sh --write-baseline`.

## Residual Risk

Flake evaluation and remote merge queue results remain pending.

## Hint Feedback

Keep profile fixtures compliant with the file preflight contract and test argument limits before content validation.
