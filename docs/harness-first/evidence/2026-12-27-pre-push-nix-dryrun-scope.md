# Evidence: Slice F17 — Scope Nix Dry-Run in scripts/governance/quick-deploy-lint.sh

## Date
2026-12-27

## Scope
- `scripts/governance/quick-deploy-lint.sh`

## Change Summary
Gates `scripts/testing/check-dryrun-failure-modes.sh` in changed-file scope (`SCRIPT_HEADER_SCOPE=changed`, used by `.githooks/pre-push`) so it only executes when the pushed range modifies Nix, flake, or deploy surfaces (`nix/`, `flake.nix`, `flake.lock`, `nixos-quick-deploy.sh`, `scripts/deploy/`, or `scripts/testing/check-dryrun-failure-modes.sh`). Remains fail-closed: full-tree mode, `PRE_PUSH_FORCE_NIX_DRYRUN=1`, quoted paths, or git diff errors still execute the dry-run check.

## Verification
- `bash -n scripts/governance/quick-deploy-lint.sh` → PASS (exit 0)
- Mocked changed-path matrix (11 cases: `docs/a` → SKIP; `nix/a`, `flake.nix`, `flake.lock`, `nixos-quick-deploy.sh`, `scripts/deploy/a`, `scripts/testing/check-dryrun-failure-modes.sh`, `docs/a\nnix/b`, `force`, `full`, `unknown` → RUN) → 11/11 PASS.

## Activation & Rollback
- Active immediately for all `.githooks/pre-push` invocations.
- Set `PRE_PUSH_FORCE_NIX_DRYRUN=1` to force running the Nix dry-run regardless of changed paths, or `git revert` to restore unconditional execution.
