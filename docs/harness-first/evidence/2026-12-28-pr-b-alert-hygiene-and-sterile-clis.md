# Evidence: PR B — Alert Hygiene, Store-Pinned Sterile `ouros-*` CLIs, Boot-Verify Flush, and Systemd Hardening

- Date: 2026-12-28
- Branch: `feat/ouros-alert-hygiene-and-flush`
- Slices: F6 + F9 + F13 + F16 + F21 + F22 + VM4 path cleanup + Sonnet Round 1 fixes

## Objective
Eliminate alert/banner flood with canonical `ouros-alerts` hygiene, ship worktree-aware release-sterile `ouros-*` CLI wrappers plus `scripts/system/ouros-live-flush` and `scripts/system/ouros-review-escape`, harden `ouros-boot-verify.service` and `ai-oncalld.service` systemd sandboxes, and replace 4 legacy hardcoded repo paths.

## Workflow/Session IDs
- Orchestrator: `Simurg@gemini/neon-medium#29ad4a36`
- Implementer dispatches: Wave 2 Codex slices F6, F9, F13, F16, F21, F22, `codex-20261227-233258-t6lrye`, and `codex-20261228-004646-hh32az` (Sonnet Round 1 review fixes)
- Independent review Round 1: `claude-20261228-004154-jvt4y3` (`sonnet`)

## Delegation Decision
- Implementation and Sonnet review fixes routed to Codex (`gpt-6.2-sol`) in isolated worktrees per Rule 17.
- Independent peer review routed to Claude (`sonnet`) via `scripts/ai/aq-land`.

## Commands Executed
- `python3 scripts/testing/test-notify-rsi-watch-and-sandbox.py`
- `ruff check --select S108 scripts/ai/lib/attention_queue.py`
- `nix-instantiate --parse nix/modules/core/ouros-branding.nix nix/modules/services/oncalld.nix nix/home/base.nix`
- `nix eval --no-update-lock-file --raw .#nixosConfigurations.hyperd-ai-dev.config.system.build.toplevel.drvPath`
- `python3 -m py_compile scripts/ai/aq-alerts scripts/ai/aq-notify-rsi-watch scripts/ai/lib/attention_queue.py scripts/ai/aq-local-dogfood-run scripts/governance/sweep-tests.py scripts/system/ouros-live-flush scripts/system/ouros-review-escape`
- `bash -n scripts/ai/_aq-qa-bash scripts/ai/aq-crystallize`

## Validation Evidence
- `scripts/testing/test-notify-rsi-watch-and-sandbox.py`: PASS (`test_benign_noise_filtering`, `test_actionable_extraction_and_dedup_cursor` with critical `human_gate` fixture, `test_sandbox_provider_microvm_fail_closed`)
- `ruff check --select S108 scripts/ai/lib/attention_queue.py`: PASS (`All checks passed!`)
- `nix eval --no-update-lock-file --raw .#nixosConfigurations.hyperd-ai-dev.config.system.build.toplevel.drvPath`: PASS (`/nix/store/v40l99j9npaiazwm2y7rnfi5yzli5bhm-nixos-system-hyperd-26.11.20261220.1fbe61b.drv`, all 92 `ouros-branding.nix` path references verified present on disk)
- `py_compile` & `bash -n`: PASS on all 9 scripts

## Rollback Plan
- Revert this squash commit on `main` via `git revert <merge-sha>`; all wrapper binaries, systemd hardening directives, and alert-queue filters revert cleanly.

## Residual Risk
- `scripts/system/ouros-live-flush` invokes `ouros-grade` / `ouros-vm` / `ouros-utcp-export` when present on PATH; `scripts/system/ouros-vm` lands in PR A and `ouros-grade`/`ouros-utcp-export` land in follow-on PRs.

## Hint Feedback
- Checking every `${../../../...}` path via real `nix eval` caught 9 cross-branch script references before landing, and preferring `"$repo/scripts/ai/aq-$cmd"` with store fallback keeps `ouros-*` wrappers both worktree-atomic and sibling-safe.
