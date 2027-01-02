## Objective

Fix Layer 4 workflow timeout, maintenance diagnostics and policy import isolation.

## Workflow/Session IDs

SOTA-90-OBS-FIX-1 R2, codex-20261230-173758-zz7dcm.

## Delegation Decision

One bounded implementation with integration review delegated to the orchestrator.

## Commands Executed

- python3 scripts/testing/test-phase0-obs-fixes.py
- bash scripts/governance/tier0.d/check-ci-test-coverage.sh
- scripts/governance/check-script-header-standards.sh --base origin/main --head HEAD
- python3 -m py_compile scripts/testing/harness_qa/phases/phase0.py scripts/testing/test-phase0-obs-fixes.py
- git status -sb

## Validation Evidence

Four tests passed. Compilation and CI coverage passed. The header check found no committed targets. The test has a Python shebang, module docstring and unittest entry point.

## Rollback Plan

Revert the four slice files together, including both tests-aq registrations.

## Residual Risk

Mocked requests and subprocesses leave live service behavior unverified.

## Hint Feedback

Check the child environment and stderr directly. Simulate concurrent path changes during module loading.
