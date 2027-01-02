# FIX-DASHBOARD-EVENTLOOP-BLOCK-1

## Objective

Eliminate live Command Center Dashboard (`:8889`, Issue `#1260`) asyncio event-loop freezes caused by synchronous `subprocess.run()` calls inside `async def` handlers, and add a permanent AST regression guard (`scripts/testing/test-dashboard-no-blocking-subprocess.py`).

## Workflow/Session IDs

- Issue: `#1260` (`FIX-DASHBOARD-EVENTLOOP-BLOCK-1`)
- Implementation lane: `codex` (`codex-20270101-230815-fubuhm`)
- Orchestrator: `Simurg@gemini/neon-medium#29ad4a36`

## Delegation Decision

- Routed implementation to `codex` in an isolated worktree per Rule 17 (cheapest correct implementer) and independent cross-lane review to `sonnet` via `aq-land`.

## Commands Executed

### origin/main before the fix (exit 1)

```text
$ tmp=$(mktemp -d)
$ git archive origin/main dashboard/backend | tar -x -C "$tmp"
$ mkdir -p "$tmp/scripts/testing"
$ cp scripts/testing/test-dashboard-no-blocking-subprocess.py "$tmp/scripts/testing/"
$ python3 "$tmp/scripts/testing/test-dashboard-no-blocking-subprocess.py"
dashboard/backend/api/routes/adk.py:94 subprocess.run
dashboard/backend/api/routes/security.py:166 subprocess.run
dashboard/backend/api/routes/security.py:97 subprocess.run
dashboard/backend/api/routes/security.py:454 subprocess.run
dashboard/backend/api/services/ai_service_health.py:227 subprocess.run
dashboard/backend/api/services/ai_service_health.py:235 subprocess.run
dashboard/backend/api/services/ai_service_health.py:243 subprocess.run
dashboard/backend/api/services/container_manager.py:93 subprocess.run
dashboard/backend/api/services/container_manager.py:70 subprocess.run
dashboard/backend/api/services/container_manager.py:50 subprocess.run
dashboard/backend/api/services/metrics_collector.py:593 subprocess.run
dashboard/backend/api/services/metrics_collector.py:288 subprocess.run
dashboard/backend/api/services/metrics_collector.py:324 subprocess.run
dashboard/backend/api/services/metrics_collector.py:618 subprocess.run
dashboard/backend/api/services/metrics_collector.py:628 subprocess.run
dashboard/backend/api/services/service_manager.py:110 subprocess.run
dashboard/backend/api/services/service_manager.py:168 subprocess.run
dashboard/backend/api/services/service_manager.py:140 subprocess.run
dashboard/backend/api/services/service_manager.py:149 subprocess.run
19 blocking calls
```

- `python3 scripts/testing/test-dashboard-no-blocking-subprocess.py` (exit 0, 0 blocking calls)
- `python3 -m py_compile` on all 7 modified `dashboard/backend/` Python files and the new test script
- `python3 scripts/governance/ouros-preflight --json`

## Validation Evidence

The R2 guard follows same-module and same-class synchronous helpers. The original live probe timed out after 15.004s on `curl http://127.0.0.1:8889/api/health` while `http://127.0.0.1:8003/eval/trend` returned HTTP 200 in 0.003487s. `ps -L` showed the main uvicorn thread at 41.8%–53.0% CPU during 28s and 111s journal gaps.

### Before (fails without the fix, exit 1)

```text
$ tmp=$(mktemp -d)
$ git archive origin/main dashboard/backend | tar -x -C "$tmp"
$ mkdir -p "$tmp/scripts/testing"
$ cp scripts/testing/test-dashboard-no-blocking-subprocess.py "$tmp/scripts/testing/"
$ python3 "$tmp/scripts/testing/test-dashboard-no-blocking-subprocess.py"
dashboard/backend/api/routes/adk.py:94 subprocess.run
dashboard/backend/api/routes/security.py:166 subprocess.run
dashboard/backend/api/routes/security.py:97 subprocess.run
dashboard/backend/api/routes/security.py:454 subprocess.run
dashboard/backend/api/services/ai_service_health.py:227 subprocess.run
dashboard/backend/api/services/ai_service_health.py:235 subprocess.run
dashboard/backend/api/services/ai_service_health.py:243 subprocess.run
dashboard/backend/api/services/container_manager.py:93 subprocess.run
dashboard/backend/api/services/container_manager.py:70 subprocess.run
dashboard/backend/api/services/container_manager.py:50 subprocess.run
dashboard/backend/api/services/metrics_collector.py:593 subprocess.run
dashboard/backend/api/services/metrics_collector.py:288 subprocess.run
dashboard/backend/api/services/metrics_collector.py:324 subprocess.run
dashboard/backend/api/services/metrics_collector.py:618 subprocess.run
dashboard/backend/api/services/metrics_collector.py:628 subprocess.run
dashboard/backend/api/services/service_manager.py:110 subprocess.run
dashboard/backend/api/services/service_manager.py:168 subprocess.run
dashboard/backend/api/services/service_manager.py:140 subprocess.run
dashboard/backend/api/services/service_manager.py:149 subprocess.run
19 blocking calls
```

### After (exit 0)

```text
$ python3 scripts/testing/test-dashboard-no-blocking-subprocess.py
0 blocking calls
```

## Rollback Plan

Revert the squash commit cleanly via `git revert <sha>`; all changes are isolated to `dashboard/backend/` async subprocess offloading and the new drop-in AST test (`config/ci-checks.d/fix-dashboard-eventloop-block-1.json`).

## Residual Risk

- Systemctl queries use 5s timeouts. Container actions use `--no-block` with a 10s timeout. Success indicates that systemd accepted the job.
- Low risk. Cache misses in the cross-module TTL-cached helpers `get_ai_runtime_units` and `get_monitored_units` in `api/services/systemd_units.py` remain a follow-up outside the same-module AST guard. Live host verification follows in the next batched switch.

## Hint Feedback

- `ouros-preflight` caught missing canonical evidence headings immediately prior to `aq-land`, avoiding a wasted review round.
