## Objective
Register DP5 and audit HTTP headers and service bindings offline.
## Workflow/Session IDs
codex-20261228-162533-zddp9e
## Delegation Decision
Bounded implementation with orchestrator review.
## Commands Executed
- `python3 scripts/testing/test-dp5-web-api-hardening.py`
- `python3 scripts/testing/test-factory-domain-packs.py`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`
- `scripts/governance/check-python-types.py --staged`
## Validation Evidence
Python compilation passed. Fixed test lint findings before final runs.
```
.PASS: validated 2 active domain pack(s): dp1-portable-core-kit, dp5-web-api-network-infra
.
----------------------------------------------------------------------
Ran 2 tests in 0.509s

OK
..
----------------------------------------------------------------------
Ran 2 tests in 0.001s

OK
[tier0.d/check-ci-test-coverage] PASS (1012 tests: 924 declared, 88 exempt)
PASS: python type/lint gate, 1 files, {'basedpyright': 0, 'ruff': 0} within baseline
```
## Artifacts
- factory/packs/dp5-web-api-network-infra.json
- factory/packs/packs-catalog.json
- config/ci-checks.json
- scripts/security/ouros-web-api-hardening-check
- scripts/testing/test-dp5-web-api-hardening.py
- docs/harness-first/evidence/2026-12-28-dp5-web-api-hardening-pack.md
## Residual Risk
Flat configuration only. Nested OpenAPI documents and runtime authentication require separate verification.
## Rollback Plan
Revert the DP5 changes together and restore the planned catalog entry.
## Hint Feedback
Use the catalog identifier for validation and the hardening name for the test.
