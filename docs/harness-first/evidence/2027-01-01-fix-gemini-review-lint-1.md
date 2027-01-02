# Gemini review prompt lint

Before the fix, review failed with `FAIL: LB003 line 0: required field missing: objective (heading or 'label:')`.
The same prompt now passes for review and reviewer. Implement still fails with LB003.

```text
$ python3 scripts/testing/test-gemini-review-lint.py
.
----------------------------------------------------------------------
Ran 1 test in 0.465s

OK
Exit status 0
```
