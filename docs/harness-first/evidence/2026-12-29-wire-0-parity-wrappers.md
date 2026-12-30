# Ouros CLI parity wrappers

## Objective
Expose 67 legacy commands under the Ouros prefix.

## Workflow/Session IDs
WIRE-0-PARITY-WRAPPERS

## Delegation Decision
The delegate owns the module and evidence. Integration remains with the orchestrator.

## Commands Executed
```sh
nix-instantiate --parse nix/modules/core/ouros-cli.nix >/dev/null
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
git diff --cached --check
```

## Validation Evidence
Parsing and the staged diff check exited zero with empty output. The collision check compared explicit names, command loop entries and generated aliases.

```
67 wrappers, 0 collisions
[tier0.d/check-sterility-leak-guard] PASS
```

## Rollback Plan
Revert the module change and rebuild the system profile.

## Residual Risk
Live parity depends on the active profile containing every target.

## Hint Feedback
The existing package generates aliases from its own aq binaries.
