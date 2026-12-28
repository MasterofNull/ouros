# Evidence: PR A — Clean-User Ouros VM Gate, `ouros-install-vm` Retirement, and CoW `qcow2` Caching

- Date: 2026-12-28
- Branch: `feat/ouros-vm-clean-gate`
- Slices: R7 + R8 + F10b + F20 + VM1..VM4b + Sonnet Round 1 review fixes

## Objective
Ship the clean-user Ouros VM verification gate (`scripts/system/ouros-vm`), retire legacy `aqos-vm` and `aqos-install-vm` NixOS host definitions in favor of `nix/hosts/ouros-vm/` and `nix/hosts/ouros-install-vm/`, add strict 8-unit `--profile vm-clean` health gating, and ensure `ouros-vm-ai-dev` boots with zero failed systemd units.

## Workflow/Session IDs
- Orchestrator: `Simurg@gemini/neon-medium#29ad4a36`
- Implementer dispatches: `codex-20261227-233258-t6lrye`, `codex-20261227-234931-hvwkqw`, `codex-20261228-002150-ptnuch` (Sonnet Round 1 fixes)
- Independent review Round 1: `claude-20261228-001818-ncx62d` (`sonnet`)

## Delegation Decision
- Implementation and Sonnet review fixes routed to Codex (`gpt-6.2-sol`) in isolated worktrees per Rule 17.
- Independent peer review routed to Claude (`sonnet`) via `scripts/ai/aq-land`.

## Commands Executed
- `python3 scripts/testing/test-ouros-vm.py`
- `python3 scripts/testing/test-dr-drill.py`
- `python3 scripts/testing/test-security-nix-closure-scan.py`
- `python3 scripts/testing/test-ci-test-coverage-gate.py`
- `bash -n scripts/health/system-health-check.sh scripts/testing/aqos-vm-dogfood.sh`
- `ruff check scripts/system/ouros-vm scripts/testing/test-ouros-vm.py`
- `basedpyright scripts/system/ouros-vm scripts/testing/test-ouros-vm.py`
- `./scripts/system/ouros-vm verify --worktree /home/hyperd/Documents/ouros/.agents/delegation/worktrees/land-pr-a --json`

## Validation Evidence
- `scripts/testing/test-ouros-vm.py`: PASS (13/13 tests: clean-by-default `verify`, separate `dev`/`verify` caches, conditional `ouros grade` check, explicit 8-unit `vm-clean` allowlist, explicit `--profile vm-clean` opt-in for both `verify` and `verify --stub-llm`, boot-settle wait)
- `scripts/testing/test-dr-drill.py`: PASS (3/3 tests)
- `scripts/testing/test-security-nix-closure-scan.py`: PASS (7/7 tests)
- `scripts/testing/test-ci-test-coverage-gate.py`: PASS
- `ruff check` & `basedpyright`: 0 errors, 0 warnings
- Live QEMU/KVM `./scripts/system/ouros-vm verify --worktree .../land-pr-a --json` (executed directly on `2c015c74e`; VM `/nix/store/cwypsvnjpiv1y2wzqj23izfiawlvmyyj-nixos-vm`; receipt `/tmp/ouros-vm-verify-land-pr-a.json`):
  - **Exit code 0 (`"passed": true`)**, clean ACPI poweroff (`base_disk: null`)
  - `systemctl --failed --no-pager --plain`: PASS (`0 loaded units listed.`)
  - `scripts/health/system-health-check.sh --profile vm-clean`: PASS (`Declarative health check passed.` — 7 required units active: `ai-aider-wrapper.service`, `ai-otel-collector.service`, `qdrant.service`, `postgresql.service`, `redis-mcp.service`, `prometheus.service`, `prometheus-node-exporter.service`, plus `Prometheus ready endpoint`; 8 GGUF/host-DB units loaded-inactive and explicitly skipped)

## Rollback Plan
- Revert this squash commit on `main` via `git revert <merge-sha>`; all host renames and workflow targets restore atomically with zero stateful migrations.

## Residual Risk
- `scripts/system/ouros-grade` is conditionally executed by `scripts/system/ouros-vm verify` only when `scripts/system/ouros-grade` is present in the target worktree, so PR A passes cleanly standalone and automatically enables grading once `ouros-grade` lands.

## Hint Feedback
- Keeping `verify` clean-disk by default (`base_disk: null`) with isolated `dev` vs `verify` cache directories prevents development disk state from leaking into clean-user verification.
