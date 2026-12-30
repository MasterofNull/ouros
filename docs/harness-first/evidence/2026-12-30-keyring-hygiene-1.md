## Objective

Keep gnome-keyring-daemon under NixOS ownership with PAM unlock. Home Manager activation could compete with that daemon during dbus-broker.service reload.

## Workflow/Session IDs

KEYRING-HYGIENE-1, codex-20261230-033501-a8tmxk. Baseline origin/main at cbbcf8c729ad80d1a3cd0d1185a720da9f43e4b4.

## Delegation Decision

The delegated slice covers the Home Manager fix, regression test and tests-aq registration. The orchestrator handles integration.

## Commands Executed

```sh
git rev-parse HEAD origin/main
python3 scripts/testing/test-keyring-single-owner.py
git add -A
python3 scripts/testing/test-keyring-single-owner.py
python3 scripts/governance/check-python-types.py --staged
bash scripts/governance/check-script-header-standards.sh --changed --base origin/main --head "$(git write-tree)"
nix-instantiate --parse nix/home/base.nix >/dev/null
nix fmt -- --fail-on-change nix/home/base.nix
git status -s
```

## Validation Evidence

Before the fix, exit 1.

```text
FAIL: test_home_manager_does_not_enable_keyring (__main__.KeyringOwnershipTest.test_home_manager_does_not_enable_keyring)
AssertionError: <re.Match object; span=(167484, 167531), match='  services.gnome-keyring = {\n    enable = true;'> is not None : Home Manager enables services.gnome-keyring
Ran 2 tests in 0.005s
FAILED (failures=1)
```

After the fix, exit 0.

```text
..
----------------------------------------------------------------------
Ran 2 tests in 0.004s

OK
PASS: python type/lint gate, 1 files, {'basedpyright': 0, 'ruff': 0} within baseline
[script-header] PASS: header standards validated (1 files checked).
formatted 1 files (0 changed) in 66ms
```

Nix parsing exited 0.

## Rollback Plan

Revert the four-file change together through the integration workflow. This restores competing ownership.

## Residual Risk

The test checks source declarations. Login unlock and broker reload behavior require live validation.

## Hint Feedback

Run the ownership test against the baseline first to establish that it detects the duplicate.
