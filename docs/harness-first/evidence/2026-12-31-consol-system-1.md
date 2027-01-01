## Objective

Promote battery-mode, firmware and maint-brief to ouros commands with aq compatibility.

## Workflow/Session IDs

CONSOL-SYSTEM-1 · codex-20261231-233916-adq7t5

## Delegation Decision

One headless slice covers the scripts, packaging and tests.

## Commands Executed

```sh
bash scripts/governance/tier0.d/check-activation-manifest.sh
bash scripts/governance/tier0.d/check-contracts.sh --ci
python3 scripts/testing/test-consol-system.py && python3 scripts/testing/test-device-firmware-workbench.py && python3 scripts/testing/test-system-maintenance-health.py && env XDG_CACHE_HOME=/tmp/codex-sys-cache python3 scripts/testing/test-battery-care.py
nix-instantiate --parse nix/modules/core/ouros-cli.nix && nix-instantiate --parse nix/modules/hardware/system-maintenance-health.nix
bash scripts/governance/repo-structure-lint.sh && bash scripts/governance/check-script-header-standards.sh
python3 -m py_compile scripts/system/ouros-maint-brief scripts/testing/harness_qa/phases/phase0.py scripts/testing/test-battery-care.py scripts/testing/test-consol-system.py scripts/testing/test-device-firmware-workbench.py scripts/testing/test-system-maintenance-health.py scripts/system/aq-battery-mode scripts/system/aq-firmware scripts/system/aq-maint-brief
git diff --check
```

## Validation Evidence

R3 passed 22/22 tests. Consolidation 1/1, firmware 4/4, maintenance 12/12 and battery 5/5 passed. Activation reported 58 entries, 0 fail, 0 warn. Contracts, Nix parsing, Python compilation, structure lint and whitespace checks passed. The header checker reported no targets.

## Rollback Plan

Restore the prior entry points, package declarations, dispatcher and tests together. Archive the new scripts and test.

## Residual Risk

Battery evaluation requires a writable Nix cache. Installed dispatch remains unverified.

## Hint Feedback

Include canonical ouros-* paths in ci-checks.json triggers, remove superseded ourosParityAliases entries, and patchShebangs on newly packaged ouros-* scripts.
