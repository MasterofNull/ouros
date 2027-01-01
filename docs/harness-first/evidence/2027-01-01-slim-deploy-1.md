## Summary

The slim source filter passed its tests. Preflight failed on the test script header.

## Scope

The CI mapping covers the Nix filter, its CLI caller and the source test.

## Changes

The tests-aq entry now lists the test under tests and all three inputs under paths.

## Verification

The source test exited 0. Preflight exited 1.

## Evidence

```text
$ python3 scripts/testing/test-slim-deploy-source.py
Static filter and CLI caller checks passed
Nix evaluation passed for 8 exclusions and 7 retained paths
$ python3 scripts/governance/ouros-preflight --json
{"ok": false, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": ["[script-header] FAIL scripts/testing/test-slim-deploy-source.py: missing shebang on first line"]}}

```

## Rollback

Restore the previous CI mapping to reverse this follow-up.

## Risks

The missing shebang blocks preflight.

## Next Steps

Correct the script header and rerun both commands before committing.
