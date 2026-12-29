# NETWATCH-3a Evidence (`dashboard/backend/api/routes/netwatch.py`)

## Objective
Expose live egress telemetry and Egress Bill of Materials (eBOM) via `GET /api/security/egress` and `GET /api/security/egress/ebom` backed by `ouros-netwatch`, with bounded `time.monotonic()` TTL caching and Rule-23 `ACTIVE_TRAFFIC`/`IDLE_HEARTBEAT`/`UNAVAILABLE` honesty.

## Workflow/Session IDs
- Author run: `codex-20261228-233421-ujvxj3`
- Orchestrator: `Simurg@gemini/neon-medium#29ad4a36`

## Delegation Decision
Bounded dedicated FastAPI router delegated to Codex (`--role implement --mode edit`, Rule 17); independent review via Gemini (`--lanes gemini,sonnet`, Rule 18).

## Commands Executed
- `python3 -m py_compile dashboard/backend/api/routes/netwatch.py dashboard/backend/api/main.py scripts/testing/test-dashboard-netwatch-api.py`
- `python3 scripts/testing/test-dashboard-netwatch-api.py`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`
- Live E2E FastAPI `TestClient` against compiled `ouros-netwatch` Rust binary

## Validation Evidence
- `python3 scripts/testing/test-dashboard-netwatch-api.py` — `Ran 3 tests in 0.038s · OK`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh` — `PASS (1026 tests: 938 declared, 88 exempt)`
- Live E2E Rust ↔ FastAPI test on host: `GET /api/security/egress` returned `HTTP 200` (`available: true`, `activity_state: "ACTIVE_TRAFFIC"`, `1,335` live flows, `0` anomalies); `GET /api/security/egress/ebom` returned `HTTP 200` (`ACTIVE_TRAFFIC`).

## Rollback Plan
Remove the `netwatch.router` import/mount in `dashboard/backend/api/main.py`, archive `dashboard/backend/api/routes/netwatch.py` and `scripts/testing/test-dashboard-netwatch-api.py`, and remove its entry from `config/ci-checks.json`.

## Residual Risk
Low: `asyncio.to_thread` with 5s subprocess timeout and HTTP 200 `UNAVAILABLE` fallback ensures the dashboard never blocks or 500s if `ouros-netwatch` is uninstalled.

## Hint Feedback
Dedicated router file avoids growing `aistack.py` further and follows `pm.py` mount pattern cleanly.
