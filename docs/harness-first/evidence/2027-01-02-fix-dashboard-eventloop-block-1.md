# FIX-DASHBOARD-EVENTLOOP-BLOCK-1

## Details

Direct synchronous `subprocess.run()` calls inside `async def` handlers in `dashboard/backend/` blocked the single-worker `uvicorn` asyncio event loop on `:8889`, causing 28–111 second freezes, `GET /api/health` 15s timeouts, cascading `:8003` `aiohttp` timeouts, and recurring `health-spider` degraded alerts (Issue `#1260`).

## What

- Offloaded all direct `subprocess.run()` calls in `dashboard/backend/` `async def` handlers (`adk.py`, `aistack.py`, `security.py`, `ai_service_health.py`, `container_manager.py`, `metrics_collector.py`, `service_manager.py`) via `await asyncio.to_thread(...)` with bounded timeouts.
- Added `scripts/testing/test-dashboard-no-blocking-subprocess.py` (registered via `config/ci-checks.d/fix-dashboard-eventloop-block-1.json`) to block reintroduction of synchronous `subprocess.run`, `subprocess.check_output`, `time.sleep`, `requests.get`, or `requests.post` inside `dashboard/backend/` `async def` handlers.

## How

### Before (fails without the fix, exit 1)

```text
$ python3 scripts/testing/test-dashboard-no-blocking-subprocess.py
dashboard/backend/api/routes/security.py:166 subprocess.run
dashboard/backend/api/routes/security.py:454 subprocess.run
dashboard/backend/api/services/ai_service_health.py:227 subprocess.run
dashboard/backend/api/services/ai_service_health.py:235 subprocess.run
dashboard/backend/api/services/ai_service_health.py:243 subprocess.run
dashboard/backend/api/services/container_manager.py:50 subprocess.run
dashboard/backend/api/services/metrics_collector.py:618 subprocess.run
dashboard/backend/api/services/metrics_collector.py:628 subprocess.run
dashboard/backend/api/services/service_manager.py:110 subprocess.run
dashboard/backend/api/services/service_manager.py:140 subprocess.run
dashboard/backend/api/services/service_manager.py:149 subprocess.run
11 blocking calls
```

### After (exit 0)

```text
$ python3 scripts/testing/test-dashboard-no-blocking-subprocess.py
0 blocking calls
```

## Why

Blocking the single-worker `uvicorn` event loop degraded the live Command Center MVP dashboard and timed out live health probes and `ouros-qa 0` checks. Offloading subprocess I/O and adding a permanent AST ratchet restores responsive health probes and prevents future regressions.
