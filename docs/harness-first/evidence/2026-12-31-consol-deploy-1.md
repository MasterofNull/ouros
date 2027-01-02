## Objective

Promote four deployment scripts and preserve legacy command execution.

## Workflow/Session IDs

CONSOL-DEPLOY-1 · codex-20261231-234319-iay5ew

## Delegation Decision

The assigned worker handled the bounded migration. The orchestrator owns integration.

## Commands Executed

- `python3 scripts/testing/test-consol-deploy.py`
- `python3 -m pytest -q scripts/testing/test-{consol-deploy,restic-backups,hw-profile,fleet-installer-and-flywheels,ouros-init-hw-agnostic,wave6c-deploy-and-cosmic-iso,factory-service-coverage}.py`
- `python3 -m py_compile` on the scripts and tests
- `bash scripts/governance/repo-structure-lint.sh`
- `bash scripts/governance/check-script-header-standards.sh`
- `git diff --check`

## Validation Evidence

The delegation test passed after restoring executable modes. Pytest reported 25 passed, 2 skipped and 8 subtests passed. Both governance commands exited zero. The header checker selected no targets. Compilation and whitespace checks passed. The manifest retained 111 unique IDs. The findings ledger write failed on a read-only filesystem.

### PR 1213 review rerun

```text
$ python3 scripts/testing/test-restic-backups.py
...ok
test_wiring_and_permissions (__main__.TestFleetInstallerAndFlywheels.test_wiring_and_permissions) ... ok

----------------------------------------------------------------------
Ran 6 tests in 11.472s

OK
```

Exit code 0

```text
$ python3 scripts/testing/test-fleet-installer-and-flywheels.py
test_alejandra_check (__main__.TestFleetInstallerAndFlywheels.test_alejandra_check) ... ok
test_flywheels_list_json (__main__.TestFleetInstallerAndFlywheels.test_flywheels_list_json) ... ok
test_flywheels_status_and_opa_gate_enforcement (__main__.TestFleetInstallerAndFlywheels.test_flywheels_status_and_opa_gate_enforcement) ... ok
test_install_remote_plan_json_and_safety_gate (__main__.TestFleetInstallerAndFlywheels.test_install_remote_plan_json_and_safety_gate) ... ok
test_nix_eval_fleet_gitops_extend_modules (__main__.TestFleetInstallerAndFlywheels.test_nix_eval_fleet_gitops_extend_modules) ... .
----------------------------------------------------------------------
Ran 4 tests in 10.462s

OK
```

Exit code 0

```text
$ python3 scripts/testing/test-consol-deploy.py

```

Exit code 0, no output

```text
$ python3 scripts/testing/test-ouros-init-hw-agnostic.py
WARN: firmwareType not present in facter report; defaulted to efi
WARN: isMobile not present in facter report; defaulted to false
WARN: storageType not present in facter report; defaulted to nvme
PASS tier0-8g (tier=0, nix_parse=True)
PASS tier1-16g-nominal (tier=1, nix_parse=True)
PASS tier1-amd-apu (tier=1, nix_parse=True)
PASS tier1-intel-igpu (tier=1, nix_parse=True)
PASS tier1-arm-mali (tier=1, nix_parse=True)
PASS tier3-hybrid-nv-intel (tier=3, nix_parse=True)
PASS tier3-dual-dgpu-nv-amd (tier=3, nix_parse=True)
PASS tier2-24g (tier=2, nix_parse=True)
PASS tier3-nvidia-64g (tier=3, nix_parse=True)
PASS minimal-profile (tier=2, nix_parse=True)
PASS gaming-profile (tier=3, nix_parse=True)
PASS invalid names, overwrite protection, and packaged share layout
```

Exit code 0

## Rollback Plan

Restore the four original scripts, five test references and manifest from the parent revision. Archive the new scripts and test.

## Residual Risk

Legacy launchers require adjacent canonical scripts. Packaging and live deployment remain unverified.

## Hint Feedback

Preserve executable modes when recreating launchers. Keep legacy paths in fixtures that check existing packaging contracts.
