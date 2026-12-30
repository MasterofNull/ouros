# Treefmt and CI Shard 1/2 Restoration

## Objective
Format five Nix files with `nix fmt` so `.#checks.x86_64-linux.treefmt` passes with exit 0, update `config/suspend-resume-workloads.json` for the formatted `netwatch.nix` override, update `scripts/testing/test-netwatch-nix-module.py` to match the formatted `netwatch.nix` lists without weakening assertions, and add a GNU `grep` fallback in `scripts/governance/check-release-sterility.sh` so `ubuntu-latest` CI Shard 2 (`test-release-sterility.py`) passes without `rg`.

## Workflow/Session IDs
FIX-CI-TREEFMT-1 R4 · codex-20261229-185840-vgks3x

## Delegation Decision
Headless Nix formatting and CI shard 1/2 root-cause fix slice with zero tier0 gate edits.

## Commands Executed
```sh
nix fmt flake.nix nix/hosts/ouros-vm/default.nix nix/modules/security/netwatch.nix nix/modules/services/command-center-dashboard.nix nix/pkgs/harness-contracts.nix
nix build --no-link .#checks.x86_64-linux.treefmt
python3 scripts/testing/test-netwatch-nix-module.py
bash -n scripts/governance/check-release-sterility.sh
python3 scripts/testing/test-release-sterility.py
bash scripts/governance/tier0.d/check-suspend-resume-contract.sh --pre-commit
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
```

## Validation Evidence
### Fails Without Fix
- `test-netwatch-nix-module.py` failed with `AssertionError` on line 21 after `nix fmt` reformatted `netwatch.nix`.
- `check-release-sterility.sh` failed on `ubuntu-latest` Shard 2 with `rg: command not found` (exit 2).

### Passes With Fix
- `nix build --no-link .#checks.x86_64-linux.treefmt` — PASS (exit 0).
- `python3 scripts/testing/test-netwatch-nix-module.py` — `Netwatch checks passed` (exit 0).
- `python3 scripts/testing/test-release-sterility.py` — PASS (exit 0) with both default `PATH` and a `PATH` containing only `bash`, `dirname`, and `grep` (no `rg`).
- `bash -n scripts/governance/check-release-sterility.sh` — PASS (exit 0).
- `bash scripts/governance/tier0.d/check-suspend-resume-contract.sh --pre-commit` — PASS (exit 0).
- `bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit` — PASS (exit 0).

## Rollback Plan
Revert this commit cleanly with `git revert`.

## Residual Risk
None; Nix AST is unchanged and `check-release-sterility.sh` preserves identical JSON and exit codes under both `rg` and GNU `grep`.

## Hint Feedback
Run `nix fmt` on modified `.nix` files and avoid assuming `rg` is preinstalled on `ubuntu-latest` CI runners.