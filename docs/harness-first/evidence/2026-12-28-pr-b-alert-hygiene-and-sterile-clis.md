# Evidence: PR B — Alert Hygiene, Store-Pinned Sterile `ouros-*` CLIs, and Boot-Verify Flush

- Date: 2026-12-28
- Branch: `feat/ouros-alert-hygiene-and-flush`
- Slices: F6 + F9 + F13 + F16 + F21 + VM4 path cleanup + Sonnet Round 1 & Round 2 fixes

## Objective
Eliminate alert/banner flood with canonical `ouros-alerts` hygiene, ship release-sterile `ouros-*` CLI wrappers (non-root users execute `mySystem.mcpServers.repoPath` or explicit `OUROS_REPO_ROOT`, never arbitrary CWD repos; root is blocked from checkout execution and only `alerts`/`reject`/`defer` fall back to the immutable store copy so `approve`/`review` fail closed without claiming alerts in a read-only store) plus `scripts/system/ouros-live-flush` and `scripts/system/ouros-review-escape`, privilege-separate `ouros-boot-verify.service` under `config.mySystem.primaryUser`, and replace 4 legacy hardcoded repo paths.

## Workflow/Session IDs
- Orchestrator: `Simurg@gemini/neon-medium#29ad4a36`
- Implementer dispatches: Wave 2 Codex slices F6, F9, F13, F16, F21, `codex-20261227-233258-t6lrye`, `codex-20261228-004646-hh32az`, and `codex-20261228-010738-lc5le5`
- Independent reviews: `claude-20261228-004154-jvt4y3` (Round 1), `claude-20261228-010342-4lidj8` (Round 2)

## Delegation Decision
- Implementation and review fixes routed to Codex (`gpt-6.2-sol`) in isolated worktrees per Rule 17.
- Independent peer review routed to Claude (`sonnet`) via `scripts/ai/aq-land`.

## Commands Executed
- `python3 scripts/testing/test-notify-rsi-watch-and-sandbox.py`
- `ruff check scripts/system/ouros-live-flush`
- `ruff check --select S108 scripts/ai/lib/attention_queue.py`
- `nix-instantiate --parse nix/modules/core/ouros-branding.nix nix/home/base.nix`
- `nix eval --no-update-lock-file --raw .#nixosConfigurations.hyperd-ai-dev.config.system.build.toplevel.drvPath`
- `python3 -m py_compile scripts/ai/aq-alerts scripts/ai/aq-notify-rsi-watch scripts/ai/lib/attention_queue.py scripts/ai/aq-local-dogfood-run scripts/governance/sweep-tests.py scripts/system/ouros-live-flush scripts/system/ouros-review-escape`
- `bash -n scripts/ai/_aq-qa-bash scripts/ai/aq-crystallize`

## Validation Evidence
- `scripts/testing/test-notify-rsi-watch-and-sandbox.py`: PASS (`test_benign_noise_filtering`, `test_actionable_extraction_and_dedup_cursor` with critical `human_gate` fixture, `test_sandbox_provider_microvm_fail_closed`)
- `ruff check scripts/system/ouros-live-flush` & `ruff check --select S108 scripts/ai/lib/attention_queue.py`: PASS
- `nix eval --no-update-lock-file --raw .#nixosConfigurations.hyperd-ai-dev.config.system.build.toplevel.drvPath`: PASS (`/nix/store/wakjv8bd3gjysvv0hk9ai9863lmzmkn3-nixos-system-hyperd-26.11.20261220.1fbe61b.drv`)
- Wrapper dispatch probe (`OUROS_REPO_ROOT` unset): UID 0 `ouros-tracker` → exit 2 (fail closed), UID 1000 `ouros-tracker` → `$HOME/Documents/ouros/scripts/ai/aq-pm-tracker`, UID 0 `ouros-alerts` → store `/store/aq-alerts`
- `py_compile` & `bash -n`: PASS on all scripts

## Rollback Plan
- Revert this squash commit on `main` via `git revert <merge-sha>`; all wrapper binaries, boot-verify directives, and alert-queue filters revert cleanly.

## Residual Risk
- `scripts/system/ouros-live-flush` explicitly skips absent optional CLI binaries (`ouros-utcp-export`, `ouros-grade`, `ouros-release-attest`, `ouros-vm`, `ouros-provision`) and HTTP 404 on optional routes (`/.well-known/utcp.json`, `/api/grade`) while keeping core health checks and `systemctl --failed` fail-closed.
- `nix/modules/services/oncalld.nix` hardening was reverted from this PR after live `systemd-run` probing showed `ProtectKernelTunables=yes` + `NoNewPrivileges=yes` breaks `bwrap --proc /proc`.

## Hint Feedback
- Resolving non-root `ouros-*` wrappers against `${config.mySystem.mcpServers.repoPath}` (or explicit `OUROS_REPO_ROOT`), blocking root checkout execution, and removing CWD git probing prevents untrusted-repo execution while keeping wrapper and `ouros-boot-verify` attention queues aligned.
