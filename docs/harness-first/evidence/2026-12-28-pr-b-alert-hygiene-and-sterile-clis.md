# Evidence: PR B — Alert Hygiene, Store-Pinned Sterile `ouros-*` CLIs, Boot-Verify Flush, and Systemd Hardening

- Date: 2026-12-28
- Branch: `feat/ouros-alert-hygiene-and-flush`
- Slices: F6 + F9 + F13 + F16 + F21 + F22 + VM4 path cleanup

## Objective
Eliminate alert/banner flood with canonical `ouros-alerts` hygiene, ship store-pinned release-sterile `ouros-*` CLI wrappers plus `scripts/system/ouros-live-flush` and `scripts/system/ouros-review-escape`, harden `ouros-boot-verify.service` and `ai-oncalld.service` systemd sandboxes, and replace 4 legacy hardcoded repo paths.

## Workflow/Session IDs
- Orchestrator: `Simurg@gemini/neon-medium#29ad4a36`
- Implementer dispatches: Wave 2 Codex slices F6, F9, F13, F16, F21, F22, and `codex-20261227-233258-t6lrye`
- Live host verification generation: `/nix/store/jwr90kagahb32bgfnyzpjyxlbbmi8z9d-nixos-system-hyperd-27.05.20261225.0ef20c6`

## Delegation Decision
- Implementation routed to Codex (`gpt-6.2-sol`) in isolated worktrees per Rule 17.
- Independent peer review routed to Claude (`claude-sonnet-4-6`) via `scripts/ai/aq-land`.

## Commands Executed
- `python3 scripts/testing/test-notify-rsi-watch-and-sandbox.py`
- `nix-instantiate --parse nix/modules/core/ouros-branding.nix nix/modules/services/oncalld.nix nix/home/base.nix`
- `python3 -m py_compile scripts/ai/aq-alerts scripts/ai/aq-notify-rsi-watch scripts/ai/lib/attention_queue.py scripts/ai/aq-local-dogfood-run scripts/governance/sweep-tests.py scripts/system/ouros-live-flush scripts/system/ouros-review-escape`
- `bash -n scripts/ai/_aq-qa-bash scripts/ai/aq-crystallize`

## Validation Evidence
- `scripts/testing/test-notify-rsi-watch-and-sandbox.py`: PASS (all Wave C3 notify-rsi-watch & sandbox provider tests)
- `nix-instantiate --parse`: PASS on all 3 Nix modules
- `py_compile` & `bash -n`: PASS on all 9 scripts
- Live host verification on `proto/ouros-wave2-live`: `ouros-alerts` works worktree-atomically with canonical `ouros-review`/`ouros-approve`/`ouros-reject`/`ouros-defer` commands; `ouros-boot-verify.service` and `ai-oncalld.service` hardened; P10k instant-prompt warning silenced in `nix/home/base.nix`.

## Rollback Plan
- Revert this squash commit on `main` via `git revert <merge-sha>`; all wrapper binaries, systemd hardening directives, and alert-queue filters revert cleanly.

## Residual Risk
- `scripts/system/ouros-live-flush` invokes `ouros-grade` / `ouros-vm` / `ouros-utcp-export` when present on PATH; `scripts/system/ouros-vm` ships in PR A and `ouros-grade`/`ouros-utcp-export` ship in PR C.

## Hint Feedback
- Store-pinning `ouros-*` CLIs with runtime `$HOME/Documents/ouros` + `OUROS_REPO_ROOT` preserves both release sterility and worktree-atomic live prototyping.
