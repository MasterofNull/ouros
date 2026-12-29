# AI-NOTIFY-RSI-WATCH-ROFS Evidence

## Objective
Fix live `ai-notify-rsi-watch.service` failure (`[Errno 30] Read-only file system: '.../.agent/memory/issues-backlog.md'`, `reported_count: 0`) so `aq-rsi report` can record HUD/notification alerts into the RSI backlog while preserving `ProtectHome=read-only` and `ProtectSystem=strict`.

## Workflow/Session IDs
- Author run: `codex-20261228-222850-gbxtc3`
- Orchestrator: `Simurg@gemini/neon-medium#29ad4a36`

## Delegation Decision
Bounded 3-file NixOS unit hardening fix delegated to Codex (`--role implement --mode edit`, Rule 17); independent review via Gemini (`--lanes gemini,sonnet`, Rule 18).

## Commands Executed
- `python3 scripts/testing/test-notify-rsi-watch-rwpaths.py`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`
- `nix-instantiate --parse nix/modules/roles/ai-stack.nix >/dev/null`

## Validation Evidence
- Fails without the fix: against `origin/main`, `ai-notify-rsi-watch.serviceConfig.ReadWritePaths` omits `.agent/memory` (live `journalctl -u ai-notify-rsi-watch.service` reports `[Errno 30] Read-only file system`, and `test-notify-rsi-watch-rwpaths.py` fails).
- `python3 scripts/testing/test-notify-rsi-watch-rwpaths.py` — `Ran 1 test in 0.004s · OK`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh` — `PASS (1025 tests: 937 declared, 88 exempt)`
- `nix-instantiate --parse nix/modules/roles/ai-stack.nix >/dev/null` — exit 0

## Rollback Plan
Revert the single `ReadWritePaths` line in `nix/modules/roles/ai-stack.nix`, remove `scripts/testing/test-notify-rsi-watch-rwpaths.py`, and remove its entry from `config/ci-checks.json`.

## Residual Risk
Low: write scope is strictly bounded to optional `-${cfg.mcpServers.repoPath}/.agent/memory` (preventing `226/NAMESPACE` on VMs without a repo checkout). Live activation requires the next `nixos-rebuild switch`.

## Hint Feedback
None; existing `ProtectHome=read-only` + `ReadWritePaths` pattern matched repo conventions.
