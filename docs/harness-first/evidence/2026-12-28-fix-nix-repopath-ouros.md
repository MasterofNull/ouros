# Evidence: Fix Remaining Nix `repoPath` Defaults (`Documents/ouros`)

## Objective
Fix the root cause of 1,938 live AppArmor denials in `command-center-dashboard-api` (`AVC apparmor="DENIED" operation="open" profile="command-center-dashboard-api" name=".../Documents/ouros/.agents/telemetry/agent-run-events.jsonl"`) by updating the 3 remaining Nix `repoPath`/`repoDir` defaults from `Documents/NixOS-Dev-Quick-Deploy` to `Documents/ouros`.

## Workflow/Session IDs
- Session: `Simurg@gemini/neon-medium#29ad4a36`
- Implementer: `codex-20261228-152519-r39fhh`

## Delegation Decision
- Dispatched 3-file Nix default update to Codex per Rule 17; independent peer review routed to Sonnet via `ouros-land`.

## Commands Executed
Active defense uses a local repoDir binding. Its exported attention queue path verifies the resolved directory.

```text
$ bash scripts/testing/test-aqos-cosmic-iso-installer.sh
waiting for another Nix process to finish fetching input 'git+file:///home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-153447-yvi1pj'...
waiting for another Nix process to finish fetching input 'git+file:///home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-153447-yvi1pj'...
waiting for another Nix process to finish fetching input 'git+file:///home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-153447-yvi1pj'...
warning: Git tree '/home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-153447-yvi1pj' is dirty
error (ignored): SQLite database '/home/hyperd/.cache/nix/eval-cache-v6/af484d673cec52d1f5e45964f7e945aa2318e773b3811594859a9174205cd0b4.sqlite' is busy
these 3 derivations will be built:
  /nix/store/34cv3rhhn1qbzqdlij5nppbfvpcg7l1s-nixos-install-tools-26.11pre-git.drv
  /nix/store/1wdf4xf9rxlwafaqhjdjndyh1v0a64gs-aqos-install-flake.drv
  /nix/store/r4afrf02dxypwam9smsnh7vxznyrg321-aqos-first-boot.drv
these 4 paths will be fetched (4.5 MiB download, 14.0 MiB unpacked):
  /nix/store/qqj65mhi0amxf2xh16kw9gql47n0kbzc-cryptsetup-2.8.8-bin
  /nix/store/hdm956dkb7pscxz38yd2zl8hvr58y3dw-disko-1.13.0
  /nix/store/z7izlz3la98jg069nn7fjh0pg24a6bl9-sbctl-0.18
  /nix/store/707l3c44mgr08bvja119da5z4gfx7l9z-xcp-0.24.9
building '/nix/store/34cv3rhhn1qbzqdlij5nppbfvpcg7l1s-nixos-install-tools-26.11pre-git.drv'...
copying path '/nix/store/qqj65mhi0amxf2xh16kw9gql47n0kbzc-cryptsetup-2.8.8-bin' from 'https://cache.nixos.org'...
copying path '/nix/store/z7izlz3la98jg069nn7fjh0pg24a6bl9-sbctl-0.18' from 'https://cache.nixos.org'...
copying path '/nix/store/707l3c44mgr08bvja119da5z4gfx7l9z-xcp-0.24.9' from 'https://cache.nixos.org'...
copying path '/nix/store/hdm956dkb7pscxz38yd2zl8hvr58y3dw-disko-1.13.0' from 'https://cache.nixos.org'...
building '/nix/store/1wdf4xf9rxlwafaqhjdjndyh1v0a64gs-aqos-install-flake.drv'...
building '/nix/store/r4afrf02dxypwam9smsnh7vxznyrg321-aqos-first-boot.drv'...
PASS: aqos-install-flake dry-run scaffolded testbox/alice (ai-dev)
exit 0
$ nix-instantiate --parse nix/iso/aqos-cosmic-iso.nix nix/home/cosmic-admin.nix nix/modules/profiles/ai-dev.nix nix/modules/services/oncalld.nix nix/modules/services/active-defense.nix > /dev/null

exit 0
$ nix eval --no-update-lock-file --raw .#nixosConfigurations.ouros-vm-ai-dev.config.mySystem.mcpServers.repoPath
waiting for another Nix process to finish fetching input 'git+file:///home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-153447-yvi1pj'...
waiting for another Nix process to finish fetching input 'git+file:///home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-153447-yvi1pj'...
warning: Git tree '/home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-153447-yvi1pj' is dirty
error (ignored): SQLite database '/home/hyperd/.cache/nix/eval-cache-v6/af484d673cec52d1f5e45964f7e945aa2318e773b3811594859a9174205cd0b4.sqlite' is busy
waiting for another Nix process to finish fetching input 'github:nix-community/impermanence/2d2055b71d42671d37737ca52deb45851d4ed51b?narHash=sha256-lKaNbpmwVoKm6Red1AC3L2KWmRzlu0KhtDoz3nF4Xxk%3D'...
waiting for another Nix process to finish fetching input 'github:nix-community/impermanence/2d2055b71d42671d37737ca52deb45851d4ed51b?narHash=sha256-lKaNbpmwVoKm6Red1AC3L2KWmRzlu0KhtDoz3nF4Xxk%3D'...
/home/aqosvm/Documents/ouros
exit 0
$ nix eval --no-update-lock-file --raw .#nixosConfigurations.ouros-vm-ai-dev.config.services.aiOncalld.repoDir
waiting for another Nix process to finish fetching input 'git+file:///home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-153447-yvi1pj'...
warning: Git tree '/home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-153447-yvi1pj' is dirty
waiting for another Nix process to finish fetching input 'github:nix-community/impermanence/2d2055b71d42671d37737ca52deb45851d4ed51b?narHash=sha256-lKaNbpmwVoKm6Red1AC3L2KWmRzlu0KhtDoz3nF4Xxk%3D'...
/home/aqosvm/Documents/ouros
exit 0
$ nix eval --no-update-lock-file --raw .#nixosConfigurations.ouros-vm-ai-dev.config.systemd.services.ai-active-defense-alert-forwarder.environment.ATTENTION_QUEUE_DIR
warning: Git tree '/home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-153447-yvi1pj' is dirty
error (ignored): SQLite database '/home/hyperd/.cache/nix/eval-cache-v6/af484d673cec52d1f5e45964f7e945aa2318e773b3811594859a9174205cd0b4.sqlite' is busy
/home/aqosvm/Documents/ouros/.agents/attention
exit 0
$ bash -n scripts/testing/test-aqos-cosmic-iso-installer.sh

exit 0
```

## Validation Evidence
The original live audit counted 1,938 denials with `journalctl --since "15 min ago" | grep -c apparmor="DENIED"`.

## Artifacts
- `nix/iso/aqos-cosmic-iso.nix`
- `scripts/testing/test-aqos-cosmic-iso-installer.sh`
- `nix/home/cosmic-admin.nix`
- `nix/modules/profiles/ai-dev.nix`
- `nix/modules/services/oncalld.nix`
- `nix/modules/services/active-defense.nix`

## Residual Risk
- Low: only updates fallback default strings from the retired `Documents/NixOS-Dev-Quick-Deploy` path to `Documents/ouros`; any host explicitly overriding `repoPath`/`repoDir` in its host module is unaffected.

## Rollback Plan
- Revert this commit via `git revert <sha>`.

## Hint Feedback
- Caught immediately by running the new Zero-Denial `journalctl` audit against the live host.
