# PQC-1 CBOM audit

## Objective
Inventory algorithm names and flag deprecated matches in active paths.

## Workflow/Session IDs
PQC-1 / codex-20261229-163634-2du931

## Delegation Decision
Bounded implementation and validation for orchestrator review.

## Commands Executed
```sh
python3 scripts/testing/test-ouros-cbom-audit.py
python3 scripts/security/ouros-cbom-audit --scan-dir nix/overlays --json
nix-instantiate --parse nix/modules/core/ouros-cli.nix >/dev/null
bash -n scripts/system/ouros
python3 scripts/governance/check-python-types.py --staged
bash scripts/governance/check-script-header-standards.sh --changed --base HEAD --head "$(git write-tree)"
bash scripts/governance/tier0.d/check-active-wiring.sh
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
python3 -m py_compile scripts/security/ouros-cbom-audit scripts/testing/test-ouros-cbom-audit.py
```

## Validation Evidence
The regression suite failed against the scanner from 459161efa. Selected assertions follow.

```text
AssertionError: {'md5': 'deprecated_broken', 'sha256': 'pqc_ready'} != {'curve25519-sha256': 'quantum_vulnerable'}
AssertionError: {'md5': 'deprecated_broken'} != {'3des-cbc': 'deprecated_broken'}
AssertionError: {'md5': 'deprecated_broken'} != {'md5sum': 'deprecated_broken'}
```

Against the b0e3ad52d scanner (traceback path relative to repository root).

```text
python3 scripts/testing/test-ouros-cbom-audit.py -k test_extensionless_script
F
======================================================================
FAIL: test_extensionless_script (__main__.AuditTest.test_extensionless_script)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "scripts/testing/test-ouros-cbom-audit.py", line 43, in test_extensionless_script
    self.assertGreaterEqual(report["files_scanned"], 1)
    ~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 0 not greater than or equal to 1

----------------------------------------------------------------------
Ran 1 test in 0.078s

FAILED (failures=1)
```

Output from `python3 scripts/testing/test-ouros-cbom-audit.py` after the fix.

```text
....
----------------------------------------------------------------------
Ran 4 tests in 1.401s

OK
```

```text
{"algorithms": {"sha256": "pqc_ready"}, "counts": {"deprecated_broken": 0, "hybrid": 0, "pqc_ready": 2, "quantum_vulnerable": 0}, "files_scanned": 3, "findings": [{"active": true, "algorithm": "sha256", "category": "pqc_ready", "line": 25, "path": "security-fixes.nix"}, {"active": true, "algorithm": "sha256", "category": "pqc_ready", "line": 61, "path": "security-fixes.nix"}], "schema_version": "cbom.v1", "status": "pass"}
PASS: python type/lint gate, 1 files, {'basedpyright': 0, 'ruff': 0} within baseline
[script-header] PASS: header standards validated (1 files checked).
PASS [active-wiring]: 0 target(s) checked, all wired into active callers.
[tier0.d/check-sterility-leak-guard] PASS
```

## Rollback Plan
Revert the auditor, tests and registrations together.

## Residual Risk
Text matching includes comments and cannot establish runtime usage. The staged Python gate counted one file and the wiring gate counted zero targets.

## Hint Feedback
Use noncapturing groups around named alternatives to preserve the classification in lastgroup.
