# Codex review prompt lint

The original 48-character prompt fell below the 400-character LB003 threshold. The fixture repeats the review instruction nine times with enforcement starting on 2020-01-01.

```text
$ python3 scripts/testing/test-codex-review-prompt-lint.py
.
----------------------------------------------------------------------
Ran 1 test in 0.687s

OK
Exit status 0
```
