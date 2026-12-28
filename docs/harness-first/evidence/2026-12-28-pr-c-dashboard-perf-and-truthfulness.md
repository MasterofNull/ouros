# Evidence: PR C — Dashboard Caching, Rule 23 Truthfulness, and Hybrid-Coordinator `/health` TTL Cache

- Date: 2026-12-28
- Branch: `feat/dashboard-perf-and-truthfulness`
- Slices: F7 + F8 + F11 + F14 + F18 + F19

## Objective
Ship TTL caching on `/api/pm/progress`, add `pkgs.git` and `dashboardPython` to `command-center-dashboard-api.service` `PATH`, enforce Rule 23 honest `IDLE_HEARTBEAT` reporting on `/collaboration/locks` and clean JSON on `/api/firewall`, add a 10s single-flight TTL cache with 3s timeout on `hybrid-coordinator` `/health`, and throttle `scripts/ai/aq-cockpit-monitor` default polling from 2s to 5s.

## Workflow/Session IDs
- Orchestrator: `Simurg@gemini/neon-medium#29ad4a36`
- Implementer dispatches: Wave 2 Codex slices F7, F8, F11, F14, F18, F19
- Live host verification generation: `/nix/store/jwr90kagahb32bgfnyzpjyxlbbmi8z9d-nixos-system-hyperd-27.05.20261225.0ef20c6`

## Delegation Decision
- Implementation routed to Codex (`gpt-6.2-sol`) in isolated worktrees per Rule 17.
- Independent peer review routed to Claude (`claude-sonnet-4-6`) via `scripts/ai/aq-land`.

## Commands Executed
- `python3 -m py_compile dashboard/backend/api/routes/pm.py dashboard/backend/api/routes/firewall.py dashboard/backend/api/routes/aistack.py ai-stack/mcp-servers/hybrid-coordinator/workflow/ops_handlers.py scripts/ai/aq-cockpit-monitor`
- `nix-instantiate --parse nix/modules/services/command-center-dashboard.nix`
- Live host probe on `:8003/health` after switching `proto/ouros-wave2-live`

## Validation Evidence
- `py_compile` & `nix-instantiate --parse`: PASS on all 6 implementation/config files
- Live host verification on `proto/ouros-wave2-live`: `GET :8003/health` latency dropped from `19.7s` to `4.5ms` (cold) / `2.2ms` (cached) with `0` failed systemd units; `/collaboration/locks` returns honest `available=True`, `IDLE_HEARTBEAT`, `local_idle_fallback` when idle; `/api/pm/progress` cached.

## Rollback Plan
- Revert this squash commit on `main` via `git revert <merge-sha>`; all API route TTL caches, polling defaults, and Nix PATH changes revert cleanly without schema migrations.

## Residual Risk
- Low: `/health` cache TTL is 10s with single-flight coalescing and 3s upstream probe timeout, keeping status fresh while preventing concurrent probe CPU saturation.

## Hint Feedback
- Single-flight TTL caching on `hybrid-coordinator` `/health` eliminated the 52.7% CPU polling storm under concurrent health-spider + cockpit probes.
