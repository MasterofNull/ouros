# Gitleaks worktree scanning and grade timeouts

## Objective

Resolve #1273 by limiting Git scans to indexed and non-ignored paths and terminating timed-out gate process groups.

## Workflow/Session IDs

FIX-GITLEAKS-WORKTREE-STORM-1, codex-20270102-111450-mlepc7, 2027-01-02.

## Delegation Decision

One bounded Codex slice covers the gate, grade runner and regression fixtures. The orchestrator owns Tier-0 and live verification.

## Commands Executed

- `bash -n scripts/governance/tier0.d/check-gitleaks-ci-parity.sh`
- `python3 -m py_compile scripts/system/ouros-grade scripts/testing/test-gitleaks-ci-parity.py scripts/testing/test-ouros-grade-m4.py`
- `python3 scripts/testing/test-gitleaks-ci-parity.py`
- `python3 scripts/testing/test-ouros-grade-m4.py`
- `./scripts/governance/ouros-preflight --json`

## Validation Evidence

Shell and Python syntax checks exited zero. Parity printed `PASS` with an ignored worktree fixture and a subsequent unignored leak. The focused grade tests printed `Ran 3 tests in 1.485s` and `OK`. Preflight returned `"ok": true`.

Full grade suite reported `Ran 14 tests in 94.827s` and `OK` after updating both mocks.

Review follow-up codex-20270102-113740-rknnsp. The fixture ignores ignored-worktree-sim/leak.txt outside the allowlist. The pre-fix direct scan with `--source . --no-git` exited 1 with `leaks found: 1`. Snapshot parity printed `PASS`. Shell and Python syntax checks passed. Grade printed `Ran 14 tests in 65.145s` and `OK`. Preflight returned `"ok": true`. The delegation ledger was read-only and escalation failed.

## Rollback Plan

Revert the slice commit and rerun the parity and grade tests. The previous implementation resumes recursive scanning.

## Residual Risk

SIGKILL bypasses EXIT traps, so a forced timeout can leave a temporary snapshot. Descendants that create separate sessions can escape group termination. Live CPU impact remains unmeasured.

## Hint Feedback

The gitleaks hint query returned general prompt guidance. The fixture exposed an unrelated staged leak, so the ignored-path assertion runs before staging it.
