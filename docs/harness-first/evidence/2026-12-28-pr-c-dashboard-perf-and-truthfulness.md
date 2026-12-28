# Evidence: PR C — Dashboard Caching, Rule 23 Truthfulness, and Hybrid-Coordinator `/health` TTL Cache

- Date: 2026-12-28
- Branch: `feat/dashboard-perf-and-truthfulness`
- Slices: F7 + F8 + F11 + F14 + F18 + F19 + Sonnet Round 1 fixes

## Objective
Preserve awaited `/api/pm/progress` caching with mtime/HEAD fingerprint invalidation (300s ceiling), add `pkgs.git` and `dashboardPython` to `command-center-dashboard-api.service` `PATH`, enforce Rule 23 honest outage reporting on `/collaboration/locks` and `/mcp/v2/tools` plus guarded npm alert clearing, add a 10s single-flight TTL cache with 3s lesson-lookup timeout on `hybrid-coordinator` `/health`, and throttle `scripts/ai/aq-cockpit-monitor` default polling from 2s to 5s.

## Workflow/Session IDs
- Orchestrator: `Simurg@gemini/neon-medium#29ad4a36`
- Implementer dispatches: Wave 2 Codex slices F7, F8, F11, F14, F18, F19, and `codex-20261228-005705-4oirl4` (Sonnet Round 1 fixes)
- Independent review Round 1: `claude-20261228-005347-uw8z1x` (`sonnet`)

## Delegation Decision
- Implementation and Sonnet review fixes routed to Codex (`gpt-6.2-sol`) in isolated worktrees per Rule 17.
- Independent peer review routed to Claude (`sonnet`) via `scripts/ai/aq-land`.

## Commands Executed
- `python3 scripts/testing/test-sota-dev-tracker.py`
- `python3 scripts/testing/test-pm-mtime-cache-and-per-model-avail.py`
- `python3 scripts/testing/test-pm-tracker-owner-acceptance.py`
- `ruff check --select ASYNC240,UP041,S101 ai-stack/mcp-servers/hybrid-coordinator/workflow/ops_handlers.py dashboard/backend/api/routes/firewall.py dashboard/backend/api/routes/pm.py dashboard/backend/api/routes/aistack.py`
- `python3 -m py_compile dashboard/backend/api/routes/pm.py dashboard/backend/api/routes/firewall.py dashboard/backend/api/routes/aistack.py ai-stack/mcp-servers/hybrid-coordinator/workflow/ops_handlers.py scripts/ai/aq-cockpit-monitor`
- `nix-instantiate --parse nix/modules/services/command-center-dashboard.nix`

## Validation Evidence
- `scripts/testing/test-sota-dev-tracker.py`: PASS (9/9 tests)
- `scripts/testing/test-pm-mtime-cache-and-per-model-avail.py`: PASS (4/4 tests)
- `scripts/testing/test-pm-tracker-owner-acceptance.py`: PASS (66/66 tests)
- `ruff check --select ASYNC240,UP041,S101`: PASS (`All checks passed!`)
- `nix-instantiate --parse nix/modules/services/command-center-dashboard.nix` & `nix eval --no-update-lock-file --raw .#nixosConfigurations.hyperd-ai-dev.config.system.build.toplevel.drvPath`: PASS (`/nix/store/70az28wpag6q6hlqfd5r78m4mr173pgg-nixos-system-hyperd-26.11.20261220.1fbe61b.drv`)

## Rollback Plan
- Revert this squash commit on `main` via `git revert <merge-sha>`; all API route TTL caches, polling defaults, and Nix PATH changes revert cleanly without schema migrations.

## Residual Risk
- Low: `/health` cache TTL is 10s with single-flight coalescing and 3s lesson-lookup timeout, keeping status fresh while preventing concurrent probe CPU saturation.

## Hint Feedback
- Running the 3 PM tracker suites (`79` tests total) caught the cold-call contract regression before landing and confirmed mtime/HEAD fingerprint invalidation preserves warm cache hits without breaking cold callers.
