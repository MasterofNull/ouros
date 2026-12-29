# UI Wave 1 card wiring

All commands exited 0. Local checkout paths are redacted.

```text
$ python3 scripts/testing/test-ui-wave1-card-wiring.py
PASS: 10 card writers, manual link and OUROS branding
```

```text
$ python3 scripts/testing/test-security-center-ui.py
PASS: Security Center UI is metadata-only, escaped, and progressively disclosed
```

```text
$ python3 scripts/testing/test-dashboard-starter-mode.py
2026-12-28 22:18:25,075 - api.main - INFO - Assets directory mounted from [checkout]
2026-12-28 22:18:25,441 - httpx2 - INFO - HTTP Request: GET http://testserver/ "HTTP/1.1 200 OK"
PASS dashboard starter mode
```

```text
$ bash scripts/governance/tier0.d/check-ci-test-coverage.sh
[tier0.d/check-ci-test-coverage] PASS (1019 tests: 931 declared, 88 exempt)
```

```text
$ bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
[tier0.d/check-sterility-leak-guard] PASS
```

```text
$ scripts/governance/check-python-types.py --staged
PASS: python type/lint gate, 1 files, {'basedpyright': 0, 'ruff': 0} within baseline
```

```text
$ git diff --cached --check
```
