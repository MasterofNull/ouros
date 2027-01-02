# MF-5 R4 holdout verification

## Objective
Verify the merged dashboard and Help Center HTTP contracts at 9474d8a72.

## Workflow/Session IDs
MF-5 R4, codex-20261229-153740-yue87p

## Delegation Decision
The delegate stages the slice for independent review.

## Commands Executed
The transcripts below include each command. Both scripts also passed direct Ruff, basedpyright and py_compile checks.

## Validation Evidence
```text
$ git show 747c8d197:scripts/testing/ouros-holdout-verify | cmp - scripts/testing/ouros-holdout-verify && python3 scripts/testing/test-ouros-holdout-verify.py Holdout.test_search 2>&1 | sed 's|File ".*/scripts/testing/|File "scripts/testing/|'
F
======================================================================
FAIL: test_search (__main__.Holdout.test_search) (missing=None)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "scripts/testing/test-ouros-holdout-verify.py", line 77, in test_search
    rows = self.invoke(int(missing is not None), "--live", "--directory", folder,
                       "--help-center-url", f"http://127.0.0.1:{server.server_port}")
  File "scripts/testing/test-ouros-holdout-verify.py", line 35, in invoke
    self.assertEqual(result.returncode, expected, result.stderr)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 1 != 0 : b''

----------------------------------------------------------------------
Ran 1 test in 1.894s

FAILED (failures=1)
```

```text
$ python3 scripts/testing/test-ouros-holdout-verify.py
......
----------------------------------------------------------------------
Ran 6 tests in 5.674s

OK
```

```text
$ python3 scripts/governance/check-python-types.py --staged
PASS: python type/lint gate, 1 files, {'basedpyright': 0, 'ruff': 0} within baseline
```

```text
$ bash scripts/governance/check-script-header-standards.sh --changed --base HEAD --head "$(git write-tree)"
[script-header] PASS: header standards validated (1 files checked).
```

```text
$ bash scripts/governance/tier0.d/check-active-wiring.sh
PASS [active-wiring]: 0 target(s) checked, all wired into active callers.
```

```text
$ bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
[tier0.d/check-sterility-leak-guard] PASS
```

```text
$ git diff --cached --check
```

## Rollback Plan
Restore the prior scenario bank, verifier and CI registration together.

## Residual Risk
The tests use local fixtures. Live endpoint behavior remains unverified. The wiring gate selected zero targets.

## Hint Feedback
Check category and href inside each search result.
