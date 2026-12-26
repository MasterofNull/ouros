# Slice M0: Sterile Identity & Zero-Hardcoded-User Ratchet

## Pre-Fix Failure Evidence (against `origin/main`)

Running `scripts/governance/tier0.d/check-no-hardcoded-identity.sh` against `origin/main` fails on the 6 hardcoded `hyperd` lines in `nix/modules/services/oncalld.nix` and the docstring in `scripts/deploy/ouros-host-init`:

```text
$ REPO_ROOT=/home/hyperd/Documents/NixOS-Dev-Quick-Deploy bash scripts/governance/tier0.d/check-no-hardcoded-identity.sh
[tier0.d/check-no-hardcoded-identity] FAIL: hardcoded personal identity found in sterile paths:
  nix/modules/services/oncalld.nix:92: "d '${cfg.stateDir}' 0750 hyperd users - -"
  nix/modules/services/oncalld.nix:93: "d '${cfg.stateDir}/archive' 0750 hyperd users ${toString cfg.retentionDays}d -"
  nix/modules/services/oncalld.nix:94: "d '${cfg.stateDir}/triage' 0750 hyperd users - -"
  nix/modules/services/oncalld.nix:96: "d '${cfg.worktreesDir}' 0750 hyperd users - -"
  nix/modules/services/oncalld.nix:97: "d '${cfg.cloneDir}' 0750 hyperd users - -"
  nix/modules/services/oncalld.nix:160: User = "hyperd";
  scripts/deploy/ouros-host-init:6: hyperd assumptions and safe RAM/GPU-matched local AI defaults.
```

## Post-Fix Validation Evidence

```text
$ bash scripts/governance/tier0.d/check-no-hardcoded-identity.sh
[tier0.d/check-no-hardcoded-identity] PASS: zero hardcoded personal identities in nix/modules, public templates, and ouros-host-init

$ python3 scripts/testing/test-oncalld-nix-module.py
........
Ran 8 tests in 0.001s
OK

$ python3 scripts/testing/test-no-hardcoded-identity-ratchet.py
PASS check-no-hardcoded-identity ratchet (repo clean, hardcoded user rejected, comments/examples allowed)

$ nix fmt -- --ci nix/modules/services/oncalld.nix
formatted 1 files (0 changed)
```
