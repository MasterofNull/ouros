## Objective

Restore the S1 diff linter and its regression tests.

## Workflow/Session IDs

YIELD-GUARD-2, source commit 0c38e40b5.

## Delegation Decision

Direct headless assignment with integration reserved for the orchestrator.

## Commands Executed

`python3 scripts/testing/test-ouros-s1-lint.py`, `python3 -m py_compile` and `ruff check` on the scripts.

## Validation Evidence

Before the fix on `624c57d30` with the updated test and repository-relative paths

```text
$ python3 scripts/testing/test-ouros-s1-lint.py
.....F...
======================================================================
FAIL: test_slot_bound (__main__.LintTest.test_slot_bound)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "scripts/testing/test-ouros-s1-lint.py", line 121, in test_slot_bound
    self.assertEqual(payload.get("max_tokens"), 512)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: None != 512

----------------------------------------------------------------------
Ran 9 tests in 5.389s

FAILED (failures=1)
```

After the fix with a 2048-token slot

```text
$ python3 scripts/testing/test-ouros-s1-lint.py
.........
----------------------------------------------------------------------
Ran 9 tests in 5.543s

OK
```

## Rollback Plan

Revert the integrated slice including the CI entry.

## Residual Risk

Tests use a local HTTP fixture. Live inference remains unverified.

## Hint Feedback

Keep the empty payload sentinel for tests that expect zero requests.
