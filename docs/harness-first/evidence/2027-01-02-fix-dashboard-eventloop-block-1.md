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

- `python3 scripts/testing/test-dashboard-no-blocking-subprocess.py` (before fix: exit 1, 8 blocking calls; after fix: exit 0, 0 blocking calls)
- `python3 -m py_compile` on all 7 modified `dashboard/backend/` Python files and the new test script
- `python3 scripts/governance/ouros-preflight --json`

## Validation Evidence

The R2 guard follows same-module and same-class synchronous helpers. The original live probe timed out after 15.004s on `curl http://127.0.0.1:8889/api/health` while `http://127.0.0.1:8003/eval/trend` returned HTTP 200 in 0.003487s. `ps -L` showed the main uvicorn thread at 41.8%–53.0% CPU during 28s and 111s journal gaps.

### Before (fails without the fix, exit 1)

```text
$ python3 scripts/testing/test-dashboard-no-blocking-subprocess.py
dashboard/backend/api/routes/adk.py:95 subprocess.run
dashboard/backend/api/routes/security.py:98 subprocess.run
dashboard/backend/api/services/container_manager.py:96 subprocess.run
dashboard/backend/api/services/container_manager.py:73 subprocess.run
dashboard/backend/api/services/metrics_collector.py:593 subprocess.run
dashboard/backend/api/services/metrics_collector.py:288 subprocess.run
dashboard/backend/api/services/metrics_collector.py:324 subprocess.run
dashboard/backend/api/services/service_manager.py:175 subprocess.run
8 blocking calls
```

### After (exit 0)

```text
$ python3 scripts/testing/test-dashboard-no-blocking-subprocess.py
0 blocking calls
```

## Rollback Plan

Revert the squash commit cleanly via `git revert <sha>`; all changes are isolated to `dashboard/backend/` async subprocess offloading and the new drop-in AST test (`config/ci-checks.d/fix-dashboard-eventloop-block-1.json`).

## Residual Risk

- Low: offloading via `asyncio.to_thread` uses the default executor pool and adds bounded 5s timeouts to previously unbounded `systemctl` queries. Live host verification follows in the next batched `proto/dogfood-*` switch.

## Hint Feedback

- `ouros-preflight` caught missing canonical evidence headings immediately prior to `aq-land`, avoiding a wasted review round.
