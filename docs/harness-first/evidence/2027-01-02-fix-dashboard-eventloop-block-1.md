# FIX-DASHBOARD-EVENTLOOP-BLOCK-1

Direct subprocess calls blocked the event loop until each command finished.
The handlers now await worker threads. Existing timeouts are preserved and
previously unbounded commands have a five-second limit.

## Before (exit 1)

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

## After (exit 0)

```text
$ python3 scripts/testing/test-dashboard-no-blocking-subprocess.py
0 blocking calls
```
