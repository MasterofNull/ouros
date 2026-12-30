# Treefmt CI Restoration

## Objective
Format five Nix files with `nix fmt` so `.#checks.x86_64-linux.treefmt` passes with exit 0, and update the `tetragon` out-of-scope note in `config/suspend-resume-workloads.json` so `check-suspend-resume-contract` validates cleanly without touching any tier0 gate script.

## Workflow/Session IDs
FIX-CI-TREEFMT-1 R3 · codex-20261229-181514-xx84yu

## Delegation Decision
Headless Nix formatting slice with staged delivery and zero gate edits.

## Commands Executed
```sh
nix fmt flake.nix nix/hosts/ouros-vm/default.nix nix/modules/security/netwatch.nix nix/modules/services/command-center-dashboard.nix nix/pkgs/harness-contracts.nix
nix build --no-link .#checks.x86_64-linux.treefmt
bash scripts/governance/tier0.d/check-suspend-resume-contract.sh --pre-commit
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
git diff --cached --check
```

## Validation Evidence
### nix fmt (exit 0)
```text
traversed 5 files
emitted 5 files for processing
formatted 5 files (5 changed) in 77ms
```

### nix build (exit 0)
```text
this derivation will be built:
  /nix/store/hbzj08b56psri4p7hzjgk4jzkbqh1133-treefmt-check.drv
building '/nix/store/hbzj08b56psri4p7hzjgk4jzkbqh1133-treefmt-check.drv'...
```

### bash scripts/governance/tier0.d/check-suspend-resume-contract.sh --pre-commit (exit 0)
```text
PASS: suspend/resume contract valid for 10 workloads
PASS: 4 adversarial suspend/resume cases fail closed
[tier0.d/check-suspend-resume-contract] PASS: staged suspend/resume workload contract is valid
```

### bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit (exit 0)
```text
[tier0.d/check-sterility-leak-guard] PASS
```

The staged whitespace check returned exit 0 with empty output.

## Rollback Plan
Revert this formatting commit cleanly with `git revert`.

## Residual Risk
None; Nix AST is unchanged and `tetragon` remains an out-of-scope stateless eBPF observer.

## Hint Feedback
Run `nix fmt` on modified `.nix` files before landing to keep `.#checks.x86_64-linux.treefmt` green.