## Objective

Filter the ISO repository source with one cleanSourceWith call.

## Workflow/Session IDs

SLIM-DEPLOY-1 / codex-20270101-152024-q5vu2r

## Delegation Decision

Codex handled the bounded ISO source change.

## Commands Executed

- `alejandra -c nix/iso/aqos-cosmic-iso.nix nix/lib/slim-source.nix`
- `python3 scripts/testing/test-slim-deploy-source.py`
- `python3 scripts/governance/ouros-preflight --json`

## Validation Evidence

All three commands exited 0. The archive measurement counts regular files in the four excluded archive directories in the worktree.

```
Congratulations! Your code complies with the Alejandra style.
Excluded archives: 1249 files, 20434758 bytes
Nix evaluation passed for 13 exclusions and 10 retained paths
{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}
```

## Rollback Plan

Revert the slice commit.

## Residual Risk

The evaluation used a fixture. ISO build and boot remain unverified.

## Hint Feedback

Evaluate the ISO module’s mkIf content to inspect the actual snapshot.
