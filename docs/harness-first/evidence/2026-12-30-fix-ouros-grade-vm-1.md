## Slice

FIX-OUROS-GRADE-VM-1

## Summary

The guest lacks the host Git directory referenced by the mounted worktree. Grade now supplies both scan roots.

## Files Changed

- scripts/system/ouros-grade
- scripts/governance/tier0.d/check-gitleaks-ci-parity.sh
- scripts/governance/tier0.d/check-sterility-leak-guard.sh
- scripts/testing/test-ouros-grade-vm-worktree.py
- config/ci-checks.json
- This evidence record

## Verification

Two unit tests passed using a temporary worktree and scanner stub. Both Bash syntax checks and grade Python compilation passed.

## Risks and Mitigations

A missing gitdir target skips staged additions outside pre-commit, including on hosts. Pre-commit still requires Git. Release sterility checks the full tree.

## Wiring Contract

Grade passes the worktree root to both gates. CI runs the worktree tests. Live guest traffic remains unverified.

## Rollback

Revert this slice together to restore Git-dependent checks.

## Follow-ups

Verify grade in a mounted guest with the real scanner.
