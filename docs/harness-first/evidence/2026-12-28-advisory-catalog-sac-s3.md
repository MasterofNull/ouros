# SAC-S3

Origin filtering applies to VEX only. Lesson counts cover the entire ledger and default to zero when absent.

`untriaged_exposures` counts `in_triage` and `exploitable_exposures` counts `exploitable`. `overdue_exposures` returns `None` without a valid deadline or expiry. `disputed_exposures` returns `None` without an explicit dispute flag or status.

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
