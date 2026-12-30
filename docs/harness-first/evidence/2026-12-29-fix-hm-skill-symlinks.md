# Home Manager skill link migration

## Objective
Relink retired checkout skill targets in both per-skill catalogs while preserving custom links and directories.

## Workflow/Session IDs
FIX-HM-LEGACY-SKILL-SYMLINKS, codex-20261229-170832-3dthmx

## Delegation Decision
The delegate stages the change for orchestrator review.

## Commands Executed
```sh
nix-instantiate --parse nix/home/base.nix >/dev/null
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
git diff --cached --check
```

## Validation Evidence
All three commands exited 0. Only the sterility guard emitted output.

```
[tier0.d/check-sterility-leak-guard] PASS
```

## Rollback Plan
Revert the added case pattern before activation.

## Residual Risk
Live activation remains untested. Migration requires a matching current skill directory.

## Hint Feedback
The guard passed with the specific retired path pattern.
