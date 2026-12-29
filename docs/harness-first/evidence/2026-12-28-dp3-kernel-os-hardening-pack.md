## Objective
Register DP3 and test offline service confinement. DP2–DP7 are planned. Each test directly checks its manifest against contracts/factory-domain-pack-v1.json, catalog prerequisites and repository paths. The factory validator checks only active DP1.

## Workflow/Session IDs

codex-20261228-162510-9ricqq

## Delegation Decision

Headless Codex slice with integration reserved for the orchestrator.

## Commands Executed
The transcript below lists all ten commands in execution order.

## Validation Evidence
```text
$ python3 scripts/testing/test-dp2-exploit-closure.py
.patching file synthetic.py
.
----------------------------------------------------------------------
Ran 2 tests in 0.177s

OK
$ python3 scripts/testing/test-dp3-kernel-hardening.py
..
----------------------------------------------------------------------
Ran 2 tests in 6.409s

OK
$ python3 scripts/testing/test-dp4-zero-stale-upgrades.py
{"changed_defaults": [], "removed_flags": ["--old"], "added_flags": ["--new"], "release_note_breaks": ["BREAKING: renamed --old to --new"], "breaking": true, "allow_breaking": true}
{"changed_defaults": [], "removed_flags": [], "added_flags": ["--new"], "release_note_breaks": [], "breaking": false, "allow_breaking": false}
..
----------------------------------------------------------------------
Ran 2 tests in 0.697s

OK
$ python3 scripts/testing/test-dp5-web-api-hardening.py
..
----------------------------------------------------------------------
Ran 2 tests in 0.652s

OK
$ python3 scripts/testing/test-dp6-games-as-security.py
..
----------------------------------------------------------------------
Ran 2 tests in 0.548s

OK
$ python3 scripts/testing/test-dp7-defensive-commons.py
.Unsupported license
.
----------------------------------------------------------------------
Ran 2 tests in 0.729s

OK
$ python3 scripts/testing/test-factory-domain-packs.py
..
----------------------------------------------------------------------
Ran 2 tests in 0.001s

OK
$ scripts/ai/aq-factory validate-pack --repo .
PASS: validated 1 active domain pack(s): dp1-portable-core-kit
$ bash scripts/governance/tier0.d/check-ci-test-coverage.sh
[tier0.d/check-ci-test-coverage] PASS (1017 tests: 929 declared, 88 exempt)
$ python3 scripts/governance/check-python-types.py --staged
PASS: python type/lint gate, 6 files, {'basedpyright': 0, 'ruff': 0} within baseline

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
Revert the review changes together to restore the previous tests, CI paths and evidence. DP2–DP7 remain planned and DP1 remains active.

## Hint Feedback

CI coverage requires the tests list alongside syntax inputs. Expected subprocess failures need explicit check=False.
