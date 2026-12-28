# Evidence: Fix Remaining Nix `repoPath` Defaults (`Documents/ouros`)

## Objective
Fix the root cause of 1,938 live AppArmor denials in `command-center-dashboard-api` (`AVC apparmor="DENIED" operation="open" profile="command-center-dashboard-api" name=".../Documents/ouros/.agents/telemetry/agent-run-events.jsonl"`) by updating the 3 remaining Nix `repoPath`/`repoDir` defaults from `Documents/NixOS-Dev-Quick-Deploy` to `Documents/ouros`.

## Workflow/Session IDs
- Session: `Simurg@gemini/neon-medium#29ad4a36`
- Implementer: `codex-20261228-152519-r39fhh`

## Delegation Decision
- Dispatched 3-file Nix default update to Codex per Rule 17; independent peer review routed to Sonnet via `ouros-land`.

## Commands Executed
- `nix-instantiate --parse nix/modules/profiles/ai-dev.nix nix/modules/services/oncalld.nix nix/modules/services/active-defense.nix`
- `nix eval --no-update-lock-file --raw .#nixosConfigurations.ouros-vm-ai-dev.config.mySystem.mcpServers.repoPath`

## Validation Evidence
- Live host `journalctl` before fix showed 1,938 `apparmor="DENIED"` lines in 15 minutes because the loaded `command-center-dashboard-api` profile only granted `/home/<user>/Documents/NixOS-Dev-Quick-Deploy/** r`.
- `nix-instantiate --parse` exited 0 on all 3 files.
- `nix eval --no-update-lock-file --raw .#nixosConfigurations.ouros-vm-ai-dev.config.mySystem.mcpServers.repoPath` returned `/home/aqosvm/Documents/ouros`.

## Artifacts
- `nix/modules/profiles/ai-dev.nix`
- `nix/modules/services/oncalld.nix`
- `nix/modules/services/active-defense.nix`

## Residual Risk
- Low: only updates fallback default strings from the retired `Documents/NixOS-Dev-Quick-Deploy` path to `Documents/ouros`; any host explicitly overriding `repoPath`/`repoDir` in its host module is unaffected.

## Rollback Plan
- Revert this commit via `git revert <sha>`.

## Hint Feedback
- Caught immediately by running the new Zero-Denial `journalctl` audit against the live host.
