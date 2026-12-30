# MAT-1 boot verification

## Objective
Detect failed units and provide rollback and bisect guidance.

## Workflow/Session IDs
MAT-1 · codex-20261229-155340-xm84fh

## Delegation Decision
Bounded implementation and offline testing.

## Commands Executed
```sh
python3 scripts/testing/test-ouros-boot-verify.py
python3 scripts/testing/test-boot-verify-and-owner-sign.py
ruff check scripts/system/ouros-boot-verify scripts/testing/test-ouros-boot-verify.py scripts/testing/test-boot-verify-and-owner-sign.py
python3 -m py_compile scripts/system/ouros-boot-verify scripts/testing/test-ouros-boot-verify.py scripts/testing/test-boot-verify-and-owner-sign.py
jq empty config/ci-checks.json
```

## Validation Evidence
Before the fix, applying the triple-dot diff through 6f60e56aa produced these owner suite excerpts.

```text
FF.FF.
AssertionError: 'fail' != 'failed'
AssertionError: 'pass' != 'noop'
AssertionError: 1 != 0 :
AssertionError: 'fail' != 'failed'
Ran 6 tests in 4.187s

FAILED (failures=4)
```

After the fix, the unit suite reported

```text
....
----------------------------------------------------------------------
Ran 4 tests in 0.526s

OK
```

The owner suite reported

```text
......
----------------------------------------------------------------------
Ran 6 tests in 3.898s

OK
```

Dead-port regression run (dashboard and llama URLs overridden, hybrid URL unused by the verifier).

```sh
env OUROS_DASHBOARD_URL=http://127.0.0.1:1 OUROS_HYBRID_URL=http://127.0.0.1:1 OUROS_LLAMA_URL=http://127.0.0.1:1 python3 scripts/testing/test-ouros-boot-verify.py
```

30c86abc5 exited 1.

```
.F..
FAIL: test_clean (__main__.BootVerifyTest.test_clean)
AssertionError: 1 != 0
Ran 4 tests in 0.719s
FAILED (failures=1)
```

With core probes stubbed, exit 0.

```
....
----------------------------------------------------------------------
Ran 4 tests in 0.046s

OK
```

## Rollback Plan
Revert the verifier, test and CI registration together.

## Residual Risk
Live systemd and alert delivery remain unverified.

## Hint Feedback
Use an empty mock list for a clean verdict and comma-separated unit names for failure.
