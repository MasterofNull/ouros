# SAC-S3

VEX proxies count exploitable as overdue and in_triage as disputed. The snapshot has no deadline or dispute flag.

```text
$ python3 scripts/testing/test-security-advisory-catalog.py
...
----------------------------------------------------------------------
Ran 3 tests in 1.297s

OK
```

```text
$ python3 scripts/governance/check-python-types.py --staged
PASS: python type/lint gate, 2 files, {'basedpyright': 46, 'ruff': 652} within baseline
```
