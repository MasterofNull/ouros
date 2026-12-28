# Evidence: PR A — Clean-User Ouros VM Gate, `ouros-install-vm` Retirement, and CoW `qcow2` Caching

- Date: 2026-12-28
- Branch: `feat/ouros-vm-clean-gate`
- Slices: R7 + R8 + F10b + F20 + VM1..VM4b

## Objective
Ship the clean-user Ouros VM verification gate (`scripts/system/ouros-vm`), retire legacy `aqos-vm` and `aqos-install-vm` NixOS host definitions in favor of `nix/hosts/ouros-vm/` and `nix/hosts/ouros-install-vm/`, add `--profile vm-clean` health gating, and ensure `ouros-vm-ai-dev` boots with zero failed systemd units.

## Workflow/Session IDs
- Orchestrator: `Simurg@gemini/neon-medium#29ad4a36`
- Implementer dispatches: `codex-20261227-233258-t6lrye`, `codex-20261227-234931-hvwkqw` (and Wave 2 Codex slices R7/R8/F10b/F20/VM1..VM3)
- Prototype verification branch: `proto/ouros-wave2-live` (`b8a6f34c6`)

## Delegation Decision
- Implementation routed to Codex (`gpt-6.2-sol`) in isolated worktrees per Rule 17.
- Independent peer review routed to Claude (`claude-sonnet-4-6`) via `scripts/ai/aq-land`.

## Commands Executed
- `python3 scripts/testing/test-ouros-vm.py`
- `python3 scripts/testing/test-dr-drill.py`
- `python3 scripts/testing/test-security-nix-closure-scan.py`
- `python3 scripts/testing/test-ci-test-coverage-gate.py`
- `nix eval --no-update-lock-file --raw .#nixosConfigurations.ouros-vm-ai-dev.config.networking.hostName`
- `scripts/system/ouros-vm verify --worktree . --json` (live QEMU/KVM on `proto/ouros-wave2-live` `b8a6f34c6`)
- `scripts/system/ouros-vm verify --worktree . --stub-llm --json` (live QEMU/KVM on `proto/ouros-wave2-live` `b8a6f34c6`)

## Validation Evidence
- `scripts/testing/test-ouros-vm.py`: PASS (8/8 tests)
- `scripts/testing/test-dr-drill.py`: PASS (3/3 tests)
- `scripts/testing/test-security-nix-closure-scan.py`: PASS (7/7 tests)
- `scripts/testing/test-ci-test-coverage-gate.py`: PASS
- `nix eval --no-update-lock-file --raw .#nixosConfigurations.ouros-vm-ai-dev.config.networking.hostName`: `ouros-vm`
- Live QEMU/KVM `scripts/system/ouros-vm verify`:
  - `systemctl --failed --no-pager --plain`: PASS (`0 loaded units listed`)
  - `scripts/health/system-health-check.sh --profile vm-clean`: PASS (8/8 VM services active including `postgresql.service`, `qdrant.service`, `redis-mcp.service`, `prometheus.service`, `ai-aider-wrapper.service`, `ai-otel-collector.service`)
  - `--stub-llm`: booted local HTTP stub on `:8080` inside guest cleanly

## Rollback Plan
- Revert this squash commit on `main` via `git revert <merge-sha>`; all host renames and workflow targets restore atomically with zero stateful migrations.

## Residual Risk
- CoW `qcow2` backing-image seeding only runs when `sudo -n poweroff` exits 0; if the guest user lacks `wheel` membership or poweroff times out, `scripts/system/ouros-vm` fails safe to a fresh ephemeral disk.
- `scripts/system/ouros-grade` is landed in a follow-on PR; inside `ouros-vm verify`, `ouros grade` executes once that follow-on PR lands on `main`.

## Hint Feedback
- Scoping `security.sudo.wheelNeedsPassword = false` strictly inside `virtualisation.vmVariant` keeps non-VM builds hardened while enabling clean headless VM shutdown and verification.
