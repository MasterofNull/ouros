# NETWATCH-3a Evidence (`dashboard/backend/api/routes/netwatch.py`)

## Objective
Expose live egress telemetry and Egress Bill of Materials (eBOM) via `GET /api/security/egress` and `GET /api/security/egress/ebom` backed by `ouros-netwatch`, with bounded `time.monotonic()` TTL caching and Rule-23 `ACTIVE_TRAFFIC`/`IDLE_HEARTBEAT`/`UNAVAILABLE` honesty.

## Workflow/Session IDs
- Author run: `codex-20261228-233421-ujvxj3`
- Orchestrator: `Simurg@gemini/neon-medium#29ad4a36`

## Delegation Decision
Bounded dedicated FastAPI router delegated to Codex (`--role implement --mode edit`, Rule 17); independent review via Gemini (`--lanes gemini,sonnet`, Rule 18).

## Commands Executed

- `python3 scripts/testing/test-dashboard-netwatch-api.py`
- `python3 scripts/testing/test-dashboard-compat-routes.py`
- `ruff check dashboard/backend/api/routes/netwatch.py scripts/testing/test-dashboard-netwatch-api.py`
- `basedpyright dashboard/backend/api/routes/netwatch.py scripts/testing/test-dashboard-netwatch-api.py`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`
- `python3 -m py_compile dashboard/backend/api/routes/netwatch.py scripts/testing/test-dashboard-netwatch-api.py`

## Validation Evidence

All commands exited 0. The compatibility test's asset path log is omitted for privacy.

```
$ python3 scripts/testing/test-dashboard-netwatch-api.py
[Asset mount log omitted for privacy]
2026-12-29 10:31:35,170 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress "HTTP/1.1 200 OK"
2026-12-29 10:31:35,172 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress/ebom "HTTP/1.1 503 Service Unavailable"
2026-12-29 10:31:35,174 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress "HTTP/1.1 200 OK"
2026-12-29 10:31:35,175 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress/ebom "HTTP/1.1 503 Service Unavailable"
2026-12-29 10:31:35,177 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress "HTTP/1.1 200 OK"
2026-12-29 10:31:35,178 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress/ebom "HTTP/1.1 503 Service Unavailable"
2026-12-29 10:31:35,180 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress "HTTP/1.1 200 OK"
2026-12-29 10:31:35,181 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress/ebom "HTTP/1.1 503 Service Unavailable"
.2026-12-29 10:31:35,187 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress "HTTP/1.1 200 OK"
2026-12-29 10:31:35,189 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress "HTTP/1.1 200 OK"
2026-12-29 10:31:35,190 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress/ebom "HTTP/1.1 503 Service Unavailable"
..2026-12-29 10:31:36,134 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress "HTTP/1.1 200 OK"
2026-12-29 10:31:36,136 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress "HTTP/1.1 200 OK"
2026-12-29 10:31:36,137 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress "HTTP/1.1 200 OK"
2026-12-29 10:31:36,139 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress "HTTP/1.1 200 OK"
.2026-12-29 10:31:36,144 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress "HTTP/1.1 200 OK"
2026-12-29 10:31:36,145 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress "HTTP/1.1 200 OK"
2026-12-29 10:31:36,147 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress/ebom "HTTP/1.1 200 OK"
2026-12-29 10:31:36,148 - httpx2 - INFO - HTTP Request: GET http://testserver/api/security/egress/ebom "HTTP/1.1 200 OK"
..
----------------------------------------------------------------------
Ran 6 tests in 1.007s

OK
```

```
$ python3 scripts/testing/test-dashboard-compat-routes.py
[Asset mount log omitted for privacy]
PASS: 21 dashboard compatibility routes registered
```

```
$ ruff check dashboard/backend/api/routes/netwatch.py scripts/testing/test-dashboard-netwatch-api.py
All checks passed!
```

```
$ basedpyright dashboard/backend/api/routes/netwatch.py scripts/testing/test-dashboard-netwatch-api.py
0 errors, 0 warnings, 0 notes
```

```
$ bash scripts/governance/tier0.d/check-ci-test-coverage.sh
[tier0.d/check-ci-test-coverage] PASS (1032 tests: 944 declared, 88 exempt)
```

```
$ python3 -m py_compile dashboard/backend/api/routes/netwatch.py scripts/testing/test-dashboard-netwatch-api.py
```

## Rollback Plan
Remove the `netwatch.router` import/mount in `dashboard/backend/api/main.py`, archive `dashboard/backend/api/routes/netwatch.py` and `scripts/testing/test-dashboard-netwatch-api.py`, and remove its entry from `config/ci-checks.json`.

## Residual Risk
Low: `asyncio.to_thread` with 5s subprocess timeout and HTTP 200 `UNAVAILABLE` for snapshots and HTTP 503 for failed downloads ensures the dashboard never blocks or 500s if `ouros-netwatch` is uninstalled.

## Hint Feedback
Dedicated router file avoids growing `aistack.py` further and follows `pm.py` mount pattern cleanly.
