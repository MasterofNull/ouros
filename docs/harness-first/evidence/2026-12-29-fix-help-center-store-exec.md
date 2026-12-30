# FIX-HELP-CENTER-STORE-EXEC

## Objective
Package only the executable. The copied lib shadowed PYTHONPATH and redirected RSI helper lookup into the store.

## Workflow/Session IDs
Restore 4f1cbbcac from 32a2aaa4d. Session codex-20261229-175842-suhryh.

## Delegation Decision
The delegate staged the module and evidence for independent review.

## Commands Executed
```
nix-instantiate --parse nix/modules/services/aq-help-center.nix >/dev/null
nix eval --raw .#nixosConfigurations.<host>.config.systemd.services.aq-help-center.serviceConfig.ExecStart
bash scripts/governance/tier0.d/check-suspend-resume-contract.sh
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
nix path-info --derivation /nix/store/yzr53v0wfgyx57rq9ylc7hyakp0xpis1-ouros-help-center
nix build --no-link '/nix/store/y1lfpk3x88dn5axcdhs5bxdhl4g02fxh-ouros-help-center.drv^out'
ls -A /nix/store/yzr53v0wfgyx57rq9ylc7hyakp0xpis1-ouros-help-center/bin
git diff --cached --check
```

## Validation Evidence
All listed checks exited 0. Parsing and whitespace checks were silent. The evaluation excerpt omits the dirty-tree warning containing the local path. The initial build attempt used an incorrect derivation name. Resolving the derivation from the evaluated output fixed it.

```
/nix/store/yzr53v0wfgyx57rq9ylc7hyakp0xpis1-ouros-help-center/bin/aq-help-center --port 8890 --no-open
this derivation will be built:
  /nix/store/y1lfpk3x88dn5axcdhs5bxdhl4g02fxh-ouros-help-center.drv
building '/nix/store/y1lfpk3x88dn5axcdhs5bxdhl4g02fxh-ouros-help-center.drv'...
aq-help-center
PASS: suspend/resume contract valid for 10 workloads
PASS: 4 adversarial suspend/resume cases fail closed
[tier0.d/check-suspend-resume-contract] PASS: staged suspend/resume workload contract is valid
[tier0.d/check-sterility-leak-guard] PASS
```

## Rollback Plan
Restore both paths from the pre-slice revision.

## Residual Risk
Runtime imports depend on the configured repository. Service activation and RSI execution remain untested.

## Hint Feedback
Use the evaluated output to locate its derivation before building.
