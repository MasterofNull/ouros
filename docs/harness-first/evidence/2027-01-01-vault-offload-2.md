## Objective

Verify merged delegate branch cleanup and the post-merge hook. Track the weekly opt-in vault timer and verify post-merge worktree cleanup with `scripts/ai/ouros-post-merge-gc`.

## Workflow/Session IDs

VAULT-OFFLOAD-2 · codex-20270101-150642-dpm99d · codex-20270101-154841-ng4k5b

## Delegation Decision

The delegate owns the manifest, evidence and commit. Activation depends on user configuration.

## Commands Executed

- `bash -n .githooks/post-merge`

- `alejandra -c nix/modules/services/ouros-vault-maintenance.nix`
- `GIT_DIR=/nonexistent python3 scripts/testing/test-vault-offload-maintenance.py`
- `python3 scripts/governance/ouros-preflight --json`

## Validation Evidence
Alejandra output: Congratulations! Your code complies with the Alejandra style.

Alejandra passed the maintenance module. Hook syntax passed. With GIT_DIR=/nonexistent, the maintenance test exited 0 and verified the executable path relative to the module, the services import and directory condition.

```text
PASS Nix parse and weekly opt-in timer
PASS hook preview preserves merged branch and worktrees
PASS hook apply preserves active and unmerged branches, main, master and prunable records
PASS apply removes only clean merged detached worktree
```

Preflight exited 0.

```json
{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}
```

## Rollback Plan

Disable mySystem.memoryVault.maintenance.enable and unset OUROS_POST_MERGE_GC_APPLY. Use dry-run before applying cleanup.

## Residual Risk

The hook previews by default. Set OUROS_POST_MERGE_GC_APPLY=1 or enable mySystem.memoryVault.maintenance.apply for the timer to apply cleanup. The weekly preview requires opt-in and an existing checkout at mySystem.memoryVault.maintenance.repoPath. Review by 2027-03-01.

## Hint Feedback

The dry-run test verified preservation of all worktrees.
