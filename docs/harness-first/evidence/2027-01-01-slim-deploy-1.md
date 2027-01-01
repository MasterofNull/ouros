## Objective

Filter the ISO repository source and restore the CLI module from origin/main.

## Workflow/Session IDs

SLIM-DEPLOY-1 / codex-20270101-151336-f6ohro

## Delegation Decision

Codex handled the bounded ISO source change.

## Commands Executed

- `alejandra -c flake.nix nix/lib/slim-source.nix`
- `python3 scripts/testing/test-slim-deploy-source.py`
- `python3 scripts/governance/ouros-preflight --json`

## Validation Evidence

All three commands exited 0. The archive measurement counts regular files in the four excluded archive directories in the worktree.

```
Congratulations! Your code complies with the Alejandra style.
Static filter and flake wiring checks passed
Excluded archives: 1249 files, 20434758 bytes
Nix evaluation passed for 8 exclusions and 7 retained paths
{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}
```

## Rollback Plan

Restore the ISO source argument to self and revert the associated filter and test changes.

## Residual Risk

The evaluation used a fixture. ISO build and boot remain unverified.

## Hint Feedback

Check the ISO specialArgs when tracing repository source inclusion.
