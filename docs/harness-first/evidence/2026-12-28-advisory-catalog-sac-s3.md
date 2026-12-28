# SAC-S3

Origin filtering applies to VEX only. Lesson counts cover the entire ledger and default to zero when absent.

VEX proxies count exploitable as overdue and in_triage as disputed. The snapshot has no deadline or dispute flag.

```text
$ python3 scripts/testing/test-security-advisory-catalog.py
...
----------------------------------------------------------------------
Ran 3 tests in 1.170s

OK
```

```text
$ python3 scripts/governance/check-python-types.py --staged
PASS: python type/lint gate, 2 files, {'basedpyright': 46, 'ruff': 652} within baseline
```

## Dashboard source availability and exposure counts

```text
$ python3 scripts/testing/test-security-advisory-catalog.py
...
----------------------------------------------------------------------
Ran 3 tests in 1.519s

OK
$ python3 scripts/governance/check-python-types.py --staged
PASS: python type/lint gate, 2 files, {'basedpyright': 46, 'ruff': 652} within baseline
```
