# Dashboard AppArmor Storm & `osi-layered` (87.4.1) Fix

## Objective

Stop the recurring `command-center-dashboard-api` AppArmor denial storm (`CRITICAL SECURITY_VIOLATION` admitted every few minutes in `ai-oncalld`) and clear `attn-e717e5e8245948e0` (`Dashboard probe degraded: osi-layered` / `87.4.1`).

## Workflow/Session IDs

- Session: `Simurg@gemini/antigravity#d1c55c11`
- Branch: `fix/dashboard-apparmor-storm-and-osi`
- Alerts addressed: `attn-e717e5e8245948e0`, recurring `ai-oncalld` `SECURITY_VIOLATION`

## Delegation Decision

- Author lane: `gemini` (bounded 3-file AppArmor fix + regression test + evidence).
- Reviewer lane: independent (`codex,sonnet,opus` via `aq-land`).

## Commands Executed

```bash
nix fmt -- --ci nix/modules/services/mcp-servers.nix
python3 scripts/testing/test-dashboard-safe-osi-layered.py
ruff check scripts/testing/test-dashboard-safe-osi-layered.py
basedpyright scripts/testing/test-dashboard-safe-osi-layered.py
scripts/governance/tier0-validation-gate.sh --pre-commit
```

## Validation Evidence

### Pre-Fix Failure Evidence

- Live kernel AVC logs: `apparmor="DENIED" operation="ptrace" profile="command-center-dashboard-api" requested_mask="read" peer="mcp-playwright"` (~1.5s cadence) and `operation="open" name="/var/lib/llama-cpp/kv-cache/"` (~5s cadence).
- Live Command Center alert `attn-e717e5e8245948e0`: `Dashboard probe degraded: osi-layered` (`aq-maint-brief --json --offline` returns `rc=1` inside confined dashboard because `/var/lib/ai-stack/maintenance/` is unreadable).

### Post-Fix Validation Evidence

```text
$ nix fmt -- --ci nix/modules/services/mcp-servers.nix
formatted 1 files (0 changed)

$ python3 scripts/testing/test-dashboard-safe-osi-layered.py
Ran 7 tests in 0.052s
OK

$ ruff check scripts/testing/test-dashboard-safe-osi-layered.py && basedpyright scripts/testing/test-dashboard-safe-osi-layered.py
All checks passed!
0 errors, 0 warnings, 0 notes
```

## Rollback Plan

Revert the PR commit (`git revert <sha>`); `command-center-dashboard-api` remains in `enforce` mode with its prior ruleset.

## Residual Risk

Takes effect on the next `sudo nixos-rebuild switch` (AppArmor profiles managed by NixOS reload on activation).

## Hint Feedback

No harness hint friction; `harness-first-static-gates` immediately verified the 8-section evidence contract.
