## Objective
Fix two live post-switch dogfood bugs: (1) `ouros-boot-verify.service` `ExecStartPost` `PermissionError` on root-owned `/var/lib/ai-stack/flush/latest.json` via atomic temp-file + `os.replace()` and declarative `tmpfiles` `z` rule, and (2) the final 3 `command-center-dashboard-api` AppArmor denials (`owner /tmp/** rw,`, `/sys/class/nvme/ r,`, `@{PROC}/sys/kernel/random/uuid r,`).

## Workflow/Session IDs
dogfood-live-20261231-1 / codex-20261231-150229-lytor6

## Delegation Decision
Bounded implementer slice dispatched to Codex (`gpt-6.2-sol`) in an isolated worktree covering five owned paths:
- `scripts/system/ouros-live-flush`
- `nix/modules/core/ouros-cli.nix`
- `nix/modules/services/mcp-servers.nix`
- `scripts/testing/test-live-flush-atomic-receipt.py`
- `config/ci-checks.json`

## Commands Executed
- `python3 -m py_compile scripts/system/ouros-live-flush scripts/testing/test-live-flush-atomic-receipt.py`
- `python3 scripts/testing/test-live-flush-atomic-receipt.py`
- `nix-instantiate --parse nix/modules/core/ouros-cli.nix >/dev/null`
- `nix-instantiate --parse nix/modules/services/mcp-servers.nix >/dev/null`
- `python3 -m json.tool config/ci-checks.json >/dev/null`

## Validation Evidence
All commands exited 0. `test-live-flush-atomic-receipt.py` verified atomic receipt replacement over a read-only target file, declarative `tmpfiles` `z` rule presence, and all 3 AppArmor rules in `mcp-servers.nix`.

## Rollback Plan
Revert this PR commit via `git revert` and switch back to the prior NixOS generation if needed.

## Residual Risk
AppArmor zero-denial confirmation requires live host or VM activation of the updated profile.

## Hint Feedback
Always write systemd receipt files via same-directory `NamedTemporaryFile` + `os.replace()` alongside declarative `systemd.tmpfiles.rules` `z` ownership so legacy root-owned files never break non-root services.
