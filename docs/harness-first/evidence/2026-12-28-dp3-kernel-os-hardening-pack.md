## Objective

Register DP3 and test offline service confinement.

## Workflow/Session IDs

codex-20261228-162510-9ricqq

## Delegation Decision

Headless Codex slice with integration reserved for the orchestrator.

## Commands Executed

The transcript below includes each command and exit status.

## Validation Evidence

```text
python3 scripts/testing/test-dp3-kernel-hardening.py
PASS: validated 2 active domain pack(s): dp1-portable-core-kit, dp3-kernel-os-hardening
..
----------------------------------------------------------------------
Ran 2 tests in 0.460s

OK
exit 0
python3 scripts/testing/test-factory-domain-packs.py
..
----------------------------------------------------------------------
Ran 2 tests in 0.001s

OK
exit 0
bash scripts/governance/tier0.d/check-ci-test-coverage.sh
[tier0.d/check-ci-test-coverage] PASS (1012 tests: 924 declared, 88 exempt)
exit 0
scripts/governance/check-python-types.py --staged
PASS: python type/lint gate, 1 files, {'basedpyright': 0, 'ruff': 0} within baseline
exit 0
python3 -m py_compile scripts/security/ouros-confinement-profile-check scripts/testing/test-dp3-kernel-hardening.py
exit 0
```

## Artifacts

- factory/packs/dp3-kernel-os-hardening.json
- factory/packs/packs-catalog.json
- scripts/security/ouros-confinement-profile-check
- scripts/testing/test-dp3-kernel-hardening.py
- config/ci-checks.json

## Residual Risk

Static checks cover explicit directives and common execution modes. Includes, effective policy and runtime Landlock rules remain unverified.

## Rollback Plan

Revert the DP3 slice together to restore planned status and remove its CI registration.

## Hint Feedback

CI coverage requires the tests list alongside syntax inputs. Expected subprocess failures need explicit check=False.
