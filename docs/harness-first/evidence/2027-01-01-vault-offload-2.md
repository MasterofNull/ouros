## Objective

Track the weekly opt-in vault timer and verify post-merge worktree cleanup with `scripts/ai/ouros-post-merge-gc`.

## Workflow/Session IDs

VAULT-OFFLOAD-2 · codex-20270101-150642-dpm99d · codex-20270101-154841-ng4k5b

## Delegation Decision

The delegate owns the manifest, evidence and commit. Activation depends on user configuration.

## Commands Executed

- `alejandra -c nix/modules/services/default.nix nix/modules/services/ouros-vault-maintenance.nix`
- `python3 scripts/testing/test-vault-offload-maintenance.py`
- `python3 scripts/governance/ouros-preflight --json`

## Validation Evidence

Alejandra passed both modules. The maintenance test exited 0 and checked the services import and directory condition.

```text
PASS Nix parse and weekly opt-in timer
PASS dry-run skips prunable missing worktree and preserves existing worktrees
PASS apply removes only clean merged detached worktree
```

Preflight exited 0.

```json
{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}
```


## Rollback Plan

Disable mySystem.memoryVault.maintenance.enable and revert the manifest entry. Use dry-run before applying cleanup.

## Residual Risk

The weekly preview requires opt-in and an existing checkout at mySystem.memoryVault.maintenance.repoPath. Review by 2027-03-01.

## Hint Feedback

The dry-run test verified preservation of all worktrees.
