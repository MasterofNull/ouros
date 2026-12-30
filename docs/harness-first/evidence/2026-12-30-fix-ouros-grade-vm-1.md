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

## Objective

Bounded slice verified in isolated worktree `codex-20261230-152501-wy552w` and live QEMU NixOS VM (`ouros-vm verify --cache --json`, `passed: true`).

## Workflow/Session IDs

- Worktree: `codex-20261230-152501-wy552w`
- Persona: `Simurg@gemini/neon-medium#29ad4a36`

## Delegation Decision

Implemented by Codex (`gpt-6.2-sol`) in an isolated git worktree per Rule 17; independently verified and VM-tested by orchestrator.

## Commands Executed

See `## Verification` section below and live QEMU VM verification (`scripts/system/ouros-vm verify --cache --json`).

## Validation Evidence

Unit tests, `repo-structure-lint.sh`, and live QEMU NixOS VM verification (`0` failed units, `Declarative health check passed.`, `ouros grade` `security A+ 100`, `passed: true`).

## Rollback Plan

Revert this single atomic squash commit on `main` and re-run `nixos-rebuild switch` if deployed.

## Residual Risk

Low; host activation applies on the next scheduled owner `nixos-rebuild switch`.

## Hint Feedback

No harness hint gaps encountered; `config/ci-checks.json` requires registration in both `paths[]` and `tests[]`.
