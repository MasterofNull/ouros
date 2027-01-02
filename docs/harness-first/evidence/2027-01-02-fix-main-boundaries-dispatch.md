# Evidence: Restore `contracts-boundaries` on `main` (`ouros-workspace-dispatch`)

## Objective

Restore whole-tree `contracts-boundaries` / Tier-0 `check-contracts` green status on `main` after PR #1157 merged `scripts/ai/ouros-workspace-dispatch` without the `Contract: config/schemas/agent-dispatch-envelope.schema.json` boundary declaration header required for `coordinator-http` (`HYBRID_URL`).

## Workflow/Session IDs

- Session: `Simurg@gemini/neon-medium#29ad4a36`
- Branch: `fix/main-boundaries-dispatch`

## Delegation Decision

One-line hotfix directly restoring broken `main` CI (`tier0.d/check-contracts` / shard 4 `boundaries`) before continuing the oldest-first PR drain, per the golden-baseline flat-tire directive; independently reviewed by `sonnet` via `aq-land`.

## Commands Executed

- `./target/release/harness-contracts --root . boundaries` (failed before fix on `scripts/ai/ouros-workspace-dispatch:163`; passed after fix)
- `python3 scripts/testing/test-ouros-workspace-dispatch.py`
- `ouros-preflight --json`

## Validation Evidence

- Before fix: `FAIL: boundaries: scripts/ai/ouros-workspace-dispatch:163: http: calls endpoint coordinator-http (owned by K1) from UNASSIGNED; owner: K1 (must name: config/schemas/agent-dispatch-envelope.schema.json)`
- After fix: `harness-contracts --root . boundaries` exits 0 (`PASS`), `test-ouros-workspace-dispatch.py` passes, and `ouros-preflight --json` returns `{"ok": true}`.

## Rollback Plan

Revert this commit on `main`.

## Residual Risk

None; adds a docstring contract declaration header only.

## Hint Feedback

Consider making `contracts-boundaries` a required branch-protection check so boundary omissions cannot merge to `main` and break shard 4 for subsequent PRs.
